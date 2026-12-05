"""Cross-OS plan watch pane. One pane per terminal window. Stdlib only."""

from __future__ import annotations

import json
import os
import shlex
import shutil
import subprocess
import sys
from collections.abc import Mapping
from pathlib import Path

_Path = type(Path())


def _env_bool(env: Mapping[str, str], name: str, default: bool) -> bool:
    raw = env.get(name)
    if raw is None or str(raw).strip() == "":
        return default
    token = str(raw).strip().casefold()
    if token in {"1", "true", "yes", "on"}:
        return True
    if token in {"0", "false", "no", "off"}:
        return False
    return default


def _flags(project: _Path, env: Mapping[str, str]) -> tuple[bool, bool]:
    sticky = _env_bool(env, "CHAOS_ENGINE_STICKY_CHECKLIST", True)
    pane = _env_bool(env, "CHAOS_ENGINE_PLAN_AUTO_PANE", True)
    try:
        import install_config

        resolved = install_config.resolve_config(_Path(project), environ=dict(env))
        sticky = bool(resolved.values.get("plan.sticky_checklist"))
        pane = bool(resolved.values.get("plan.auto_pane"))
    except Exception:
        return sticky, pane
    return sticky, pane


def _disabled(project: _Path, env: Mapping[str, str]) -> bool:
    if str(env.get("CI") or "").strip():
        return True
    if str(env.get("CHAOS_ENGINE_TEST_REPO_GUARD") or "").strip():
        return True
    if env.get("TERM") == "dumb":
        return True
    sticky, pane = _flags(project, env)
    return not sticky or not pane


def _window_key(env: Mapping[str, str]) -> str:
    if env.get("TMUX"):
        return "tmux:" + str(env.get("TMUX_PANE") or env.get("TMUX"))
    if env.get("ZELLIJ"):
        return "zellij:" + str(env.get("ZELLIJ_SESSION_NAME") or env.get("ZELLIJ"))
    if env.get("WT_SESSION"):
        return "wt:" + str(env.get("WT_SESSION"))
    return ""


def _pid_alive(pid: object) -> bool:
    try:
        number = int(pid)
    except (TypeError, ValueError):
        return False
    if number <= 0:
        return False
    try:
        os.kill(number, 0)
    except OSError:
        return False
    return True


def _already(path: _Path, key: str) -> bool:
    if not key or not path.is_file():
        return False
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return False
    if not isinstance(payload, dict) or payload.get("key") != key:
        return False
    return _pid_alive(payload.get("pid"))


def _write_sentinel(path: _Path, key: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    body = json.dumps({"key": key, "pid": os.getpid()}, sort_keys=True) + "\n"
    temporary = path.with_suffix(".json.tmp")
    temporary.write_text(body, encoding="utf-8", newline="\n")
    temporary.replace(path)


def _spawn(cmd: list[str], env: Mapping[str, str]) -> str:
    quoted = " ".join(shlex.quote(part) for part in cmd)
    try:
        if env.get("TMUX") and shutil.which("tmux"):
            subprocess.run(
                ["tmux", "split-window", "-h", "-l", "36", "-d", quoted],
                timeout=2,
                check=False,
            )
            return "launched"
        if env.get("ZELLIJ") and shutil.which("zellij"):
            subprocess.run(
                ["zellij", "action", "new-pane", "--direction", "right", "--", *cmd],
                timeout=2,
                check=False,
            )
            return "launched"
        if os.name == "nt" and env.get("WT_SESSION") and shutil.which("wt"):
            flags = 0x00000008 | 0x08000000  # DETACHED_PROCESS | CREATE_NO_WINDOW
            subprocess.Popen(
                ["wt", "-w", "0", "sp", "-V", "-s", "0.25", "--title", "ChaosEngine Plan", *cmd],
                creationflags=flags,
            )
            return "launched"
    except Exception:
        return "skipped"
    return "no-multiplexer"


def maybe_launch_watch_pane(project: _Path, *, env: Mapping[str, str] | None = None) -> str:
    """Spawn at most one ``plan watch --latest`` pane. Never raises."""
    try:
        root = _Path(project)
        current = os.environ if env is None else env
        if _disabled(root, current):
            return "disabled"
        key = _window_key(current)
        sentinel = root / ".chaos-engine-state" / "plan-pane.json"
        if _already(sentinel, key):
            return "already-running"
        cmd = [sys.executable, str(root / ".chaos-engine" / "tool.py"), "plan", "watch", "--latest"]
        result = _spawn(cmd, current)
        if result == "launched":
            _write_sentinel(sentinel, key or "local")
        return result
    except Exception:
        return "skipped"
