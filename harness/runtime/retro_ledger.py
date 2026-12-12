#!/usr/bin/env python3
"""Cross-session behavioral memory, 3-layer retro ledger, PDCA & pending approvals (#787)."""

from __future__ import annotations

import contextlib
import hashlib
import importlib.util
import json
import os
import re
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
import sys

def _ce_load_module(module_name: str, path, *, cache: bool = False, check_mtime: bool = False):
    try:
        from hooks import _part_loader
    except ImportError:
        _r = str(Path(__file__).resolve().parents[1])
        if _r not in sys.path:
            sys.path.insert(0, _r)
        from hooks import _part_loader
    return _part_loader.load_module(module_name, path, cache=cache, check_mtime=check_mtime)


MAX_ACTIVE_EXPERIMENTS = 3
MAX_MEMORIES = 64
MAX_WAKE_DIGEST_BYTES = 320

_ANTONYM_PAIRS: tuple[tuple[str, str], ...] = (
    ("always", "never"),
    ("keep", "stop"),
    ("continue", "stop"),
    ("enable", "disable"),
    ("allow", "block"),
    ("use", "avoid"),
    ("run", "skip"),
    ("include", "omit"),
    ("require", "drop"),
    ("preserve", "remove"),
)
_STOPWORDS = frozenset(
    {"the", "a", "an", "and", "or", "to", "of", "in", "on", "for", "with", "when", "is", "are", "be", "do"}
)


def _sibling(name: str):
    path = Path(__file__).resolve().with_name(name)
    mod = _ce_load_module(f"ce_retro_{name[:-3]}", path)
    return mod


def _atomic_write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(payload, indent=2, sort_keys=True) + "\n"
    try:
        aio = _sibling("atomic_io.py")
        aio.atomic_write_text(path, text)
    except Exception:
        tmp = path.with_name(f".{path.name}.tmp.{os.getpid()}.{time.monotonic_ns()}")
        tmp.write_text(text, encoding="utf-8")
        os.replace(tmp, path)


def _read_json(path: Path, default: dict[str, Any]) -> dict[str, Any]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else dict(default)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return dict(default)


def _repo_root_for_retro(project: Path | None) -> Path:
    base = Path(project) if project is not None else Path.cwd()
    try:
        cur = base.resolve()
    except OSError:
        cur = base
    for cand in (cur, *cur.parents):
        try:
            if (cand / ".chaos-engine").is_dir() or (cand / ".git").exists():
                return cand
        except OSError:
            continue
    return base


def _workspace_retro_dir(project: Path | None) -> Path:
    base = _repo_root_for_retro(project)
    try:
        up = _sibling("user_paths.py")
        return up.workspace_state_dir(base) / "retro"
    except Exception:
        return base / ".chaos-engine-state" / "retro"


def _tool_cli_hint(project: Path | None) -> str:
    base = _repo_root_for_retro(project)
    if (base / "harness" / "tool.py").is_file() and not (base / ".chaos-engine" / "tool.py").is_file():
        return "harness/tool.py"
    try:
        return _sibling("user_paths.py").tool_cli_for_root(project=base)
    except Exception:
        return ".chaos-engine/tool.py"


def _sync_user_memories(project: Path | None, items: list[dict[str, Any]]) -> None:
    proj_tag = _repo_root_for_retro(project).name if project is not None else "ws"
    udir = _user_retro_dir()
    user_mem_doc = _read_json(udir / "behavioral-memories.json", _empty_memories())
    by_id: dict[str, dict[str, Any]] = {}
    for item in (user_mem_doc.get("items") or []):
        if not isinstance(item, dict):
            continue
        item_id = str(item.get("id") or "")
        orig = str(item.get("origin_project") or "")
        local_id = str(item.get("local_id") or "")
        key = item_id if ":" in item_id else (f"{orig}:{local_id or item_id}" if orig else item_id)
        by_id[key] = item
    for m in items:
        if m.get("scope") != "user-global":
            continue
        raw_id = str(m.get("id") or "")
        key = raw_id if ":" in raw_id else f"{proj_tag}:{raw_id}"
        by_id[key] = {**m, "id": key, "local_id": raw_id, "origin_project": proj_tag}
    user_mem_doc["items"] = _evict_memories(list(by_id.values()))
    _atomic_write_json(udir / "behavioral-memories.json", user_mem_doc)


def _user_retro_dir() -> Path:
    return _sibling("user_paths.py").state_dir() / "retro"


def _tokens(text: str) -> set[str]:
    words = {w for w in re.findall(r"[a-z0-9_]+", str(text or "").casefold()) if len(w) > 1 and w not in _STOPWORDS}
    return words


def _strip_polarity_verbs(words: set[str]) -> set[str]:
    verbs = {v for pair in _ANTONYM_PAIRS for v in pair}
    return {w for w in words if w not in verbs}


def _jaccard(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def _is_antonym_conflict(old_pol: str, new_pol: str, old_text: str, new_text: str) -> bool:
    if {old_pol, new_pol} == {"KEEP", "STOP"} or (old_pol == "START" and new_pol == "STOP") or (old_pol == "STOP" and new_pol == "START"):
        sim = _jaccard(_strip_polarity_verbs(_tokens(old_text)), _strip_polarity_verbs(_tokens(new_text)))
        if sim >= 0.65:
            return True
    t1, t2 = _tokens(old_text), _tokens(new_text)
    if any((a in t1 and b in t2) or (b in t1 and a in t2) for a, b in _ANTONYM_PAIRS):
        return _jaccard(_strip_polarity_verbs(t1), _strip_polarity_verbs(t2)) >= 0.5
    return False


def _utility_score(item: dict[str, Any]) -> float:
    weight = float(item.get("weight") or 1)
    helpful = float(item.get("helpful_count") or 0)
    harmful = float(item.get("harmful_count") or 0)
    quadrant = str(item.get("surprise_quadrant") or "CS")
    mult = 1.5 if quadrant in {"OF", "US"} else 1.0
    return (weight + helpful - 2.0 * harmful) * mult


def _next_id(items: list[dict[str, Any]], prefix: str) -> str:
    hi = 0
    for row in items:
        raw = str(row.get("id") or "")
        if raw.startswith(prefix + "-"):
            tail = raw[len(prefix) + 1 :]
            if tail.isdigit():
                hi = max(hi, int(tail))
    return f"{prefix}-{hi + 1:03d}"


def _now_iso() -> str:
    return datetime.now(UTC).isoformat()


def _empty_memories() -> dict[str, Any]:
    return {"schema_version": 2, "active_experiment_cap": MAX_ACTIVE_EXPERIMENTS, "items": []}


def _empty_pending() -> dict[str, Any]:
    return {"schema_version": 2, "items": []}


def _empty_ledger() -> dict[str, Any]:
    return {"schema_version": 2, "episodes": []}


def record_prospective_belief(
    project: Path | None,
    *,
    confidence: str = "medium",
    risk_surface: str = "general",
    session_id: str = "",
) -> Path:
    """Persist lightweight prospective prediction z_t at pre-done gate (#787 P3)."""
    rdir = _workspace_retro_dir(project)
    path = rdir / "prospective-belief.json"
    conf = confidence.strip().casefold()
    if conf not in {"low", "medium", "high"}:
        conf = "medium"
    payload = {
        "schema_version": 1,
        "confidence": conf,
        "risk_surface": str(risk_surface or "general")[:80],
        "session_id": str(session_id or "")[:80],
        "recorded_at": _now_iso(),
    }
    _atomic_write_json(path, payload)
    return path


def _classify_surprise(confidence: str, *, failed_or_retried: bool) -> str:
    confident = confidence in {"medium", "high"}
    if confident and not failed_or_retried:
        return "CS"
    if confident and failed_or_retried:
        return "OF"
    if not confident and not failed_or_retried:
        return "US"
    return "AF"


def _load_rejected_sigs(rdir: Path) -> set[str]:
    doc = _read_json(rdir / "meta-archive" / "rejected.json", {"signatures": []})
    return {str(s) for s in (doc.get("signatures") or []) if isinstance(s, str)}


def _rule_sig(text: str) -> str:
    norm = " ".join(sorted(_tokens(text)))
    return hashlib.sha256(norm.encode("utf-8")).hexdigest()[:16]


def _evict_memories(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    if len(items) <= MAX_MEMORIES:
        return items
    protected = [m for m in items if m.get("status") in {"adopted", "active", "experimenting"}]
    rest = [m for m in items if m not in protected]
    rest.sort(key=_utility_score)
    while len(protected) + len(rest) > MAX_MEMORIES and rest:
        rest.pop(0)
    combined = protected + rest
    if len(combined) > MAX_MEMORIES:
        combined.sort(key=_utility_score, reverse=True)
        combined = combined[:MAX_MEMORIES]
    return combined


def _bridge_heuristics(project: Path | None, rules: list[dict[str, Any]], session_id: str) -> None:
    """Feed extracted KEEP/STOP/START/WHY rules into heuristics.py without queue.json (#787 BUG-02)."""
    if not rules:
        return
    try:
        heur = _sibling("heuristics.py")
        texts = [f"{r['polarity']}: {r['canonical_text']}" for r in rules]
        heur.extract_from_lessons(texts, limit=min(5, len(texts)), project=project, source=f"retro-{session_id[:16] or 'cli'}")
    except Exception:
        pass


def ingest_retrospective(
    project: Path | None,
    message: str,
    *,
    session_id: str = "",
    commit_sha: str = "",
    changed_surfaces: list[str] | None = None,
    failed_or_retried: bool = False,
) -> dict[str, Any]:
    """Parse retrospective text, persist 3-layer episode + memories + pending queue (#787)."""
    if os.environ.get("CHAOSENGINE_RETRO_MEMORY", "1").strip() == "0":
        return {"state": "disabled", "memories": [], "pending": [], "superseded": [], "digest_bytes": 0}

    parser = _sibling("retro_parser.py")
    parsed = parser.parse_retrospective(message)
    if not parsed["valid_sections"]:
        return {"state": "error", "error": "Missing required retrospective sections.", "memories": [], "pending": []}

    rdir = _workspace_retro_dir(project)
    now = _now_iso()
    belief = _read_json(rdir / "prospective-belief.json", {"confidence": "medium"})
    surprise = _classify_surprise(str(belief.get("confidence") or "medium"), failed_or_retried=failed_or_retried)

    # 1. Episode ledger (Insight -> Compilation -> Raw Anchor)
    ledger = _read_json(rdir / "retro-ledger.json", _empty_ledger())
    raw_episodes = ledger.get("episodes")
    episodes = list(raw_episodes) if isinstance(raw_episodes, list) else []
    ledger["episodes"] = episodes
    day_tag = datetime.now(UTC).strftime("%Y%m%d")
    day_seq = sum(1 for e in episodes if str(e.get("id") or "").startswith(f"EP-{day_tag}-")) + 1
    ep_id = f"EP-{day_tag}-{day_seq:02d}"
    compilation = " ".join(parsed["sections"]["what_happened"][:2] + parsed["sections"]["why_it_happened"][:2])[:280]
    episode = {
        "id": ep_id,
        "session_id": str(session_id or ""),
        "loop_depth": parsed["loop_depth"],
        "surprise_quadrant": surprise,
        "what_happened": parsed["sections"]["what_happened"],
        "why_it_happened": parsed["sections"]["why_it_happened"],
        "next_action": parsed["sections"]["next_action"],
        "compilation_summary": compilation,
        "raw_anchors": {
            "commit_sha": commit_sha or "",
            "changed_surfaces": list(changed_surfaces or []),
            "session_id": str(session_id or ""),
        },
        "created_at": now,
    }
    episodes.append(episode)
    ledger["episodes"] = episodes[-200:]

    # 2. Behavioral memories with ExpeL/ELITE reconciliation + PDCA 3-slot cap
    mem_doc = _read_json(rdir / "behavioral-memories.json", _empty_memories())
    items: list[dict[str, Any]] = list(mem_doc.get("items") or [])
    active_experiments = sum(1 for m in items if m.get("polarity") == "START" and m.get("status") == "experimenting")
    persisted_now: list[dict[str, Any]] = []
    superseded_now: list[dict[str, Any]] = []

    for rule in parsed["rules"]:
        pol = rule["polarity"]
        canon = rule["canonical_text"]
        scope = "user-global" if rule["portability_class"] in {"upstream-harness", "user-global"} else "workspace-local"
        merged = False
        new_toks = _tokens(canon)
        for existing in items:
            if existing.get("status") in {"superseded", "quarantined", "abandoned"}:
                continue
            if existing.get("polarity") == pol and _jaccard(_tokens(str(existing.get("text") or "")), new_toks) >= 0.72:
                existing["weight"] = int(existing.get("weight") or 1) + 1
                existing["last_verified_at"] = now
                anchors = existing.setdefault("evidence_links", {}).setdefault("raw_anchors", [])
                if f"episode:{ep_id}" not in anchors:
                    anchors.append(f"episode:{ep_id}")
                persisted_now.append(existing)
                merged = True
                break
        if merged:
            continue

        new_id = _next_id(items, "RET")
        supersedes: list[str] = []
        for existing in items:
            if existing.get("status") in {"superseded", "quarantined", "abandoned"}:
                continue
            if _is_antonym_conflict(str(existing.get("polarity") or ""), pol, str(existing.get("text") or ""), canon):
                existing["status"] = "superseded"
                existing["superseded_by"] = new_id
                supersedes.append(str(existing.get("id")))
                superseded_now.append(existing)

        status = "active"
        if pol == "START":
            if active_experiments < MAX_ACTIVE_EXPERIMENTS:
                status = "experimenting"
                active_experiments += 1
            else:
                status = "active"
        new_item = {
            "id": new_id,
            "polarity": pol,
            "status": status,
            "loop_depth": rule["loop_depth"],
            "scope": scope,
            "text": canon,
            "surfaces": rule["surfaces"],
            "weight": 2 if surprise in {"OF", "US"} else 1,
            "surprise_quadrant": surprise,
            "helpful_count": 0,
            "harmful_count": 0,
            "ignored_count": 0,
            "sessions_seen": 1,
            "evidence_links": {
                "episode_id": ep_id,
                "compilation_summary": compilation,
                "raw_anchors": [a for a in (f"episode:{ep_id}", f"commit:{commit_sha}" if commit_sha else "") if a],
            },
            "supersedes": supersedes,
            "superseded_by": None,
            "promotion_target": "executable-check" if rule["loop_depth"] == "double-loop" else None,
            "created_at": now,
            "last_verified_at": now,
        }
        items.append(new_item)
        persisted_now.append(new_item)

    mem_doc["items"] = _evict_memories(items)

    # 3. Unified upstream & pending approval queue (BUG-05 + P8)
    pend_doc = _read_json(rdir / "pending-approvals.json", _empty_pending())
    pend_items: list[dict[str, Any]] = list(pend_doc.get("items") or [])
    rejected_sigs = _load_rejected_sigs(rdir)
    existing_titles = {str(p.get("title") or "").casefold() for p in pend_items if p.get("status") in {"pending", "deferred"}}
    pending_now: list[dict[str, Any]] = []

    def _enqueue(title: str, *, origin: str, kind: str, portability: str, loop_depth: str, surfaces: list[str], source_id: str | None) -> None:
        clean_title = title.strip()
        if not clean_title or clean_title.casefold() in existing_titles or _rule_sig(clean_title) in rejected_sigs:
            return
        apr_id = _next_id(pend_items, "APR")
        row = {
            "id": apr_id,
            "origin_section": origin,
            "source_memory_id": source_id,
            "candidate_kind": kind,
            "portability_class": portability,
            "loop_depth": loop_depth,
            "title": clean_title[:160],
            "rationale": compilation[:200],
            "target_surface": ", ".join(surfaces),
            "proof_anchor": ep_id,
            "status": "pending",
            "tracked_url": None,
            "created_at": now,
            "updated_at": now,
        }
        pend_items.append(row)
        existing_titles.add(clean_title.casefold())
        pending_now.append(row)

    for draft in parsed["awaiting_approval"]:
        _enqueue(
            draft,
            origin="enhancements",
            kind="explicit-awaiting-approval",
            portability="upstream-harness",
            loop_depth=parsed["loop_depth"],
            surfaces=["harness"],
            source_id=None,
        )
    for mem in persisted_now:
        if mem.get("scope") == "user-global" and (mem.get("loop_depth") == "double-loop" or "hooks" in mem.get("surfaces", []) or "cli" in mem.get("surfaces", [])):
            _enqueue(
                str(mem.get("text") or ""),
                origin=f"{str(mem.get('polarity') or '').lower()}_doing",
                kind="double-loop-gate" if mem.get("loop_depth") == "double-loop" else "upstream-enhancement",
                portability="upstream-harness",
                loop_depth=str(mem.get("loop_depth") or "single-loop"),
                surfaces=list(mem.get("surfaces") or ["harness"]),
                source_id=str(mem.get("id")),
            )
    pend_doc["items"] = pend_items

    try:
        _atomic_write_json(rdir / "retro-ledger.json", ledger)
        _atomic_write_json(rdir / "behavioral-memories.json", mem_doc)
        _atomic_write_json(rdir / "pending-approvals.json", pend_doc)
    except OSError as exc:
        return {"state": "permission-denied", "error": str(exc), "path": str(rdir), "memories": [], "pending": []}

    # Sync user-global memories to user_paths.state_dir() / retro (partial-safe if unwritable)
    ui_state = "default" if (persisted_now or pending_now) else "empty"
    try:
        _sync_user_memories(project, mem_doc["items"])
        udir = _user_retro_dir()
        user_pend = _read_json(udir / "pending-approvals.json", _empty_pending())
        up_by_id = {str(p.get("id")): p for p in (user_pend.get("items") or []) if isinstance(p, dict)}
        for p in pend_items:
            up_by_id[str(p.get("id"))] = p
        user_pend["items"] = list(up_by_id.values())[-128:]
        _atomic_write_json(udir / "pending-approvals.json", user_pend)
    except OSError:
        ui_state = "partial"

    _bridge_heuristics(project, parsed["rules"], session_id)
    digest = wake_up_digest(project, max_bytes=MAX_WAKE_DIGEST_BYTES)
    return {
        "state": ui_state,
        "episode": episode,
        "memories": persisted_now,
        "superseded": superseded_now,
        "pending": pending_now,
        "active_experiments": active_experiments,
        "digest": digest,
        "digest_bytes": len(digest.encode("utf-8")),
    }


def list_memories(
    project: Path | None,
    *,
    polarity: str | None = None,
    status: str | None = None,
    scope: str = "all",
) -> list[dict[str, Any]]:
    collected: list[dict[str, Any]] = []
    seen_texts: set[str] = set()
    quarantined_texts: set[str] = set()
    sources: list[Path] = []
    ws_path = _workspace_retro_dir(project) / "behavioral-memories.json"
    if scope in {"all", "workspace"}:
        sources.append(ws_path)
    if scope in {"all", "user"}:
        sources.append(_user_retro_dir() / "behavioral-memories.json")
    for src in sources:
        doc = _read_json(src, _empty_memories())
        is_ws = src == ws_path
        for item in doc.get("items") or []:
            if not isinstance(item, dict):
                continue
            txt_key = str(item.get("text") or "").casefold()
            item_status = str(item.get("status") or "").casefold()
            if is_ws and item_status == "quarantined" and txt_key:
                quarantined_texts.add(txt_key)
            if not is_ws and txt_key in quarantined_texts:
                continue
            if polarity and str(item.get("polarity") or "").casefold() != polarity.casefold():
                continue
            if status and item_status != status.casefold():
                continue
            if txt_key in seen_texts:
                continue
            seen_texts.add(txt_key)
            collected.append(item)
    collected.sort(key=_utility_score, reverse=True)
    return collected


_PENDING_SCOPE_ALIASES = {
    "workspace": "workspace-local",
    "user": "user-global",
    "upstream": "upstream-harness",
}


def list_pending(project: Path | None, *, kind: str | None = None, scope: str | None = None) -> list[dict[str, Any]]:
    doc = _read_json(_workspace_retro_dir(project) / "pending-approvals.json", _empty_pending())
    mapped_scope = _PENDING_SCOPE_ALIASES.get(scope, scope) if scope else None
    out: list[dict[str, Any]] = []
    for item in doc.get("items") or []:
        if not isinstance(item, dict) or item.get("status") != "pending":
            continue
        if kind and item.get("candidate_kind") != kind:
            continue
        if mapped_scope and item.get("portability_class") != mapped_scope:
            continue
        out.append(item)
    return out


def update_pending_status(
    project: Path | None,
    apr_id: str,
    action: str,
    *,
    target: str = "local",
    track_url: str | None = None,
    reason: str = "",
    sessions: int = 3,
) -> dict[str, Any]:
    rdir = _workspace_retro_dir(project)
    doc = _read_json(rdir / "pending-approvals.json", _empty_pending())
    found: dict[str, Any] | None = None
    for item in doc.get("items") or []:
        if isinstance(item, dict) and item.get("id") == apr_id:
            found = item
            break
    if found is None:
        raise KeyError(f"unknown approval id: {apr_id}")
    now = _now_iso()
    if action == "approve":
        if target == "upstream":
            found["status"] = "tracked-upstream" if track_url else "approved-user"
            if track_url:
                found["tracked_url"] = track_url
        elif target == "user":
            found["status"] = "approved-user"
        else:
            found["status"] = "approved-local"
    elif action == "reject":
        found["status"] = "rejected"
        found["reject_reason"] = reason
        rej_path = rdir / "meta-archive" / "rejected.json"
        rej = _read_json(rej_path, {"signatures": [], "reasons": []})
        sigs = list(rej.get("signatures") or [])
        sig = _rule_sig(str(found.get("title") or ""))
        if sig not in sigs:
            sigs.append(sig)
        rej["signatures"] = sigs[-200:]
        _atomic_write_json(rej_path, rej)
    elif action == "defer":
        found["status"] = "deferred"
        found["defer_sessions"] = max(1, int(sessions))
    found["updated_at"] = now
    _atomic_write_json(rdir / "pending-approvals.json", doc)
    return found


def record_memory_feedback(project: Path | None, ret_id: str, *, outcome: str, note: str = "") -> dict[str, Any]:
    """Record Gain/Regression telemetry; auto-quarantine harmful rules and auto-adopt validated START rules (#787 P2/P6)."""
    if outcome not in {"helpful", "harmful"}:
        raise ValueError("outcome must be helpful or harmful")
    rdir = _workspace_retro_dir(project)
    doc = _read_json(rdir / "behavioral-memories.json", _empty_memories())
    target_item: dict[str, Any] | None = None
    for item in doc.get("items") or []:
        if isinstance(item, dict) and item.get("id") == ret_id:
            target_item = item
            break
    if target_item is None:
        raise KeyError(f"unknown memory id: {ret_id}")
    if outcome == "helpful":
        target_item["helpful_count"] = int(target_item.get("helpful_count") or 0) + 1
        target_item["weight"] = int(target_item.get("weight") or 1) + 1
    else:
        target_item["harmful_count"] = int(target_item.get("harmful_count") or 0) + 1
    helpful = int(target_item.get("helpful_count") or 0)
    harmful = int(target_item.get("harmful_count") or 0)
    if harmful >= 2 and harmful > helpful:
        target_item["status"] = "quarantined"
    elif target_item.get("polarity") == "START" and target_item.get("status") == "experimenting" and helpful >= 2 and harmful == 0:
        target_item["polarity"] = "KEEP"
        target_item["status"] = "adopted"
    if note:
        target_item["last_feedback_note"] = note[:160]
    target_item["last_verified_at"] = _now_iso()
    _atomic_write_json(rdir / "behavioral-memories.json", doc)
    if target_item.get("scope") == "user-global":
        with contextlib.suppress(OSError):
            _sync_user_memories(project, [target_item])
    return target_item


def promote_rule(project: Path | None, ret_id: str, *, to: str = "check") -> dict[str, Any]:
    """Promote high-weight rule to executable check or L2 skill draft (#787 P7)."""
    rdir = _workspace_retro_dir(project)
    doc = _read_json(rdir / "behavioral-memories.json", _empty_memories())
    item = next((m for m in (doc.get("items") or []) if isinstance(m, dict) and m.get("id") == ret_id), None)
    if item is None:
        raise KeyError(f"unknown memory id: {ret_id}")
    if int(item.get("weight") or 0) < 4 and int(item.get("helpful_count") or 0) < 3:
        raise ValueError(f"insufficient evidence for promotion on {ret_id} (need weight >= 4 or helpful >= 3)")
    target = to if to in {"check", "skill", "upstream-draft"} else "check"
    item["promotion_target"] = "executable-check" if target == "check" else ("workflow-skill" if target == "skill" else "upstream-draft")
    _atomic_write_json(rdir / "behavioral-memories.json", doc)
    if item.get("scope") == "user-global":
        with contextlib.suppress(OSError):
            _sync_user_memories(project, [item])
    slug = re.sub(r"[^a-z0-9]+", "_", str(item.get("id") or "rule").casefold()).strip("_")
    return {
        "id": ret_id,
        "promotion_target": item["promotion_target"],
        "l1_bytes_delta": 0,
        "artifact": (
            f"def check_{slug}(obs):\n    '''Zero-token check: {item.get('text')}'''\n    return []\n"
            if target == "check"
            else f"## {ret_id} ({item.get('polarity')})\n\n{item.get('text')}\n"
        ),
    }


def compute_meta_kpis(project: Path | None) -> dict[str, Any]:
    """Compute Darwin-Gödel Meta-RSI KPIs (#787 P9)."""
    rdir = _workspace_retro_dir(project)
    mem_doc = _read_json(rdir / "behavioral-memories.json", _empty_memories())
    pend_doc = _read_json(rdir / "pending-approvals.json", _empty_pending())
    archive_path = rdir / "meta-archive" / "archive.json"
    archive = _read_json(archive_path, {"versions": [{"id": "v1", "experiment_cap": MAX_ACTIVE_EXPERIMENTS, "dedupe_threshold": 0.72}]})
    mems = [m for m in (mem_doc.get("items") or []) if isinstance(m, dict)]
    pends = [p for p in (pend_doc.get("items") or []) if isinstance(p, dict)]
    total_gain = sum(int(m.get("helpful_count") or 0) for m in mems)
    total_reg = sum(int(m.get("harmful_count") or 0) for m in mems)
    stops = [m for m in mems if m.get("polarity") == "STOP"]
    suppressed = sum(1 for m in stops if int(m.get("harmful_count") or 0) == 0)
    resolved = sum(1 for p in pends if p.get("status") != "pending")
    promoted = sum(1 for m in mems if m.get("promotion_target") == "executable-check")
    return {
        "repeat_failure_suppression_rate": round(suppressed / max(1, len(stops)), 3),
        "gain_regression_ratio": round(total_gain / max(1, total_reg), 3),
        "approval_resolution_rate": round(resolved / max(1, len(pends)), 3),
        "executable_promotion_ratio": round(promoted / max(1, len(mems)), 3),
        "archive_versions": len(archive.get("versions") or []),
    }


def rollback_meta(project: Path | None, version_id: str) -> dict[str, Any]:
    rdir = _workspace_retro_dir(project)
    archive = _read_json(rdir / "meta-archive" / "archive.json", {"versions": []})
    for ver in archive.get("versions") or []:
        if isinstance(ver, dict) and ver.get("id") == version_id:
            return {"rolled_back_to": version_id, "config": ver}
    raise KeyError(f"unknown meta-archive version: {version_id}")


def show_episode(project: Path | None, *, episode_id: str | None = None, descend_id: str | None = None) -> dict[str, Any]:
    rdir = _workspace_retro_dir(project)
    ledger = _read_json(rdir / "retro-ledger.json", _empty_ledger())
    episodes = [e for e in (ledger.get("episodes") or []) if isinstance(e, dict)]
    if descend_id:
        mems = list_memories(project, scope="all")
        hit = next((m for m in mems if m.get("id") == descend_id), None)
        if hit is None:
            raise KeyError(f"unknown memory id: {descend_id}")
        ep_ref = (hit.get("evidence_links") or {}).get("episode_id")
        ep = next((e for e in episodes if e.get("id") == ep_ref), None)
        return {"memory": hit, "episode": ep}
    if not episodes:
        raise KeyError("no retrospective episodes recorded")
    if episode_id:
        ep = next((e for e in episodes if e.get("id") == episode_id), None)
        if ep is None:
            raise KeyError(f"unknown episode id: {episode_id}")
        return {"episode": ep}
    return {"episode": episodes[-1]}


def wake_up_digest(project: Path | None, *, max_bytes: int = MAX_WAKE_DIGEST_BYTES) -> str:
    """Build deterministic <= 320 B behavioral guardrail & pending-approval locator (#787 P10)."""
    if os.environ.get("CHAOSENGINE_RETRO_MEMORY", "1").strip() == "0":
        return ""
    mems = [
        m
        for m in list_memories(project, scope="all")
        if m.get("status") not in {"quarantined", "superseded", "abandoned"}
    ]
    stops = [m for m in mems if m.get("polarity") == "STOP"][:2]
    starts = [m for m in mems if m.get("polarity") == "START"][:1]
    keeps = [m for m in mems if m.get("polarity") == "KEEP"][:1]
    pending = list_pending(project)
    parts: list[str] = []
    for m in [*stops, *starts, *keeps]:
        txt = str(m.get("text") or "").strip()
        if len(txt) > 72:
            txt = txt[:69].rstrip() + "..."
        parts.append(f"[{m.get('polarity')}:{m.get('id')}] {txt}")
    if pending:
        cli_hint = _tool_cli_hint(project)
        parts.append(f"[retro] {len(pending)} pending -> python3 {cli_hint} retro pending")
    if not parts:
        return ""
    out = "\n".join(parts)
    while len(out.encode("utf-8")) > max_bytes and len(parts) > 1:
        parts.pop(0)
        out = "\n".join(parts)
    raw = out.encode("utf-8")
    if len(raw) > max_bytes:
        out = raw[: max_bytes - 3].decode("utf-8", errors="ignore").rstrip() + "..."
    return out
