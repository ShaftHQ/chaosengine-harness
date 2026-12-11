#!/usr/bin/env python3
"""Session plan autoseed + delegation/milestone merge. Stdlib only."""

from __future__ import annotations

import os
import re
import sys
import time
from pathlib import Path

_DIR = str(Path(__file__).resolve().parent)
if _DIR not in sys.path:
    sys.path.insert(0, _DIR)

import atomic_io  # noqa: E402
import plan_model  # noqa: E402
import task_ledger  # noqa: E402

DELEGATION_PREFIX = "dlg-"
DELEGATION_STATUSES = frozenset({"pending", "in_progress", "done", "failed", "skipped", "blocked"})
TERMINAL = frozenset({"done", "failed", "skipped", "blocked"})


def _now(now: float | None) -> float:
    return time.time() if now is None else now


def _task(task: str) -> str:
    if not task_ledger.NAME_RE.match(task):
        raise plan_model.PlanError([f"invalid task name: {task!r}"])
    return task


def _is_delegation(step: dict) -> bool:
    sid = str(step.get("id") or "")
    return sid.startswith(DELEGATION_PREFIX) or bool(step.get("delegation"))


def _find_step(plan: dict, step_id: str) -> dict | None:
    for step in plan.get("steps") or []:
        if isinstance(step, dict) and step.get("id") == step_id:
            return step
    return None


def _ensure_step(plan: dict, step_id: str, title: str) -> dict:
    step = _find_step(plan, step_id)
    if step is not None:
        if title and not str(step.get("title") or "").strip():
            step["title"] = plan_model.collapse(title)
        return step
    step = plan_model.blank_step(step_id, title or step_id, "pending")
    plan.setdefault("steps", []).append(step)
    return step


def _save_atomic(plan: dict) -> dict:
    canonical = plan_model.normalize(plan)
    path = plan_model.plan_path(canonical["task"])
    path.parent.mkdir(parents=True, exist_ok=True)
    atomic_io.atomic_write_json(path, canonical, indent=2, sort_keys=True)
    plan_model.write_active_checklist_projection(canonical)
    return canonical


def ensure_session_plan(
    task: str,
    *,
    goal: str = "Active session checklist",
    steps: list[dict] | None = None,
    session_id: str = "",
    terminal_key: str = "",
    now: float | None = None,
) -> dict:
    """Create plan if missing. Return normalized plan. Atomic."""
    name = _task(task)
    existing = plan_model.load(name)
    if existing is not None:
        return existing
    moment = _now(now)
    seed = steps if steps is not None else [plan_model.blank_step("s1", "Session started", "in_progress")]
    plan = plan_model.fresh_plan(name, list(seed), goal=goal, now=moment)
    saved = _save_atomic(plan)
    plan_model.seed_ledger(saved, now=moment)
    try:
        plan_model.bind_active_task(name, session_id=session_id, terminal_key=terminal_key)
    except (OSError, plan_model.PlanError):
        pass
    return saved


def record_delegation_start(
    task: str,
    step_id: str,
    title: str,
    *,
    note: str = "",
    now: float | None = None,
) -> dict:
    """Mark/create delegation step as in_progress. Atomic."""
    name = _task(task)
    plan = ensure_session_plan(name, now=now)
    plan = plan_model.project_status(name, plan_model.read_raw(name) or plan)
    step = _ensure_step(plan, step_id, title)
    if step.get("status") == "failed" or step.get("status") not in TERMINAL:
        step["status"] = "in_progress"
    if note:
        step["note"] = plan_model.collapse(note)
    moment = _now(now)
    plan = _save_atomic(plan)
    plan_model._status_row(name, step, now=moment)
    return plan_model.normalize(plan_model.project_status(name, plan_model.read_raw(name) or plan))


def record_delegation_end(
    task: str,
    step_id: str,
    *,
    status: str = "done",
    note: str = "",
    evidence: list[str] | None = None,
    now: float | None = None,
) -> dict:
    """Mark delegation step done/failed. Atomic."""
    if status not in DELEGATION_STATUSES:
        raise plan_model.PlanError([f"unknown status: {status}"])
    name = _task(task)
    plan = ensure_session_plan(name, now=now)
    plan = plan_model.project_status(name, plan_model.read_raw(name) or plan)
    step = _ensure_step(plan, step_id, step_id)
    step["status"] = status
    if note:
        step["note"] = plan_model.collapse(note)
    if evidence:
        built = [plan_model.build_evidence(spec) for spec in evidence]
        prior = step.get("evidence") or []
        seen = {
            (str(e.get("kind")), str(e.get("ref")), str(e.get("sha256") or ""))
            for e in prior
            if isinstance(e, dict)
        }
        merged = list(prior)
        for item in built:
            key = (str(item.get("kind")), str(item.get("ref")), str(item.get("sha256") or ""))
            if key not in seen:
                seen.add(key)
                merged.append(item)
        step["evidence"] = merged
    moment = _now(now)
    plan = _save_atomic(plan)
    plan_model._status_row(name, step, now=moment)
    return plan_model.normalize(plan_model.project_status(name, plan_model.read_raw(name) or plan))


def record_milestone_evidence(
    task: str,
    step_id: str,
    evidence: list[str] | str,
    *,
    note: str = "",
    now: float | None = None,
) -> dict:
    """Attach milestone evidence to a step without wiping status. Atomic."""
    name = _task(task)
    plan = ensure_session_plan(name, now=now)
    plan = plan_model.project_status(name, plan_model.read_raw(name) or plan)
    step = _ensure_step(plan, step_id, step_id)
    items = [evidence] if isinstance(evidence, str) else list(evidence)
    built = [plan_model.build_evidence(spec) for spec in items if str(spec).strip()]
    prior = step.get("evidence") or []
    seen = {(str(e.get("kind")), str(e.get("ref")), str(e.get("sha256") or "")) for e in prior if isinstance(e, dict)}
    merged = list(prior)
    for item in built:
        key = (str(item.get("kind")), str(item.get("ref")), str(item.get("sha256") or ""))
        if key not in seen:
            seen.add(key)
            merged.append(item)
    step["evidence"] = merged
    if note:
        step["note"] = plan_model.collapse(note)
    # don't downgrade done/failed; mark in_progress only if pending
    if step.get("status") not in TERMINAL:
        step["status"] = "in_progress"
    moment = _now(now)
    plan = _save_atomic(plan)
    plan_model._status_row(name, step, now=moment)
    return plan_model.normalize(plan_model.project_status(name, plan_model.read_raw(name) or plan))


def merge_todo_steps(existing: list[dict], folded: list[dict]) -> list[dict]:
    """Merge folded todo steps into existing plan steps.

    Preserves completed/terminal delegation steps that the folded payload
    doesn't know about. Updates matching steps from folded payload.
    """
    folded_ids = {str(step.get("id")) for step in folded if isinstance(step, dict)}
    merged: list[dict] = []
    # keep folded order/content for folded steps
    by_existing = {str(step.get("id")): step for step in existing if isinstance(step, dict)}
    for step in folded:
        sid = str(step.get("id"))
        old = by_existing.get(sid)
        if old and _is_delegation(old):
            # delegation step: preserve terminal status/evidence from existing
            if old.get("status") in TERMINAL:
                kept = dict(step)
                kept["status"] = old["status"]
                if old.get("evidence"):
                    kept["evidence"] = old["evidence"]
                if old.get("note") and not kept.get("note"):
                    kept["note"] = old["note"]
                kept["delegation"] = True
                merged.append(kept)
                continue
        merged.append(step)
    # append delegation steps missing from folded (especially completed ones)
    for step in existing:
        if not isinstance(step, dict):
            continue
        sid = str(step.get("id"))
        if sid in folded_ids:
            continue
        if _is_delegation(step):
            merged.append(step)
    return merged


_QUERY_STOPWORDS = frozenset({
    "the", "and", "for", "with", "from", "into", "this", "that", "step", "task",
    "run", "running", "check", "update", "work", "execute", "implement",
})


def _session_plan_name_from_id(session_id: str) -> str:
    raw = f"session-{session_id[:12]}" if session_id else "session"
    cleaned = re.sub(r"[^A-Za-z0-9_.-]", "-", raw)[:96].strip(".-") or "session"
    return cleaned if task_ledger.NAME_RE.match(cleaned) else "session"


def _latest_open_plan_in(
    root: Path,
    *,
    exclude: set[str] | None = None,
    session_id: str = "",
) -> str | None:
    """Return newest non-foreign plan under root that still has an open step."""
    if not root.is_dir():
        return None
    blocked = exclude or set()
    own_sess = _session_plan_name_from_id(session_id) if session_id else ""
    paths = [path for path in root.glob("*.plan.json") if path.is_file()]
    paths.sort(key=lambda path: (path.stat().st_mtime, path.name), reverse=True)
    for path in paths:
        task = path.name[: -len(".plan.json")]
        if not task_ledger.NAME_RE.match(task) or task in blocked:
            continue
        if session_id and task.startswith("session-") and task != own_sess:
            continue
        try:
            loaded = plan_model._load_from_dir(task, root)
        except (OSError, plan_model.PlanError):
            continue
        if loaded and any(
            isinstance(step, dict) and step.get("status") not in TERMINAL
            for step in loaded.get("steps") or []
        ):
            return task
    return None


def resolve_active_plan(
    project: Path | None = None,
    *,
    session_id: str = "",
    terminal_key: str = "",
) -> str:
    """Resolve the active plan task scoped to *session_id* / *terminal_key* without hijacking other tabs."""
    explicit = os.environ.get("CHAOS_ENGINE_PLAN_TASK", "").strip()
    if explicit and task_ledger.NAME_RE.match(explicit):
        return explicit
    explicit_sid = str(session_id or "").strip()
    explicit_tkey = str(terminal_key or "").strip()
    sid = explicit_sid or ("" if explicit_tkey else plan_model.user_paths.resolve_env_session_id())
    active = plan_model.read_active_session(root=project, session_id=explicit_sid, terminal_key=explicit_tkey)
    if active is not None:
        bound = str(active.get("task") or "").strip()
        if bound and task_ledger.NAME_RE.match(bound):
            return bound
        return _session_plan_name_from_id(str(active.get("sessionId") or sid).strip())
    foreign = plan_model.foreign_bound_tasks(root=project, session_id=explicit_sid, terminal_key=explicit_tkey)
    candidate = _latest_open_plan_in(task_ledger.tasks_root(), exclude=foreign, session_id=sid)
    if candidate:
        return candidate
    if project is not None and not os.environ.get("CHAOS_ENGINE_TASKS_DIR"):
        local_tasks = plan_model._state_dir_for(Path(project)) / "tasks"
        if local_tasks.is_dir():
            candidate = _latest_open_plan_in(local_tasks, exclude=foreign, session_id=sid)
            if candidate:
                return candidate
    return _session_plan_name_from_id(sid) if sid else "session"


def _meaningful_words(text: str) -> set[str]:
    return {
        w
        for w in re.findall(r"[a-z0-9]+", text.casefold())
        if len(w) >= 2 and w not in _QUERY_STOPWORDS
    }


def _marker_score(query: str, title: str, step_id: str) -> int:
    q = query.casefold()
    t = title.casefold()
    score = 0
    for m in re.findall(r"\b(?:slice|step|wave|stage)\s+(\d+(?:\.\d+)?)\b", q):
        if re.search(rf"\b(?:slice|step|wave|stage)\s+{re.escape(m)}\b", t) or step_id.casefold() == f"s{m}":
            score += 4
    for num in re.findall(r"#(\d+)\b", q):
        if f"#{num}" in t:
            score += 4
    if "review" in q and "review" in t:
        score += 3
    if ("gh pr" in q or "pull request" in q or re.search(r"\bpr\b", q)) and (
        "pull request" in t or re.search(r"\bpr\b", t) or "draft pr" in t
    ):
        score += 3
    if "git commit" in q or re.search(r"\bcommit\b", q):
        if "commit" in t:
            score += 2
    if "git push" in q or re.search(r"\bpush\b", q):
        if "push" in t:
            score += 2
    if any(tok in q for tok in ("pytest", "unittest", "test")):
        if any(tok in t for tok in ("pytest", "test", "verify")):
            score += 2
    return score


def match_step(
    plan: dict,
    query: str,
    *,
    statuses: frozenset[str] | None = None,
    allow_sequential: bool = False,
) -> dict | None:
    """Deterministically match a plan step by id, markers, or >=2 word overlap."""
    steps = [
        step
        for step in (plan.get("steps") or [])
        if isinstance(step, dict) and (statuses is None or step.get("status") in statuses)
    ]
    if not steps:
        return None
    q_words = set(re.findall(r"[a-z0-9_-]+", query.casefold()))
    for step in steps:
        sid = str(step.get("id") or "")
        if sid and sid.casefold() in q_words:
            return step

    q_meaningful = _meaningful_words(query)
    best_marker: tuple[int, int, int, int, dict] | None = None
    best_overlap: tuple[int, int, int, dict] | None = None
    for idx, step in enumerate(steps):
        title = f"{step.get('title') or ''} {step.get('intent') or ''}"
        overlap = len(q_meaningful & _meaningful_words(title))
        m_score = _marker_score(query, str(step.get("title") or ""), str(step.get("id") or ""))
        active_bias = 1 if step.get("status") == "in_progress" else 0
        if m_score > 0:
            rank = (m_score, overlap, active_bias, -idx)
            if best_marker is None or rank > best_marker[:4]:
                best_marker = (*rank, step)
        if overlap >= 2:
            rank_ov = (overlap, active_bias, -idx)
            if best_overlap is None or rank_ov > best_overlap[:3]:
                best_overlap = (*rank_ov, step)

    if best_marker is not None:
        return best_marker[4]
    if best_overlap is not None:
        return best_overlap[3]
    if allow_sequential:
        for step in steps:
            if step.get("status") == "in_progress":
                return step
        for step in steps:
            if step.get("status") == "pending":
                return step
        return steps[0]
    return None


def advance_matching_step(
    task: str,
    query: str,
    *,
    to_status: str,
    active_text: str = "",
    evidence: list[str] | None = None,
    note: str = "",
    allow_sequential: bool = False,
    now: float | None = None,
) -> dict | None:
    """Match an open step in an existing plan and transition it atomically."""
    if to_status not in DELEGATION_STATUSES:
        raise plan_model.PlanError([f"unknown status: {to_status}"])
    name = _task(task)
    plan = plan_model.load(name)
    if plan is None:
        return None
    allowed = frozenset({"in_progress", "pending"})
    target = match_step(plan, query, statuses=allowed, allow_sequential=allow_sequential)
    if target is None:
        return None
    target["status"] = to_status
    if active_text:
        target["activeText"] = plan_model.collapse(active_text)
    if note:
        target["note"] = plan_model.collapse(note)
    if evidence:
        built = [plan_model.build_evidence(spec) for spec in evidence if str(spec).strip()]
        prior = target.get("evidence") or []
        seen = {
            (str(e.get("kind")), str(e.get("ref")), str(e.get("sha256") or ""))
            for e in prior
            if isinstance(e, dict)
        }
        merged = list(prior)
        for item in built:
            key = (str(item.get("kind")), str(item.get("ref")), str(item.get("sha256") or ""))
            if key not in seen:
                seen.add(key)
                merged.append(item)
        target["evidence"] = merged
    moment = _now(now)
    saved = _save_atomic(plan)
    plan_model._status_row(name, target, now=moment)
    return plan_model.normalize(plan_model.project_status(name, plan_model.read_raw(name) or saved))


def reconcile_plan_milestones(
    task: str,
    *,
    cwd: Path | None = None,
    evidence: list[str] | None = None,
    now: float | None = None,
) -> tuple[dict | None, str]:
    """Advance any supplied milestone evidence and report a 1-line sync reminder if open steps remain."""
    del cwd  # Reserved for repository-scoped heuristics.
    if not task_ledger.NAME_RE.match(task):
        return None, ""
    plan = plan_model.load(task)
    if plan is None:
        return None, ""
    if evidence:
        for spec in evidence:
            if str(spec).strip():
                updated = advance_matching_step(
                    task,
                    str(spec),
                    to_status="done",
                    evidence=[str(spec)],
                    now=now,
                )
                if updated is not None:
                    plan = updated
    steps = [step for step in (plan.get("steps") or []) if isinstance(step, dict)]
    open_steps = [step for step in steps if step.get("status") not in TERMINAL]
    if not open_steps:
        return plan, ""
    done, total = plan_model.progress(plan)
    in_prog = sum(1 for step in open_steps if step.get("status") == "in_progress")
    if task != "session" or done == 0 or in_prog > 0:
        return plan, f"Plan sync: `{task}` has {len(open_steps)} open step(s) ({done}/{total} done)."
    return plan, ""
