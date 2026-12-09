from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

def retrieve(
    query: str,
    *,
    store: str | None = None,
    project: Path | None = None,
    dry_run: bool = False,
    recheck: bool = False,
    host: str | None = None,
    mode: str = "search",
    account: bool = True,
    wing: str | None = None,
    room: str | None = None,
) -> dict[str, Any]:
    cleaned = " ".join(str(query).split())
    if not cleaned:
        raise ValueError("query required")
    if len(cleaned) > QUERY_MAX:
        raise ValueError(f"query exceeds {QUERY_MAX} characters")
    root = project_root(project)
    if store is None and mode != "impact":
        return _retrieve_routed(cleaned, root, dry_run=dry_run, recheck=recheck, account=account)
    chosen = "graphify" if mode == "impact" and store in {None, "graphify"} else pick_store(cleaned, store)
    receipt: dict[str, Any] = {
        "schemaVersion": 1,
        "kind": "retrieve-orchestrator",
        "store": chosen,
        "query": cleaned,
        "policy": "one-store-one-attempt",
        "route": {
            "reason": "impact-mode" if mode == "impact" and store in {None, "graphify"} else "explicit-store"
        },
    }
    if dry_run:
        receipt["status"] = STATUS_SKIPPED
        receipt["reason"] = "dry-run"
        return receipt
    recorded = _recorded_mismatch(root, chosen, recheck)
    if recorded is not None:
        receipt.update(recorded)
        return receipt
    direct = _graphify_direct(root, cleaned, mode, chosen)
    docs = _docs_answer(root, cleaned) if chosen == "graphify" else None
    if chosen == "live":
        outcome = _live_store_outcome(root, cleaned)
    elif mode == "impact" and direct is not None:
        # A contract flag is not a Graphify walk seed. Keep the local impact
        # ranking instead of the no-rare-token skip (#7824).
        outcome = direct
    elif docs is not None:
        outcome = docs
    elif _skip_no_rare_before_store(chosen, cleaned):
        outcome = {
            "status": STATUS_SKIPPED,
            "reason": "no-rare-token",
            "hits": [],
            "query": cleaned,
            "excerpt": "",
            "bytes": 0,
        }
    elif direct is not None:
        outcome = direct
    else:
        scope = {key: value for key, value in (("wing", wing), ("room", room)) if value}
        outcome = _keep_store_path_or_skip_no_rare(
            chosen, cleaned, _run_store(root, chosen, cleaned, scope or None)
        )
    receipt.update(outcome)
    mindset = _mindset()
    if (
        account
        and mindset is not None
        and receipt.get("status") in {STATUS_USED, STATUS_SKIPPED}
    ):
        hits = receipt.get("hits") if isinstance(receipt.get("hits"), list) else []
        paths = [str(hit.get("path")) for hit in hits if isinstance(hit, dict) and hit.get("path")]
        try:
            mindset.record_retrieve_usage(
                root,
                store=chosen,
                hit_count=len(hits),
                byte_size=int(receipt.get("bytes") or 0),
                paths=paths,
            )
            _note_cited_usage(root, mindset, paths)
        except (OSError, TypeError, ValueError):
            # Hit accounting is best-effort and must not fail the retrieve.
            pass
    if chosen == "graphify" and subprocess.run is _REAL_RUN:
        receipt["freshness"] = graph_freshness_field(root)
    _commit_retrieve_receipt(root, chosen, cleaned, receipt)
    return receipt



def heuristics_retrieve(top: int = 3, project: Path | None = None) -> dict[str, Any]:
    """Once-per-task ERL heuristic retrieve (#5656); never SessionStart prose."""
    path = Path(__file__).resolve().with_name("heuristics.py")
    if not path.is_file():
        return {
            "schemaVersion": 1,
            "kind": "heuristics-retrieve",
            "status": STATUS_DEGRADED,
            "reason": "heuristics.py missing",
            "items": [],
        }
    import importlib.util as _ilu

    spec = _ilu.spec_from_file_location("chaos_engine_heuristics_retrieve", path)
    if spec is None or spec.loader is None:
        return {
            "schemaVersion": 1,
            "kind": "heuristics-retrieve",
            "status": STATUS_DEGRADED,
            "reason": "heuristics loader failed",
            "items": [],
        }
    mod = _ilu.module_from_spec(spec)
    spec.loader.exec_module(mod)
    items = mod.retrieve_top(top, project)
    return {
        "schemaVersion": 1,
        "kind": "heuristics-retrieve",
        "status": STATUS_USED if items else STATUS_SKIPPED,
        "store": "heuristics",
        "top": top,
        "items": items,
        "policy": "once-per-task",
    }


_QUERY_FORM = 'tool.py retrieve --store graphify "<query>"'
_OPTION_VALUES = frozenset({"--store", "--project", "--host", "--mode", "--top", "--query"})


def _positional_indexes(argv: list[str]) -> list[int]:
    indexes: list[int] = []
    index = 0
    while index < len(argv):
        token = argv[index]
        if token in _OPTION_VALUES:
            index += 2
            continue
        if token.startswith("-"):
            index += 1
            continue
        indexes.append(index)
        index += 1
    return indexes


def _flag_value(argv: list[str], name: str) -> str | None:
    prefix = f"{name}="
    for index, token in enumerate(argv):
        if token == name and index + 1 < len(argv):
            return argv[index + 1]
        if token.startswith(prefix):
            return token[len(prefix) :]
    return None


def _promote_leading_store(argv: list[str]) -> list[str]:
    """A store name plus a following query is ``--store``. A lone store name stays the query."""
    indexes = _positional_indexes(argv)
    if (
        len(indexes) < 2
        or argv[indexes[0]] not in STORES
        or _flag_value(argv, "--store") is not None
    ):
        return argv
    store = argv[indexes[0]]
    query = " ".join(argv[index] for index in indexes[1:])
    drop = set(indexes)
    kept = [token for index, token in enumerate(argv) if index not in drop]
    kept.extend(["--store", store, query])
    return kept


def main(argv: list[str] | None = None) -> int:
    raw = list(sys.argv[1:] if argv is None else argv)
    if raw and raw[0] == "heuristics":
        parser = argparse.ArgumentParser(description="ERL heuristic retrieve once per task")
        parser.add_argument("--top", type=int, default=3)
        parser.add_argument("--project", type=Path, default=None)
        args = parser.parse_args(raw[1:])
        try:
            receipt = heuristics_retrieve(args.top, args.project)
        except ValueError as error:
            print(str(error), file=sys.stderr)
            return 2
        print(json.dumps(receipt, sort_keys=True))
        return 0
    raw = _promote_leading_store(raw)
    # Custom parser that rejects --conversation and unknown flags with clear hints.
    class _RetrieveParser(argparse.ArgumentParser):
        def error(self, message):  # noqa: D102
            has_conv = any(
                tok == "--conversation" or tok.startswith("--conversation=") or tok == "-conversation"
                for tok in raw
            )
            if has_conv:
                hint = (
                    "retrieve is not a conversation store; use:\n"
                    '  tool.py retrieve --store graphify|mempalace "<query>"\n'
                    "  tool.py resume [TASK]"
                )
                for stream in (sys.stdout, sys.stderr):
                    print(hint, file=stream)
                raise SystemExit(2)
            self.print_usage(sys.stderr)
            legal = (
                'legal forms: tool.py retrieve --store graphify|mempalace "<query>"\n'
                "             tool.py resume [TASK]"
            )
            for stream in (sys.stdout, sys.stderr):
                print(legal, file=stream)
            raise SystemExit(2)

    parser = _RetrieveParser(description=__doc__)
    parser.add_argument("query", nargs="?", default="")
    parser.add_argument(
        "--query",
        dest="query_flag",
        default=None,
        help="alias of the positional query",
    )
    parser.add_argument("--store", default=None)
    parser.add_argument("--wing", default=None)
    parser.add_argument("--room", default=None)
    parser.add_argument("--project", type=Path, default=None)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--host", default=os.environ.get("CHAOS_ENGINE_HOST"))
    parser.add_argument("--mode", choices=RETRIEVE_MODES, default="search")
    parser.add_argument("--scope", choices=("overlay", "mix"), default=None)
    parser.add_argument(
        "--recheck", action="store_true", help="re-probe MemPalace after a backend repair"
    )
    try:
        args = parser.parse_args(raw)
    except SystemExit as exc:
        raise SystemExit(exc.code) from None
    if args.query_flag is not None and args.query and args.query != args.query_flag:
        print(_QUERY_FORM, file=sys.stderr)
        return 2
    query = args.query_flag if args.query_flag is not None else args.query
    if args.scope == "overlay":
        import runtime.explore as explore_mod

        print(json.dumps(explore_mod.retrieve_overlay(args.project or Path("."), query), sort_keys=True))
        return 0
    try:
        receipt = retrieve(
            query,
            store=args.store,
            project=args.project,
            dry_run=args.dry_run,
            recheck=args.recheck,
            host=args.host,
            mode=args.mode,
            wing=args.wing,
            room=args.room,
        )
    except ValueError as error:
        print(str(error), file=sys.stderr)
        return 2
    if args.scope in {None, "mix"} and query:
        try:
            import runtime.explore as explore_mod

            extra = explore_mod.retrieve_overlay(args.project or Path("."), query)
            hits = extra.get("hits") or []
            if hits:
                receipt = dict(receipt)
                receipt["overlayHits"] = hits
        except (OSError, RuntimeError, ValueError, TypeError, ImportError):
            pass
    print(json.dumps(receipt, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


def _token_budget() -> tuple[int, int]:
    raw = os.environ.get("CHAOS_ENGINE_TOKEN_BUDGET", "balanced").strip().casefold().replace("_", "-")
    raw = {"lean": "ultra-lean", "ultra": "ultra-lean", "default": "balanced"}.get(raw, raw)
    return {"ultra-lean": (800, 4), "balanced": (1500, 8), "deep": (2500, 12)}.get(raw, (1500, 8))


def _retrieve_env(project: Path) -> dict[str, str]:
    """Config dir follows the git common dir. Reading `.git` text never spawns git."""
    env = {
        **os.environ,
        "PYTHONDONTWRITEBYTECODE": "1",
        "CHAOS_ENGINE_RETRIEVE": "1",
        "GRAPHIFY_QUERY_LOG_DISABLE": "1",
        "CHAOS_ENGINE_PROJECT_DIR": str(project.resolve()),
    }
    common = _git_common_without_process(project)
    config = (common / "chaos-engine" / "mempalace-config") if common else (project / "chaos-engine" / "mempalace-config")
    env["MEMPALACE_CONFIG_DIR"] = str(config)
    return env


def _repository_source(source: str, anchor: Path) -> str | None:
    """Repo-relative path. A store-snapshot or other checkout maps back; a stranger path does not."""
    raw = str(source or "").replace("\\", "/").strip()
    marker = "/store-snapshot/"
    if marker in raw:
        raw = raw.split(marker, 1)[1]
    if not raw or any(part == ".." for part in Path(raw).parts):
        return None
    while raw.startswith("./"):
        raw = raw[2:]
    path = Path(raw)
    if not path.is_absolute():
        return raw or None
    try:
        return path.resolve().relative_to(anchor.resolve()).as_posix()
    except (ValueError, OSError):
        stores = _load_stores()
        if stores is None:
            return None
        try:
            relative = stores.repository_relative(str(path), stores.registered_roots(anchor))
        except (OSError, RuntimeError, ValueError, TypeError):
            return None
        if not isinstance(relative, str) or not relative or relative.startswith(".git/"):
            return None
        if "/store-snapshot/" in relative.replace("\\", "/"):
            return None
        return relative


def fts_source_hits(database: Path, query: str, root: Path) -> list[str]:
    """Repo-relative source paths from the palace FTS index. Missing index is a miss."""
    uri = f"{Path(database).resolve().as_uri()}?mode=ro"
    import contextlib
    with contextlib.closing(sqlite3.connect(uri, uri=True)) as connection:
        try:
            rows = connection.execute(
                """
                SELECT json_extract(d.metadata_json, '$.source_file')
                FROM documents AS d
                JOIN docs_fts ON docs_fts.doc_id = d.id
                WHERE docs_fts MATCH ?
                ORDER BY d.id
                """,
                (query,),
            ).fetchall()
        except sqlite3.OperationalError:
            return []
        found: list[str] = []
        anchor = root.resolve()
        for (source,) in rows:
            relative = _repository_source(str(source or ""), anchor)
            if relative and relative not in found:
                found.append(relative)
        return found


def _has_overlay(candidate: Path) -> bool:
    return (candidate / ".chaos-engine" / "install.py").is_file() or (
        candidate / "chaos-engine" / "install.py"
    ).is_file()


def _git_main_root(start: Path) -> Path | None:
    """Main worktree root from `.git` text, including a commondir worktree (#258)."""
    here = start.resolve()
    for candidate in (here, *here.parents):
        if (candidate / ".git").is_file() or (candidate / ".git").is_dir():
            common = _git_common_without_process(candidate)
            return common.parent.resolve() if common is not None else None
    return None


def _tool_py_in_root(root: Path | None) -> Path | None:
    if root is None:
        return None
    for relative in (".chaos-engine/tool.py", "chaos-engine/tool.py", "harness/tool.py", "tool.py"):
        path = root / relative
        if path.is_file():
            return path
    return None


_SECTION_BYTES = 512


def _source_sections(body: str) -> dict[str, str]:
    """Bounded MemPalace snippet under each ``Source:`` line (#257)."""
    sections: dict[str, str] = {}
    name: str | None = None
    lines: list[str] = []

    def keep() -> None:
        if name is None:
            return
        text = _bounded_excerpt("\n".join(lines).strip(), _SECTION_BYTES)
        if text and (name not in sections or len(text) > len(sections[name])):
            sections[name] = text

    for line in body.splitlines():
        match = _SOURCE_LINE.match(line)
        if match:
            keep()
            name = match.group("name")
            lines = []
        elif name is not None:
            lines.append(line)
    keep()
    return sections


def _source_hit(path: str, section: str) -> dict[str, object]:
    return {"path": path, "section": section} if section else {"path": path}


def _normalize_graphify_paths(
    project: Path, hits: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    """Rewrite `source/` shadows without hiding distinct labels in one file (#257, #7179)."""
    shadow = "source/"
    bare = {
        (str(hit.get("path") or ""), hit.get("label")): hit
        for hit in hits
        if not str(hit.get("path") or "").startswith(shadow)
    }
    seen: set[tuple[str, Any]] = set()
    kept: list[dict[str, Any]] = []
    for hit in hits:
        path = str(hit.get("path") or "")
        label = hit.get("label")
        stripped = path[len(shadow) :] if path.startswith(shadow) else path
        if not stripped:
            continue
        item = dict(hit)
        if (
            stripped != path
            and not (project / path).is_file()
            and ((project / stripped).is_file() or (stripped, label) in bare)
        ):
            bare_hit = bare.get((stripped, label))
            if bare_hit is not None:
                item = dict(bare_hit)
            else:
                item["path"] = stripped
        key = (str(item["path"]), label)
        if key in seen:
            continue
        seen.add(key)
        kept.append(item)
    return kept
