#!/usr/bin/env python3
"""Hookless outer continuation runner (#495 REQ-5 Adapter 3).

Drives any headless CLI worker in a bounded loop governed by
``hooks/continuation_gate.py:evaluate_continuation`` and enforces
``rules/operation_boundary.py`` on every iteration and child git call (#493).
"""

from __future__ import annotations

import argparse
import importlib.util
import os
import shlex
import shutil
import stat
import subprocess  # nosec B404 - executes explicit owner-configured worker command
import sys
import tempfile
from pathlib import Path
from typing import Any

_ROOT = Path(__file__).resolve().parents[1]


def _ce_load_module(module_name: str, path, *, cache: bool = False, check_mtime: bool = False):
    try:
        from hooks import _part_loader
    except ImportError:
        _r = str(Path(__file__).resolve().parents[1])
        if _r not in sys.path:
            sys.path.insert(0, _r)
        from hooks import _part_loader
    return _part_loader.load_module(module_name, path, cache=cache, check_mtime=check_mtime)


def _load_module(name: str, path: Path) -> Any:
    mod = _ce_load_module(name, path)
    return mod


def _check_command_boundary(command_text: str, workdir: Path, boundary_mod: Any) -> str:
    blocks = boundary_mod.command_blocks(workdir, command_text)
    if blocks:
        return "\n".join(str(b) for b in blocks)
    return ""


def _install_git_boundary_shim(bin_dir: Path, real_git: str) -> None:
    shim = bin_dir / "git"
    boundary_path = _ROOT / "rules" / "operation_boundary.py"
    code = f"""#!{sys.executable}
import importlib.util
import os
import shlex
import sys
from pathlib import Path

def _ce_load_module(module_name: str, path, *, cache: bool = False, check_mtime: bool = False):
    try:
        from hooks import _part_loader
    except ImportError:
        _r = {str(_ROOT)!r}
        if _r not in sys.path:
            sys.path.insert(0, _r)
        from hooks import _part_loader
    return _part_loader.load_module(module_name, path, cache=cache, check_mtime=check_mtime)


_REAL_GIT = {real_git!r}
_BOUNDARY = Path({str(boundary_path)!r})

def _blocked(args: list[str]) -> str:
    if not _BOUNDARY.is_file():
        return ""
    mod = _ce_load_module("_ce_git_shim_ob", _BOUNDARY)
    cmd_str = "git " + shlex.join(args)
    blocks = mod.command_blocks(Path.cwd(), cmd_str)
    if blocks:
        return "\\n".join(str(b) for b in blocks)
    return ""

def main() -> int:
    msg = _blocked(sys.argv[1:])
    if msg:
        sys.stderr.write("blocked: operation_boundary\\n" + msg + "\\n")
        return 126
    os.execv(_REAL_GIT, [_REAL_GIT, *sys.argv[1:]])
    return 126

if __name__ == "__main__":
    raise SystemExit(main())
"""
    shim.write_text(code, encoding="utf-8")
    shim.chmod(shim.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


def _substitute_prompt(cmd: list[str], prompt: str) -> list[str]:
    return [prompt if tok == "{prompt}" else tok.replace("{prompt}", prompt) for tok in cmd]


def run_loop(
    task_name: str,
    cmd: list[str],
    *,
    max_iterations: int = 25,
    idle_timeout: float = 300.0,
    session_id: str = "",
    workdir: str = "",
    check_cmd: str = "",
) -> int:
    """Execute *cmd* repeatedly until *task_name* closes or continuation halts."""
    if not cmd:
        print("tool.py loop: headless command after `--` is required", file=sys.stderr)
        return 2

    cg = _load_module("_ce_loop_cg", _ROOT / "hooks" / "continuation_gate.py")
    ledger_mod = _load_module("_ce_loop_ledger", _ROOT / "runtime" / "task_ledger.py")
    boundary_mod = _load_module("_ce_loop_ob", _ROOT / "rules" / "operation_boundary.py")

    if workdir:
        wd = Path(workdir).resolve()
    else:
        rows = ledger_mod.entries(task_name) if ledger_mod.ledger(task_name).is_file() else []
        recorded_wd = ledger_mod.last_field(rows, "workdir") if rows else ""
        wd = Path(str(recorded_wd)).resolve() if recorded_wd else Path.cwd()

    real_git = shutil.which("git") or "git"

    with tempfile.TemporaryDirectory(prefix="ce-loop-bin-") as tmp_bin:
        bin_dir = Path(tmp_bin)
        if os.path.isabs(real_git) and os.path.exists(real_git):
            _install_git_boundary_shim(bin_dir, real_git)

        while True:
            decision = cg.evaluate_task_stop(
                ledger_mod,
                wd,
                session_id=session_id,
                task_name=task_name,
                max_iterations=max_iterations,
                record_progress=True,
            )
            reason = str(decision.get("reason") or "")
            if not decision.get("continue_loop"):
                if reason == "all_items_closed":
                    if check_cmd:
                        all_files = ledger_mod._all_item_files(task_name)
                        chk = cg.run_check_command(wd, check_cmd, all_files)
                        if int(chk.get("returncode", 1)) != 0:
                            print("blocked: harness check failed", file=sys.stderr)
                            return 2
                    print(f"{task_name}: all_items_closed")
                    return 0
                print(reason, file=sys.stderr)
                return 2

            cmd_text = shlex.join(cmd)
            blocked = _check_command_boundary(cmd_text, wd, boundary_mod)
            if blocked:
                print(f"blocked: operation_boundary\n{blocked}", file=sys.stderr)
                return 2

            prompt = str(decision.get("prompt") or "")
            argv = _substitute_prompt(cmd, prompt)
            child_env = os.environ.copy()
            child_env["CHAOS_ENGINE_LOOP_PROMPT"] = prompt
            child_env["CHAOS_ENGINE_LOOP_TASK"] = task_name
            child_env["CHAOS_ENGINE_LOOP_ITERATION"] = str(decision.get("iterations_used", 0))
            if session_id:
                child_env["CHAOS_ENGINE_SESSION_ID"] = session_id
            child_env["PATH"] = f"{bin_dir}{os.pathsep}{child_env.get('PATH', '')}"

            try:
                completed = subprocess.run(
                    argv,
                    cwd=str(wd),
                    env=child_env,
                    input=prompt,
                    capture_output=True,
                    text=True,
                    timeout=idle_timeout if idle_timeout > 0 else None,
                    check=False,
                )
            except subprocess.TimeoutExpired:
                print("blocked: idle_timeout", file=sys.stderr)
                return 124
            except KeyboardInterrupt:
                cg.set_cont_flags(ledger_mod.tasks_root(), task_name, user_aborted=True)
                print("user_aborted", file=sys.stderr)
                return 130

            if completed.stdout:
                print(completed.stdout, end="")
            if completed.stderr:
                print(completed.stderr, end="", file=sys.stderr)

            if completed.returncode == 130:
                cg.set_cont_flags(ledger_mod.tasks_root(), task_name, user_aborted=True)
                print("user_aborted", file=sys.stderr)
                return 130

            combined_err = (completed.stderr or "") + "\n" + (completed.stdout or "")
            if (
                completed.returncode == 126
                or "blocked: operation_boundary" in combined_err
                or "ChaosEngine rejected" in combined_err
            ):
                return 2

            if check_cmd:
                all_files = ledger_mod._all_item_files(task_name)
                chk = cg.run_check_command(wd, check_cmd, all_files)
                tasks_dir = ledger_mod.tasks_root()
                state = cg.load_cont_state(tasks_dir, task_name)
                if int(chk.get("returncode", 1)) == 0:
                    state["same_fail_hash_count"] = 0
                    state["last_fail_hash"] = ""
                else:
                    fhash = str(chk.get("fail_hash") or "check-fail")
                    if fhash == state.get("last_fail_hash"):
                        state["same_fail_hash_count"] = int(state.get("same_fail_hash_count", 0)) + 1
                    else:
                        state["same_fail_hash_count"] = 1
                        state["last_fail_hash"] = fhash
                cg.save_cont_state(tasks_dir, task_name, state)


def parse_args(argv: list[str] | None = None) -> tuple[argparse.Namespace, list[str]]:
    raw = list(sys.argv[1:] if argv is None else argv)
    if "--" in raw:
        sep = raw.index("--")
        head, tail = raw[:sep], raw[sep + 1 :]
    else:
        head, tail = raw, []

    parser = argparse.ArgumentParser(
        prog="tool.py loop",
        description=__doc__,
        allow_abbrev=False,
    )
    parser.add_argument("task", help="Task ledger name")
    parser.add_argument(
        "--max-iterations",
        type=int,
        default=25,
        help="Maximum continuation iterations (default: 25)",
    )
    parser.add_argument(
        "--idle-timeout",
        type=float,
        default=300.0,
        help="Per-iteration idle/subprocess timeout in seconds (default: 300)",
    )
    parser.add_argument("--session-id", default="", help="Session ID scope for ledger matching")
    parser.add_argument("--workdir", default="", help="Work root override")
    parser.add_argument("--check", dest="check_cmd", default="", help="Harness-run Check command")
    parser.add_argument("extra", nargs=argparse.REMAINDER, help=argparse.SUPPRESS)
    ns = parser.parse_args(head)
    cmd = tail if tail else list(ns.extra)
    if cmd and cmd[0] == "--":
        cmd = cmd[1:]
    return ns, cmd


def main(argv: list[str] | None = None) -> int:
    ns, cmd = parse_args(argv)
    return run_loop(
        ns.task,
        cmd,
        max_iterations=ns.max_iterations,
        idle_timeout=ns.idle_timeout,
        session_id=ns.session_id,
        workdir=ns.workdir,
        check_cmd=ns.check_cmd,
    )


if __name__ == "__main__":
    raise SystemExit(main())
