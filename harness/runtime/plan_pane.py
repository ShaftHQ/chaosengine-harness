"""Cross-OS plan watch pane. One pane per terminal window. Stdlib only."""

from __future__ import annotations

import hashlib
import json
import os
import shlex
import shutil
import subprocess
import sys
import time
from collections.abc import Mapping
from pathlib import Path, PosixPath, WindowsPath

# Path() follows live os.name and cannot construct WindowsPath on POSIX.
_Path = WindowsPath if os.name == "nt" else PosixPath
_DIR = str(Path(__file__).resolve().parent)
_ROOT = str(Path(_DIR).parent)
for _entry in (_DIR, _ROOT):
    if _entry not in sys.path:
        sys.path.insert(0, _entry)

PANE_MODES = ("auto", "split-only", "window", "off")
LOCK_SECONDS = 10.0
IDE_TERM_PROGRAMS = frozenset({"vscode", "cursor", "antigravity", "jetbrains-jediterm"})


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


def _resolved(project: _Path, env: Mapping[str, str]) -> dict:
    try:
        import install_config

        resolved = install_config.resolve_config(_Path(project), environ=dict(env))
        values = getattr(resolved, "values", None)
        return dict(values) if isinstance(values, Mapping) else {}
    except Exception:
        return {}


def _flags(project: _Path, env: Mapping[str, str]) -> tuple[bool, bool]:
    sticky = _env_bool(env, "CHAOS_ENGINE_STICKY_CHECKLIST", True)
    pane = _env_bool(env, "CHAOS_ENGINE_PLAN_AUTO_PANE", True)
    values = _resolved(project, env)
    if "plan.sticky_checklist" in values:
        sticky = bool(values["plan.sticky_checklist"])
    if "plan.auto_pane" in values:
        pane = bool(values["plan.auto_pane"])
    return sticky, pane


def _pane_mode(project: _Path, env: Mapping[str, str]) -> str:
    raw = env.get("CHAOS_ENGINE_PLAN_PANE_MODE")
    if raw is not None and str(raw).strip():
        token = str(raw).strip().casefold()
        return token if token in PANE_MODES else "auto"
    values = _resolved(project, env)
    token = str(values.get("plan.pane_mode") or "").strip().casefold()
    return token if token in PANE_MODES else "auto"


def _disabled(project: _Path, env: Mapping[str, str]) -> bool:
    if str(env.get("CI") or "").strip():
        return True
    if str(env.get("CHAOS_ENGINE_TEST_REPO_GUARD") or "").strip():
        return True
    if env.get("TERM") == "dumb":
        return True
    if _pane_mode(project, env) == "off":
        return True
    sticky, pane = _flags(project, env)
    return not sticky or not pane


def _windows() -> bool:
    return os.name == "nt"


def _desktop_surface(env: Mapping[str, str]) -> str:
    if env.get("DISPLAY"):
        return str(env.get("DISPLAY"))
    if env.get("WAYLAND_DISPLAY"):
        return str(env.get("WAYLAND_DISPLAY"))
    if sys.platform == "darwin":
        return "darwin"
    if _windows():
        return "win32"
    return ""


def _desktop_available(env: Mapping[str, str]) -> bool:
    return bool(_desktop_surface(env))


def _repo_token(project: _Path) -> str:
    try:
        base = str(Path(project).resolve())
    except OSError:
        base = str(project)
    return hashlib.sha1(base.encode("utf-8")).hexdigest()[:12]


def _window_key(env: Mapping[str, str], project: _Path | None = None) -> str:
    if env.get("TMUX"):
        return "tmux:" + str(env.get("TMUX_PANE") or env.get("TMUX"))
    if env.get("ZELLIJ"):
        return "zellij:" + str(env.get("ZELLIJ_SESSION_NAME") or env.get("ZELLIJ"))
    if env.get("KITTY_WINDOW_ID"):
        return "kitty:" + str(env.get("KITTY_WINDOW_ID"))
    if env.get("WEZTERM_PANE"):
        return "wezterm:" + str(env.get("WEZTERM_PANE"))
    if env.get("WT_SESSION"):
        return "wt:" + str(env.get("WT_SESSION"))
    surface = _desktop_surface(env)
    if surface:
        return f"desktop:{surface}:{_repo_token(project or Path.cwd())}"
    return ""


def _is_ide(env: Mapping[str, str]) -> bool:
    program = str(env.get("TERM_PROGRAM") or "").strip().casefold()
    if program in IDE_TERM_PROGRAMS:
        return True
    if program.startswith(("vscode", "cursor", "antigravity")):
        return True
    return bool(env.get("VSCODE_PID") or env.get("CURSOR_TRACE_ID") or env.get("ANTIGRAVITY"))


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


def sentinel_path(project: _Path) -> _Path:
    return _Path(project) / ".chaos-engine-state" / "plan-pane.json"


def _read(path: _Path) -> dict:
    if not path.is_file():
        return {}
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    return payload if isinstance(payload, dict) else {}


def read_sentinel(project: _Path) -> dict:
    return _read(sentinel_path(project))


def _atomic(path: _Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    body = json.dumps(payload, sort_keys=True) + "\n"
    temporary = path.with_suffix(".json.tmp")
    temporary.write_text(body, encoding="utf-8", newline="\n")
    temporary.replace(path)


def _already(path: _Path, key: str, *, now: float | None = None) -> bool:
    if not key:
        return False
    payload = _read(path)
    if payload.get("key") != key:
        return False
    if _pid_alive(payload.get("pid")):
        return True
    launching = payload.get("launching_at")
    if launching is None:
        return False
    try:
        return (time.time() if now is None else now) - float(launching) < LOCK_SECONDS
    except (TypeError, ValueError):
        return False


def _write_sentinel(path: _Path, key: str, *, project: _Path | None = None) -> None:
    payload = {
        "key": key,
        "pid": os.getpid(),
        "started_at": time.time(),
        "project": str(project or path.parent.parent),
    }
    _atomic(path, payload)


def _write_lock(path: _Path, key: str) -> None:
    _atomic(path, {"key": key, "launching_at": time.time(), "launcher_pid": os.getpid()})


def _clear_lock(path: _Path, key: str) -> None:
    payload = _read(path)
    if payload.get("key") != key or "pid" in payload:
        return
    if payload.get("launcher_pid") != os.getpid():
        return
    try:
        path.unlink()
    except OSError:
        return


def write_watch_sentinel(project: _Path, key: str) -> None:
    _write_sentinel(sentinel_path(project), key, project=_Path(project))


def clear_watch_sentinel(project: _Path) -> bool:
    path = sentinel_path(project)
    payload = _read(path)
    if payload.get("pid") != os.getpid():
        return False
    try:
        path.unlink()
    except OSError:
        return False
    return True


def close_watch(project: _Path) -> str:
    path = sentinel_path(project)
    payload = _read(path)
    if not payload:
        return "idle"
    pid = payload.get("pid")
    if _pid_alive(pid) and int(pid) != os.getpid():
        try:
            os.kill(int(pid), 15)
        except OSError:
            pass
    try:
        path.unlink()
    except OSError:
        return "stale"
    return "closed"


def _quoted(cmd: list[str]) -> str:
    return " ".join(shlex.quote(part) for part in cmd)


def _run(argv: list[str]) -> str:
    subprocess.run(argv, timeout=2, check=False)
    return "launched"


def _popen(argv: list[str], **kwargs: object) -> str:
    subprocess.Popen(
        argv,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=True,
        **kwargs,
    )
    return "launched"


def _spawn_native(cmd: list[str], env: Mapping[str, str]) -> str:
    quoted = _quoted(cmd)
    if env.get("TMUX") and shutil.which("tmux"):
        return _run(["tmux", "split-window", "-h", "-l", "36", "-d", quoted])
    if env.get("ZELLIJ") and shutil.which("zellij"):
        return _run(["zellij", "action", "new-pane", "--direction", "right", "--", *cmd])
    if env.get("KITTY_WINDOW_ID") and shutil.which("kitty"):
        return _run(["kitty", "@", "launch", "--type=window", "--location=vsplit", "--keep-focus", *cmd])
    if env.get("WEZTERM_PANE") and shutil.which("wezterm"):
        return _run(["wezterm", "cli", "split-pane", "--right", "--percent", "30", "--", *cmd])
    if _windows() and env.get("WT_SESSION") and shutil.which("wt"):
        flags = 0x00000008 | 0x08000000  # DETACHED_PROCESS | CREATE_NO_WINDOW
        return _popen(
            ["wt", "-w", "0", "sp", "-V", "-s", "0.25", "--title", "ChaosEngine Plan", *cmd],
            creationflags=flags,
        )
    return ""


def _spawn_desktop(cmd: list[str], env: Mapping[str, str]) -> str:
    if _is_ide(env):
        return ""
    quoted = _quoted(cmd)
    if _windows():
        return _popen(
            ["cmd", "/c", "start", "ChaosEngine Plan", *cmd],
            creationflags=0x00000010,  # CREATE_NEW_CONSOLE
        )
    if sys.platform == "darwin":
        if not shutil.which("osascript"):
            return ""
        escaped = quoted.replace("\\", "\\\\").replace('"', '\\"')
        if str(env.get("TERM_PROGRAM") or "") == "iTerm.app":
            script = f'tell application "iTerm2" to create window with default profile command "{escaped}"'
        else:
            script = f'tell application "Terminal" to do script "{escaped}"'
        return _popen(["osascript", "-e", script])
    if not _desktop_surface(env):
        return ""
    candidates = (
        ("gnome-terminal", ["gnome-terminal", "--title=ChaosEngine Plan", "--geometry=50x28", "--", *cmd]),
        ("xfce4-terminal", ["xfce4-terminal", "--title=ChaosEngine Plan", "--geometry=50x28", "-e", quoted]),
        ("konsole", ["konsole", "--new-tab", "-p", "tabtitle=ChaosEngine Plan", "-e", *cmd]),
        ("mate-terminal", ["mate-terminal", "--title=ChaosEngine Plan", "--geometry=50x28", "-e", quoted]),
        ("tilix", ["tilix", "-t", "ChaosEngine Plan", "-e", quoted]),
        ("alacritty", ["alacritty", "--title", "ChaosEngine Plan", "-e", *cmd]),
        ("x-terminal-emulator", ["x-terminal-emulator", "-e", quoted]),
    )
    for name, argv in candidates:
        if shutil.which(name):
            return _popen(argv)
    return ""


def _spawn(cmd: list[str], env: Mapping[str, str], *, key: str = "", mode: str = "auto") -> str:
    try:
        if mode != "window":
            result = _spawn_native(cmd, env)
            if result:
                return result
        if mode in {"auto", "window"}:
            result = _spawn_desktop(cmd, env)
            if result:
                return result
    except Exception:
        return "skipped"
    return "no-multiplexer"


def maybe_launch_watch_pane(
    project: _Path,
    *,
    env: Mapping[str, str] | None = None,
    force: bool = False,
) -> str:
    """Spawn at most one ``plan watch --latest`` pane. Never raises."""
    try:
        root = _Path(project)
        current = os.environ if env is None else env
        if _disabled(root, current):
            return "disabled"
        mode = _pane_mode(root, current)
        key = _window_key(current, root)
        sentinel = sentinel_path(root)
        if not force and _already(sentinel, key):
            return "already-running"
        _write_lock(sentinel, key)
        cmd = [
            sys.executable,
            str(root / ".chaos-engine" / "tool.py"),
            "plan",
            "watch",
            "--latest",
            "--sentinel-key",
            key or "local",
        ]
        result = _spawn(cmd, current, key=key, mode=mode)
        if result != "launched":
            _clear_lock(sentinel, key)
        return result
    except Exception:
        return "skipped"
