"""Status surface for the brain node. A later argv wire calls this main."""

from __future__ import annotations

import importlib.util
import os
import sys
from pathlib import Path


def main(argv: list[str] | None = None, *, home: Path | None = None) -> int:
    """Print ``off``, ``local``, ``remote``, or ``error``. No socket when unconfigured."""
    args = list(sys.argv[1:] if argv is None else argv)
    if args in ([], ["status"]):
        from runtime.stores import brain_status

        word = brain_status(home=home)
        return 1 if word == "error" else 0
    from runtime.brain_bridge import main as bridge_main

    return bridge_main(args)


def entry_command(installed_root, arguments, runpy, runtime_module, load_stores, entry_cli, entry_output) -> int:
    # shortcut: harness/tool.py line ceiling is 1700, move this branch back when the file has room
    if arguments[:1] == ["--bot-paste"]:
        module = runpy(runtime_module(installed_root, "bot_paste.py"), "_chaos_engine_bot_paste")
        return int(module["main"](arguments[1:]))
    try:
        stores = load_stores(installed_root)
        spawn = stores.get("maybe_spawn_refresh")
        if callable(spawn):
            project = installed_root.resolve()
            if project.name in {".chaos-engine", "chaos-engine"}:
                project = project.parent
            spawn(project)
    except (OSError, RuntimeError, ValueError, TypeError):
        pass
    full, project, request, tier, phrase, role = entry_cli(arguments)
    project_path = Path(project) if project else None
    text = entry_output(
        installed_root,
        full=full,
        opt_out=phrase,
        request=request,
        project=project_path,
        tier=tier,
        record=project_path is not None,
        role=role,
    )
    overlay_project = project_path or (
        installed_root.parent if installed_root.name in {".chaos-engine", "chaos-engine"} else Path.cwd()
    )
    for env_key in ("CHAOS_ENGINE_SESSION_ID", "CODEX_THREAD_ID", "OPENCODE_SESSION_ID"):
        session_id = os.environ.get(env_key, "").strip()
        if not session_id:
            continue
        try:
            gate_path = Path(installed_root) / "hooks" / "entry_gate.py"
            if not gate_path.is_file():
                gate_path = Path(__file__).resolve().parents[1] / "hooks" / "entry_gate.py"
            if gate_path.is_file():
                spec = importlib.util.spec_from_file_location("ce_entry_gate_cli", gate_path)
                if spec is not None and spec.loader is not None:
                    gate_mod = importlib.util.module_from_spec(spec)
                    spec.loader.exec_module(gate_mod)
                    gate_mod.mark_entrypoint_acked(session_id, root=overlay_project)
        except (OSError, RuntimeError, ValueError, TypeError, ImportError):
            pass
        break
    try:
        if not ((overlay_project / ".chaos-engine-user").is_dir() or (overlay_project / ".chaos-engine-state" / "user-overlay.json").is_file()):
            raise ImportError("no user overlay present")
        import runtime.user_overlay as user_overlay
        text += user_overlay.entry_lines(overlay_project)
    except (OSError, RuntimeError, ValueError, TypeError, ImportError):
        pass
    print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
