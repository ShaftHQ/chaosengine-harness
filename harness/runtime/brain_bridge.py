"""Graphify and MemPalace bridge: anchors, temporal triples, tunnels, explain."""

from __future__ import annotations

import contextlib
import json
import sqlite3
import sys
from pathlib import Path
from typing import Any


def canonical_anchor(repo_rel_path: str, symbol: str | None = None) -> str:
    """POSIX ``path`` or ``path::symbol``."""
    text = str(repo_rel_path or "").replace("\\", "/").strip()
    while text.startswith("./"):
        text = text[2:]
    path = Path(text).as_posix() if text else ""
    symbol_text = str(symbol or "").strip()
    if symbol_text:
        return f"{path}::{symbol_text}"
    return path


def _palace(project: Path) -> Path:
    import runtime.stores as stores

    return stores.resolve_palace(project)


def _database(project: Path) -> Path:
    return _palace(project) / "knowledge_graph.sqlite3"


def _connect(project: Path) -> sqlite3.Connection:
    database = _database(project)
    database.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(database)
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS triples (
            subject TEXT NOT NULL,
            predicate TEXT NOT NULL,
            object TEXT NOT NULL,
            wing TEXT,
            room TEXT,
            valid_to TEXT
        )
        """
    )
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS tunnels (
            source_room TEXT NOT NULL,
            target_room TEXT NOT NULL,
            label TEXT NOT NULL,
            wing TEXT
        )
        """
    )
    return connection


def kg_query(project: Path, entity: str, *, include_expired: bool = False) -> dict[str, Any]:
    """Triples whose subject or object matches ``entity``."""
    wanted = str(entity or "").strip()
    if not wanted:
        return {"triples": [], "degraded": True, "reason": "empty-entity"}
    database = _database(project)
    if not database.is_file():
        return {"triples": [], "degraded": True, "reason": "kg-absent"}
    try:
        connection = sqlite3.connect(f"file:{database}?mode=ro", uri=True)
    except sqlite3.Error as error:
        return {"triples": [], "degraded": True, "reason": str(error)}
    with contextlib.closing(connection):
        try:
            rows = connection.execute(
                """
                SELECT subject, predicate, object, wing, room, valid_to
                FROM triples
                WHERE subject = ? OR object = ? OR subject LIKE ? OR object LIKE ?
                """,
                (wanted, wanted, f"%{wanted}%", f"%{wanted}%"),
            ).fetchall()
        except sqlite3.Error as error:
            return {"triples": [], "degraded": True, "reason": str(error)}
    triples = []
    for subject, predicate, obj, wing, room, valid_to in rows:
        if valid_to and not include_expired:
            continue
        triples.append(
            {
                "subject": subject,
                "predicate": predicate,
                "object": obj,
                "wing": wing,
                "room": room,
                "valid_to": valid_to,
            }
        )
    return {"triples": triples, "degraded": False}


def kg_invalidate(project: Path, entity: str) -> dict[str, Any]:
    """Close live triples that name ``entity``."""
    connection = _connect(project)
    try:
        cursor = connection.execute(
            """
            UPDATE triples SET valid_to = 'superseded'
            WHERE valid_to IS NULL AND (subject = ? OR object = ?)
            """,
            (entity, entity),
        )
        connection.commit()
        return {"ok": True, "updated": int(cursor.rowcount)}
    finally:
        connection.close()


def kg_record(
    project: Path,
    *,
    subject: str,
    predicate: str,
    obj: str,
    wing: str,
    room: str,
    supersedes: str | None = None,
) -> dict[str, Any]:
    """Write one temporal triple. ``supersedes`` invalidates the old entity first."""
    fields = {
        "subject": subject,
        "predicate": predicate,
        "object": obj,
        "wing": wing,
        "room": room,
    }
    if any(not str(value or "").strip() for value in fields.values()):
        return {"ok": False, "reason": "empty-field"}
    if supersedes:
        kg_invalidate(project, supersedes)
    connection = _connect(project)
    try:
        connection.execute(
            """
            INSERT INTO triples (subject, predicate, object, wing, room, valid_to)
            VALUES (?, ?, ?, ?, ?, NULL)
            """,
            (subject.strip(), predicate.strip(), obj.strip(), wing.strip(), room.strip()),
        )
        connection.commit()
    finally:
        connection.close()
    return {"ok": True, "triple": fields, "supersedes": supersedes}


def tunnel_link(
    project: Path,
    *,
    source_room: str,
    target_room: str,
    label: str,
    wing: str | None = None,
) -> dict[str, Any]:
    if not all(str(value or "").strip() for value in (source_room, target_room, label)):
        return {"ok": False, "reason": "empty-field"}
    connection = _connect(project)
    try:
        connection.execute(
            "INSERT INTO tunnels (source_room, target_room, label, wing) VALUES (?, ?, ?, ?)",
            (source_room.strip(), target_room.strip(), label.strip(), wing),
        )
        connection.commit()
    finally:
        connection.close()
    return {"ok": True, "source": source_room, "target": target_room, "label": label, "wing": wing}


def _graphify_explain(project: Path, symbol: str) -> dict[str, Any]:
    return {"symbol": symbol, "project": str(project), "degraded": False}


def _vault_anchor_notes(project: Path, symbol: str) -> list[dict[str, str]]:
    """Find domain wiki notes referencing ``path::symbol`` code anchors (#635)."""
    try:
        from runtime import user_overlay

        overlay = user_overlay.project_overlay(Path(project))
    except (OSError, ImportError):
        return []
    wiki = overlay / "wiki"
    if not wiki.is_dir() or not str(symbol or "").strip():
        return []
    anchor = canonical_anchor(symbol) if "::" in symbol else symbol.strip()
    short_sym = anchor.split("::", 1)[-1]
    notes: list[dict[str, str]] = []
    for path in sorted(wiki.rglob("*.md")):
        if not path.is_file() or path.name in {"index.md", "log.md"}:
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        if anchor in text or (short_sym and f"::{short_sym}" in text):
            notes.append({"path": path.relative_to(overlay).as_posix()})
    return notes


_VAULT_WIKILINK_RE = None
_VAULT_ANCHOR_RE = None


def sync_vault_links(project: Path) -> dict[str, Any]:
    """Sync compiled ``wiki/`` wikilinks and ``path::symbol`` anchors into ``knowledge_graph.sqlite3``."""
    import re

    global _VAULT_WIKILINK_RE, _VAULT_ANCHOR_RE
    if _VAULT_WIKILINK_RE is None:
        _VAULT_WIKILINK_RE = re.compile(r"(?<!!)\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|[^\]]*)?\]\]")
    if _VAULT_ANCHOR_RE is None:
        _VAULT_ANCHOR_RE = re.compile(r"\b([A-Za-z0-9_./-]+\.[A-Za-z0-9]+::[A-Za-z0-9_.-]+)\b")
    try:
        from runtime import user_overlay

        overlay = user_overlay.project_overlay(Path(project))
    except (OSError, ImportError):
        return {"ok": False, "reason": "overlay-unavailable", "triples": 0}
    wiki = overlay / "wiki"
    if not wiki.is_dir():
        return {"ok": True, "pages": 0, "triples": 0}
    notes = [
        p
        for p in sorted(wiki.rglob("*.md"))
        if p.is_file() and not p.is_symlink() and p.name not in {"index.md", "log.md"}
    ]
    rows: list[tuple[str, str, str, str, str]] = []
    for path in notes:
        rel_wiki = path.relative_to(wiki).with_suffix("").as_posix()
        room = path.parent.name
        text = path.read_text(encoding="utf-8", errors="ignore")
        for target in dict.fromkeys(m.strip() for m in _VAULT_WIKILINK_RE.findall(text) if m.strip()):
            rows.append((rel_wiki, "links_to", target, "wiki-vault", room))
        for raw_anchor in dict.fromkeys(_VAULT_ANCHOR_RE.findall(text)):
            rows.append((rel_wiki, "anchors", canonical_anchor(raw_anchor), "wiki-vault", room))
    try:
        connection = _connect(Path(project))
        try:
            connection.execute("DELETE FROM triples WHERE wing = 'wiki-vault'")
            if rows:
                connection.executemany(
                    "INSERT INTO triples (subject, predicate, object, wing, room, valid_to) VALUES (?, ?, ?, ?, ?, NULL)",
                    rows,
                )
            connection.commit()
        finally:
            connection.close()
    except sqlite3.Error as error:
        return {"ok": False, "reason": str(error), "pages": len(notes), "triples": 0}
    return {"ok": True, "pages": len(notes), "triples": len(rows)}


def explain_with_context(project: Path, symbol: str) -> dict[str, Any]:
    """One object joining a Graphify explain with MemPalace triples and wiki vault anchors."""
    anchor = canonical_anchor(symbol) if "::" in symbol else symbol
    structural = _graphify_explain(project, symbol)
    decisions = kg_query(project, anchor)
    tunnels: list[dict[str, Any]] = []
    database = _database(project)
    if database.is_file():
        try:
            connection = sqlite3.connect(f"file:{database}?mode=ro", uri=True)
            with contextlib.closing(connection):
                rows = connection.execute(
                    "SELECT source_room, target_room, label, wing FROM tunnels"
                ).fetchall()
            tunnels = [
                {"source": source, "target": target, "label": label, "wing": wing}
                for source, target, label, wing in rows
            ]
        except sqlite3.Error:
            decisions = {**decisions, "degraded": True}
    degraded = bool(structural.get("degraded") or decisions.get("degraded"))
    return {
        "structural": structural,
        "decisions": decisions,
        "tunnels": tunnels,
        "vault_notes": _vault_anchor_notes(project, symbol),
        "degraded": degraded,
    }


def _print(payload: dict[str, Any]) -> int:
    print(json.dumps(payload, sort_keys=True))
    return 0 if payload.get("ok", True) and not payload.get("degraded") else 1


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if not args or args[0] in {"-h", "--help"}:
        print("usage: brain map|kg-query|kg-add|tunnel|explain", file=sys.stderr)
        return 0 if args else 2
    command, rest = args[0], args[1:]
    project = Path.cwd()
    if command == "map":
        import runtime.stores as stores

        destination = stores._write_brain_map(project, stores.resolve_graph_out(project), stores.resolve_palace(project))
        return _print({"ok": True, "path": str(destination), "bytes": destination.stat().st_size})
    if command == "kg-query" and rest:
        payload = kg_query(project, rest[0], include_expired="--expired" in rest[1:])
        payload["ok"] = True
        return _print(payload)
    if command == "kg-add" and len(rest) >= 5:
        supersedes = rest[5] if len(rest) > 5 else None
        return _print(kg_record(project, subject=rest[0], predicate=rest[1], obj=rest[2], wing=rest[3], room=rest[4], supersedes=supersedes))
    if command == "tunnel" and len(rest) >= 3:
        wing = rest[3] if len(rest) > 3 else None
        return _print(tunnel_link(project, source_room=rest[0], target_room=rest[1], label=rest[2], wing=wing))
    if command == "explain" and rest:
        payload = explain_with_context(project, rest[0])
        payload["ok"] = not payload.get("degraded")
        return _print(payload)
    print("usage: brain map|kg-query|kg-add|tunnel|explain", file=sys.stderr)
    return 2
