#!/usr/bin/env python3
"""Obsidian-compatible raw/ + wiki/ domain knowledge vault manager (#635). Stdlib only."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from datetime import date, datetime, timezone
from pathlib import Path

from runtime import explore, user_overlay

_KIND_DIRS = {
    "domain": "domain",
    "entity": "entities",
    "entities": "entities",
    "concept": "concepts",
    "concepts": "concepts",
    "decision": "decisions",
    "decisions": "decisions",
}
_REQUIRED_FM = ("title", "type", "tags", "sources", "updated_at", "verified_by", "status")
_WIKILINK_RE = re.compile(r"(?<!!)\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|[^\]]*)?\]\]")


def _atomic_write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.tmp.{os.getpid()}")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def _slugify(title: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", title.casefold()).strip("-")
    return slug or "note"


def _parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, text
    meta: dict[str, str] = {}
    end_idx = None
    for idx, line in enumerate(lines[1:], start=1):
        if line.strip() in {"---", "..."}:
            end_idx = idx
            break
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    if end_idx is None:
        return {}, text
    return meta, "\n".join(lines[end_idx + 1 :])


def _wiki_note_paths(overlay: Path) -> list[Path]:
    wiki = overlay / "wiki"
    if not wiki.is_dir():
        return []
    return [
        p
        for p in sorted(wiki.rglob("*.md"))
        if p.is_file() and not p.is_symlink() and p.name not in {"index.md", "log.md"}
    ]


def _raw_source_paths(overlay: Path) -> list[Path]:
    raw = overlay / "raw"
    if not raw.is_dir():
        return []
    return [
        p
        for p in sorted(raw.rglob("*"))
        if p.is_file()
        and not p.is_symlink()
        and "assets" not in p.relative_to(raw).parts
        and not p.name.startswith(".")
    ]


def _state_path(project: Path) -> Path:
    return Path(project) / ".chaos-engine-state" / "vault-state.json"


def _load_processed_hashes(project: Path, overlay: Path) -> set[str]:
    known: set[str] = set()
    st = _state_path(project)
    if st.is_file():
        try:
            data = json.loads(st.read_text(encoding="utf-8"))
            known.update(str(x) for x in (data.get("processed") or []))
        except (OSError, ValueError, AttributeError):
            pass
    for note in _wiki_note_paths(overlay):
        meta, _body = _parse_frontmatter(note.read_text(encoding="utf-8", errors="ignore"))
        src = meta.get("sources", "")
        for p in _raw_source_paths(overlay):
            rel = p.relative_to(overlay).as_posix()
            if rel in src or p.name in src:
                known.add(rel)
    return known


def scan_raw(project: Path) -> dict[str, object]:
    """List raw/ sources and identify unprocessed drops."""
    project = Path(project)
    overlay = user_overlay.project_overlay(project)
    known = _load_processed_hashes(project, overlay)
    raw_items: list[dict[str, str]] = []
    unprocessed: list[str] = []
    for path in _raw_source_paths(overlay):
        rel = path.relative_to(overlay).as_posix()
        digest = hashlib.sha256(path.read_bytes()).hexdigest()[:16]
        done = rel in known or digest in known
        raw_items.append({"path": rel, "sha256": digest, "processed": str(done).lower()})
        if not done:
            unprocessed.append(rel)
    return {"overlay": str(overlay), "raw": raw_items, "unprocessed": unprocessed}


def status(project: Path) -> dict[str, object]:
    """Summarize vault health and raw/wiki counts."""
    project = Path(project)
    overlay = user_overlay.project_overlay(project)
    notes = _wiki_note_paths(overlay)
    raw_info = scan_raw(project)
    return {
        "overlay": str(overlay),
        "vault_mode": user_overlay.vault_mode(project),
        "wiki_pages": len(notes),
        "raw_sources": len(raw_info["raw"]),
        "unprocessed_raw": len(raw_info["unprocessed"]),
        "unprocessed": raw_info["unprocessed"],
        "index_exists": (overlay / "wiki" / "index.md").is_file(),
    }


def sync_bridges(project: Path) -> dict[str, object]:
    """Fail-open sync of compiled vault pages into MemPalace overlay index and Graphify KG."""
    project = Path(project)
    overlay_sync: dict[str, object] = {}
    kg_sync: dict[str, object] = {}
    try:
        overlay_sync = explore.reindex(project)
    except Exception:
        overlay_sync = {"ok": False}
    try:
        from runtime import brain_bridge

        kg_sync = brain_bridge.sync_vault_links(project)
    except Exception:
        kg_sync = {"ok": False}
    return {"overlay": overlay_sync, "kg": kg_sync}


def rebuild_index(project: Path, *, sync: bool = True) -> dict[str, object]:
    """Regenerate ``<overlay>/wiki/index.md`` from wiki page frontmatter and first summary lines."""
    project = Path(project)
    overlay = user_overlay.project_overlay(project)
    user_overlay.ensure_skeleton(overlay)
    notes = _wiki_note_paths(overlay)
    rows: list[str] = [
        "# Wiki Index",
        "",
        "Master catalog of compiled domain notes (`wiki/`). Regenerated by `tool.py vault rebuild-index`.",
        "",
        "| Page | Type | Tags | Summary |",
        "| :--- | :--- | :--- | :--- |",
    ]
    for path in notes:
        text = path.read_text(encoding="utf-8", errors="replace")
        meta, body = _parse_frontmatter(text)
        rel = path.relative_to(overlay / "wiki").with_suffix("").as_posix()
        kind = meta.get("type") or path.parent.name
        tags = meta.get("tags") or "[]"
        summary = ""
        for line in body.splitlines():
            s = line.strip()
            if s and not s.startswith("#"):
                summary = s[:100].replace("|", "/")
                break
        rows.append(f"| [[{rel}]] | {kind} | {tags} | {summary or '-'} |")
    index_path = overlay / "wiki" / "index.md"
    _atomic_write(index_path, "\n".join(rows) + "\n")
    result: dict[str, object] = {"index": str(index_path), "pages": len(notes)}
    if sync:
        result["bridges"] = sync_bridges(project)
    return result


def _append_log(overlay: Path, entry: str) -> None:
    log_path = overlay / "wiki" / "log.md"
    existing = log_path.read_text(encoding="utf-8") if log_path.is_file() else user_overlay.WIKI_LOG_TEMPLATE
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    if existing and not existing.endswith("\n"):
        existing += "\n"
    _atomic_write(log_path, existing + f"- `{stamp}` {entry}\n")


def file_back(
    project: Path,
    *,
    title: str,
    kind: str = "decision",
    body: str = "",
    sources: list[str] | tuple[str, ...] = (),
    tags: list[str] | tuple[str, ...] = (),
    links: list[str] | tuple[str, ...] = (),
    verified_by: str = "chaos-engine",
) -> dict[str, object]:
    """Compile or file back a new Q&A analysis, ADR, concept, or domain rule into ``wiki/``."""
    project = Path(project)
    overlay = user_overlay.project_overlay(project)
    user_overlay.ensure_skeleton(overlay)
    subdir = _KIND_DIRS.get(kind.strip().casefold(), "decisions")
    note_path = overlay / "wiki" / subdir / f"{_slugify(title)}.md"
    today = date.today().isoformat()
    link_targets = list(dict.fromkeys([*links, "index"]))
    if len(link_targets) < 2 and subdir != "decisions":
        link_targets.append("decisions")
    seen_tags = json.dumps(list(tags))
    seen_sources = json.dumps(list(sources))
    lines = [
        "---",
        f"title: {title}",
        f"type: {subdir.rstrip('s') if subdir != 'entities' else 'entity'}",
        f"tags: {seen_tags}",
        f"sources: {seen_sources}",
        f"updated_at: {today}",
        f"verified_by: {verified_by}",
        "status: active",
        "---",
        "",
        f"# {title}",
        "",
        body.strip() or "Domain analysis filed from verified investigation.",
        "",
        "## Links",
        "",
        " ".join(f"[[{item}]]" for item in link_targets),
        "",
    ]
    _atomic_write(note_path, "\n".join(lines))
    rel = note_path.relative_to(overlay).as_posix()
    _append_log(overlay, f"file-back `{rel}` from sources={seen_sources}")
    idx = rebuild_index(project)
    return {"path": str(note_path), "relative": rel, "index_pages": idx["pages"]}


def ingest(project: Path, *, name: str, content: str) -> dict[str, object]:
    """Drop a new immutable clip into ``<overlay>/raw/`` without overwriting an existing file."""
    project = Path(project)
    overlay = user_overlay.project_overlay(project)
    user_overlay.ensure_skeleton(overlay)
    clean_name = Path(name).name
    target = overlay / "raw" / clean_name
    if target.exists():
        raise FileExistsError(f"Overlay raw/ file already exists (immutable): {target}")
    _atomic_write(target, content)
    _append_log(overlay, f"ingest `raw/{clean_name}`")
    return {"path": str(target), "relative": f"raw/{clean_name}"}


def lint(project: Path) -> list[dict[str, str]]:
    """Run Obsidian vault lint checks: broken wikilinks, orphans, frontmatter, staleness, duplicates, secrets."""
    project = Path(project)
    overlay = user_overlay.project_overlay(project)
    notes = _wiki_note_paths(overlay)
    findings: list[dict[str, str]] = []
    known_targets: set[str] = {"index", "log"}
    for path in notes:
        known_targets.add(path.stem.casefold())
        known_targets.add(path.relative_to(overlay / "wiki").with_suffix("").as_posix().casefold())
    for raw_file in _raw_source_paths(overlay):
        known_targets.add(raw_file.name.casefold())
        known_targets.add(raw_file.relative_to(overlay).as_posix().casefold())
    max_days = user_overlay.max_age_days(project)
    today = date.today()
    bodies: dict[str, str] = {}
    for path in notes:
        rel = path.relative_to(overlay).as_posix()
        text = path.read_text(encoding="utf-8", errors="replace")
        meta, body = _parse_frontmatter(text)
        missing = [k for k in _REQUIRED_FM if k not in meta]
        if missing:
            findings.append({"code": "missing-frontmatter", "path": rel, "detail": ", ".join(missing)})
        updated = meta.get("updated_at", "")
        if updated:
            try:
                age = (today - date.fromisoformat(updated[:10])).days
                if age > max_days:
                    findings.append({"code": "stale", "path": rel, "detail": f"age={age}d > {max_days}d"})
            except ValueError:
                findings.append({"code": "stale", "path": rel, "detail": f"invalid updated_at={updated}"})
        if explore.secret_hits(text):
            findings.append({"code": "secret-leak", "path": rel, "detail": "potential secret token in note"})
        links = _WIKILINK_RE.findall(body)
        if len(links) < 2:
            findings.append({"code": "orphan", "path": rel, "detail": f"outbound wikilinks={len(links)} < 2"})
        for raw_target in links:
            norm = raw_target.strip().casefold()
            if norm not in known_targets and Path(norm).name not in known_targets:
                findings.append({"code": "broken-wikilink", "path": rel, "detail": f"[[{raw_target}]]"})
        if body.strip():
            bodies[rel] = body
    for left, right, score in explore.near_duplicates(bodies):
        findings.append({"code": "near-duplicate", "path": right, "detail": f"similar to {left} ({score:.2f})"})
    return findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Obsidian-compatible raw/ + wiki/ domain vault CLI (#635).")
    sub = parser.add_subparsers(dest="cmd", required=True)
    for name in ("status", "scan-raw", "rebuild-index", "lint", "sync"):
        p = sub.add_parser(name)
        p.add_argument("--project", type=Path, default=Path("."))
    fb = sub.add_parser("file-back")
    fb.add_argument("--project", type=Path, default=Path("."))
    fb.add_argument("--title", required=True)
    fb.add_argument("--kind", default="decision")
    fb.add_argument("--body", default="")
    fb.add_argument("--sources", default="")
    fb.add_argument("--tags", default="")
    fb.add_argument("--links", default="")
    fb.add_argument("--verified-by", default="chaos-engine")
    ig = sub.add_parser("ingest")
    ig.add_argument("--project", type=Path, default=Path("."))
    ig.add_argument("--name", required=True)
    ig.add_argument("--content", default="")
    args = parser.parse_args(argv)
    if args.cmd == "status":
        print(json.dumps(status(args.project), sort_keys=True))
        return 0
    if args.cmd == "scan-raw":
        print(json.dumps(scan_raw(args.project), sort_keys=True))
        return 0
    if args.cmd == "rebuild-index":
        print(json.dumps(rebuild_index(args.project), sort_keys=True))
        return 0
    if args.cmd == "sync":
        print(json.dumps(sync_bridges(args.project), sort_keys=True))
        return 0
    if args.cmd == "lint":
        found = lint(args.project)
        print(json.dumps({"ok": not found, "findings": found}, sort_keys=True))
        return 1 if found else 0
    if args.cmd == "file-back":
        split = lambda s: [x.strip() for x in str(s or "").split(",") if x.strip()]
        res = file_back(
            args.project,
            title=args.title,
            kind=args.kind,
            body=args.body,
            sources=split(args.sources),
            tags=split(args.tags),
            links=split(args.links),
            verified_by=args.verified_by,
        )
        print(json.dumps(res, sort_keys=True))
        return 0
    if args.cmd == "ingest":
        print(json.dumps(ingest(args.project, name=args.name, content=args.content), sort_keys=True))
        return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
