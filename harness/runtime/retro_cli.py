#!/usr/bin/env python3
"""CLI entrypoint for `tool.py retro {record,show,memories,pending,approve,reject,defer,promote,feedback,meta}` (#787)."""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Any


def _ce_load_module(module_name: str, path, *, cache: bool = True, check_mtime: bool = True):
    try:
        from hooks import _part_loader
    except ImportError:
        _r = str(Path(__file__).resolve().parents[1])
        if _r not in sys.path:
            sys.path.insert(0, _r)
        from hooks import _part_loader
    return _part_loader.load_module(module_name, path, cache=cache, check_mtime=check_mtime)


def _sibling(name: str):
    path = Path(__file__).resolve().with_name(name)
    mod = _ce_load_module(f"ce_retro_cli_{name[:-3]}", path)
    return mod


def _project_root() -> Path:
    try:
        up = _sibling("user_paths.py")
        return up.invocation_project_root(Path(__file__).resolve().parents[1])
    except Exception:
        return Path.cwd()


def _resolve_ui_mode() -> str:
    env_mode = os.environ.get("CHAOSENGINE_UI_MODE", "").strip().casefold()
    if env_mode in {"tty", "log", "json", "quiet"}:
        return env_mode
    if os.environ.get("CHAOS_ENGINE_QUIET", "").strip() == "1":
        return "quiet"
    if os.environ.get("CHAOS_ENGINE_JSON", "").strip() == "1":
        return "json"
    return "log" if not sys.stdout.isatty() else "tty"


def _emit(payload: dict[str, Any], *, as_json: bool = False, render_state: str = "default") -> None:
    if as_json:
        print(json.dumps(payload, indent=2, sort_keys=True))
        return
    ui_mode = _resolve_ui_mode()
    if "episode" in payload or "memories" in payload or "pending" in payload:
        renderer = _sibling("retro_render.py")
        rendered = renderer.render_retro_card(payload, state=render_state, mode=ui_mode)
        if rendered:
            print(rendered, end="")
        return
    if ui_mode == "quiet":
        if render_state in {"error", "permission-denied"} or payload.get("status") == "quarantined":
            msg = payload.get("error") or f"memory {payload.get('id')} auto-quarantined"
            print(f"[retro:{render_state}] {msg}")
        return
    print(json.dumps(payload, indent=2, sort_keys=True))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="tool.py retro", description="Cross-session retrospective memory & approval ledger")
    sub = parser.add_subparsers(dest="cmd")

    p_rec = sub.add_parser("record")
    p_rec.add_argument("--file")
    p_rec.add_argument("--stdin", action="store_true")
    p_rec.add_argument("--session-id", default="")
    p_rec.add_argument("--json", action="store_true")

    p_show = sub.add_parser("show")
    p_show.add_argument("--episode")
    p_show.add_argument("--descend")
    p_show.add_argument("--json", action="store_true")

    p_mem = sub.add_parser("memories")
    p_mem.add_argument("--polarity", choices=("keep", "stop", "start"))
    p_mem.add_argument("--status")
    p_mem.add_argument("--scope", choices=("all", "workspace", "user"), default="all")
    p_mem.add_argument("--json", action="store_true")

    p_pend = sub.add_parser("pending")
    p_pend.add_argument("--kind")
    p_pend.add_argument("--scope", choices=("workspace", "user", "upstream"))
    p_pend.add_argument("--json", action="store_true")

    p_app = sub.add_parser("approve")
    p_app.add_argument("id")
    p_app.add_argument("--target", choices=("local", "user", "upstream"), default="local")
    p_app.add_argument("--track-url")
    p_app.add_argument("--json", action="store_true")

    p_rej = sub.add_parser("reject")
    p_rej.add_argument("id")
    p_rej.add_argument("--reason", default="")
    p_rej.add_argument("--json", action="store_true")

    p_def = sub.add_parser("defer")
    p_def.add_argument("id")
    p_def.add_argument("--sessions", type=int, default=3)
    p_def.add_argument("--json", action="store_true")

    p_pro = sub.add_parser("promote")
    p_pro.add_argument("id")
    p_pro.add_argument("--to", choices=("check", "skill", "upstream-draft"), default="check")
    p_pro.add_argument("--json", action="store_true")

    p_fb = sub.add_parser("feedback")
    p_fb.add_argument("id")
    g_fb = p_fb.add_mutually_exclusive_group(required=True)
    g_fb.add_argument("--helpful", action="store_true")
    g_fb.add_argument("--harmful", action="store_true")
    p_fb.add_argument("--note", default="")
    p_fb.add_argument("--json", action="store_true")

    p_meta = sub.add_parser("meta")
    p_meta.add_argument("--rollback")
    p_meta.add_argument("--json", action="store_true")

    args = parser.parse_args(argv)
    if not args.cmd:
        parser.print_help()
        return 2

    ledger = _sibling("retro_ledger.py")
    project = _project_root()

    if args.cmd == "record":
        if args.file:
            try:
                text = Path(args.file).read_text(encoding="utf-8")
            except OSError as exc:
                print(str(exc), file=sys.stderr)
                return 2
        elif args.stdin:
            text = sys.stdin.read()
        else:
            print("retro record requires --file or --stdin", file=sys.stderr)
            return 2
        res = ledger.ingest_retrospective(project, text, session_id=args.session_id)
        if res.get("state") in {"error", "permission-denied"}:
            _emit(res, as_json=args.json, render_state=str(res["state"]))
            return 2
        _emit(res, as_json=args.json, render_state=str(res.get("state") or "default"))
        return 0

    if args.cmd == "show":
        try:
            res = ledger.show_episode(project, episode_id=args.episode, descend_id=args.descend)
        except KeyError as exc:
            print(str(exc), file=sys.stderr)
            return 1
        _emit(res, as_json=args.json)
        return 0

    if args.cmd == "memories":
        items = ledger.list_memories(project, polarity=args.polarity, status=args.status, scope=args.scope)
        _emit({"memories": items}, as_json=args.json)
        return 0

    if args.cmd == "pending":
        items = ledger.list_pending(project, kind=args.kind, scope=args.scope)
        _emit({"pending": items}, as_json=args.json)
        return 0

    if args.cmd in {"approve", "reject", "defer"}:
        try:
            res = ledger.update_pending_status(
                project,
                args.id,
                args.cmd,
                target=getattr(args, "target", "local"),
                track_url=getattr(args, "track_url", None),
                reason=getattr(args, "reason", ""),
                sessions=getattr(args, "sessions", 3),
            )
        except KeyError as exc:
            print(str(exc), file=sys.stderr)
            return 1
        _emit(res, as_json=args.json)
        return 0

    if args.cmd == "promote":
        try:
            res = ledger.promote_rule(project, args.id, to=args.to)
        except KeyError as exc:
            print(str(exc), file=sys.stderr)
            return 1
        except ValueError as exc:
            print(str(exc), file=sys.stderr)
            return 2
        _emit(res, as_json=args.json)
        return 0

    if args.cmd == "feedback":
        try:
            res = ledger.record_memory_feedback(
                project,
                args.id,
                outcome="helpful" if args.helpful else "harmful",
                note=args.note,
            )
        except KeyError as exc:
            print(str(exc), file=sys.stderr)
            return 1
        _emit(res, as_json=args.json)
        return 0

    if args.cmd == "meta":
        if args.rollback:
            try:
                res = ledger.rollback_meta(project, args.rollback)
            except KeyError as exc:
                print(str(exc), file=sys.stderr)
                return 1
            _emit(res, as_json=args.json)
            return 0
        _emit(ledger.compute_meta_kpis(project), as_json=args.json)
        return 0

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
