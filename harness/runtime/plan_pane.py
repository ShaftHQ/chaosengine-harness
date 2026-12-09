"""Cross-OS plan watch pane. One pane per terminal window. Stdlib only."""

from __future__ import annotations

import hashlib
import json
import os
import shlex
import shutil
import subprocess
import sys
import threading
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

import proc_utils  # noqa: E402
import user_paths  # noqa: E402

PANE_MODES = ("auto", "split-only", "window", "off")
LOCK_SECONDS = 10.0
HEARTBEAT_STALE_SECONDS = 12.0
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
    return proc_utils.pid_alive(pid)


def sentinel_path(project: _Path) -> _Path:
    return user_paths.workspace_state_dir(_Path(project)) / "plan-pane.json"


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
    temporary = path.with_name(f"{path.name}.{os.getpid()}.{threading.get_ident()}.tmp")
    temporary.write_text(body, encoding="utf-8", newline="\n")
    for attempt in range(4):
        try:
            temporary.replace(path)
            return
        except PermissionError:
            if attempt >= 3:
                raise
            time.sleep(0.05 * (attempt + 1))


def _already(path: _Path, key: str, *, now: float | None = None) -> bool:
    if not key:
        return False
    payload = _read(path)
    if payload.get("key") != key:
        return False
    current_now = time.time() if now is None else now
    heartbeat = payload.get("heartbeatAt") if payload.get("heartbeatAt") is not None else payload.get("heartbeat_at")
    if _pid_alive(payload.get("pid")):
        if heartbeat is not None:
            try:
                if current_now - float(heartbeat) > HEARTBEAT_STALE_SECONDS * 3:
                    return False
            except (TypeError, ValueError):
                pass
        return True
    launching = payload.get("launching_at")
    if launching is None:
        return False
    try:
        return current_now - float(launching) < LOCK_SECONDS
    except (TypeError, ValueError):
        return False


def _write_sentinel(path: _Path, key: str, *, project: _Path | None = None) -> None:
    now = time.time()
    payload = {
        "key": key,
        "pid": os.getpid(),
        "started_at": now,
        "heartbeatAt": now,
        "project": str(project or path.parent.parent),
    }
    _atomic(path, payload)


def touch_watch_heartbeat(project: _Path) -> None:
    path = sentinel_path(project)
    payload = _read(path)
    if payload.get("pid") != os.getpid():
        return
    payload["heartbeatAt"] = time.time()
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
        proc_utils.terminate_process(int(pid), tree=True, timeout=0.5)
    try:
        path.unlink()
    except OSError:
        return "stale"
    return "closed"


def _quoted(cmd: list[str]) -> str:
    return " ".join(shlex.quote(part) for part in cmd)


def _run(argv: list[str], *, cwd: str | None = None) -> str:
    kwargs: dict[str, object] = {"timeout": 2, "check": False}
    if cwd is not None:
        kwargs["cwd"] = cwd
    subprocess.run(argv, **kwargs)
    return "launched"


def _popen(argv: list[str], *, cwd: str | None = None, **kwargs: object) -> str:
    if cwd is not None:
        kwargs["cwd"] = cwd
    subprocess.Popen(
        argv,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=True,
        **kwargs,
    )
    return "launched"


def _spawn_native(cmd: list[str], env: Mapping[str, str], *, cwd: str | None = None) -> str:
    quoted = _quoted(cmd)
    if env.get("TMUX") and shutil.which("tmux"):
        return _run(["tmux", "split-window", "-h", "-l", "36", "-d", quoted], cwd=cwd)
    if env.get("ZELLIJ") and shutil.which("zellij"):
        return _run(["zellij", "action", "new-pane", "--direction", "right", "--", *cmd], cwd=cwd)
    if env.get("KITTY_WINDOW_ID") and shutil.which("kitty"):
        return _run(["kitty", "@", "launch", "--type=window", "--location=vsplit", "--keep-focus", *cmd], cwd=cwd)
    if env.get("WEZTERM_PANE") and shutil.which("wezterm"):
        return _run(["wezterm", "cli", "split-pane", "--right", "--percent", "30", "--", *cmd], cwd=cwd)
    if _windows() and env.get("WT_SESSION") and shutil.which("wt"):
        flags = 0x00000008 | 0x08000000  # DETACHED_PROCESS | CREATE_NO_WINDOW
        return _popen(
            ["wt", "-w", "0", "sp", "-V", "-s", "0.32", "--title", "ChaosEngine Plan", *cmd],
            cwd=cwd,
            creationflags=flags,
        )
    return ""


def _estimate_geometry(project: _Path) -> tuple[int, int]:
    try:
        import plan_cli
        import plan_model
        import plan_render

        task = plan_cli.latest_active_task(root=Path(project))
        plan = plan_model.load(task) if task else None
        return plan_render.estimate_geometry(plan, default_cols=96)
    except Exception:
        return 96, 26


def _spawn_desktop(
    cmd: list[str],
    env: Mapping[str, str],
    *,
    explicit_user: bool = False,
    geometry: tuple[int, int] | None = None,
    cwd: str | None = None,
) -> str:
    if not explicit_user and _is_ide(env):
        return ""
    cols, rows = geometry or (96, 26)
    quoted = _quoted(cmd)
    if _windows():
        if shutil.which("wt"):
            return _popen(
                ["wt", "--size", f"{cols},{rows}", "--title", "ChaosEngine Plan", *cmd],
                cwd=cwd,
                creationflags=0x00000010,  # CREATE_NEW_CONSOLE
            )
        return _popen(
            ["cmd", "/c", "start", "ChaosEngine Plan", *cmd],
            cwd=cwd,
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
        return _popen(["osascript", "-e", script], cwd=cwd)
    if not _desktop_surface(env):
        return ""
    candidates = (
        ("gnome-terminal", ["gnome-terminal", "--hide-menubar", "--title=ChaosEngine Plan", f"--geometry={cols}x{rows}", "--", *cmd]),
        ("xfce4-terminal", ["xfce4-terminal", "--hide-scrollbar", "--hide-menubar", "--title=ChaosEngine Plan", f"--geometry={cols}x{rows}", "-e", quoted]),
        ("konsole", ["konsole", "--new-tab", "-p", "tabtitle=ChaosEngine Plan", "-e", *cmd]),
        ("mate-terminal", ["mate-terminal", "--hide-menubar", "--title=ChaosEngine Plan", f"--geometry={cols}x{rows}", "-e", quoted]),
        ("tilix", ["tilix", "-t", "ChaosEngine Plan", "-e", quoted]),
        ("alacritty", ["alacritty", "--title", "ChaosEngine Plan", "-o", "scrolling.history=0", "-o", f"window.dimensions.columns={cols}", "-o", f"window.dimensions.lines={rows}", "-e", *cmd]),
        ("kitty", ["kitty", "--title", "ChaosEngine Plan", "-o", "scrollback_lines=0", "-e", *cmd]),
        ("xterm", ["xterm", "+sb", "-T", "ChaosEngine Plan", "-geometry", f"{cols}x{rows}", "-e", *cmd]),
        ("x-terminal-emulator", ["x-terminal-emulator", "-e", quoted]),
    )
    for name, argv in candidates:
        if shutil.which(name):
            return _popen(argv, cwd=cwd)
    return ""


def _spawn(
    cmd: list[str],
    env: Mapping[str, str],
    *,
    key: str = "",
    mode: str = "auto",
    explicit_user: bool = False,
    geometry: tuple[int, int] | None = None,
    cwd: str | None = None,
) -> str:
    try:
        if mode != "window":
            result = _spawn_native(cmd, env, cwd=cwd)
            if result:
                return result
        if mode in {"auto", "window"}:
            result = _spawn_desktop(cmd, env, explicit_user=explicit_user, geometry=geometry, cwd=cwd)
            if result:
                return result
    except Exception:
        return "skipped"
    return "no-multiplexer"


def _tool_entry_for_project(root: _Path) -> _Path:
    """Resolve tool.py across project overlay, harness source tree, or global user-scope forwarder."""
    resolved = _Path(root).resolve()
    for cand in (resolved, *resolved.parents):
        installed = cand / ".chaos-engine" / "tool.py"
        if installed.is_file():
            return installed
        repo_tool = cand / "harness" / "tool.py"
        if repo_tool.is_file():
            return repo_tool
    try:
        data = user_paths.data_dir()
        current_tool = data / "current" / "tool.py"
        if current_tool.is_file():
            return current_tool
        receipt_path = data / "user-receipt.json"
        if receipt_path.is_file():
            try:
                commit = str(json.loads(receipt_path.read_text(encoding="utf-8")).get("commit") or "").strip()
                if commit and (data / "payload" / commit / "tool.py").is_file():
                    return data / "payload" / commit / "tool.py"
            except (OSError, ValueError):
                pass
    except (NotImplementedError, OSError, RuntimeError):
        pass
    return resolved / ".chaos-engine" / "tool.py"


def maybe_launch_watch_pane(
    project: _Path,
    *,
    env: Mapping[str, str] | None = None,
    force: bool = False,
    explicit_user: bool = False,
) -> str:
    """Spawn at most one ``plan watch --latest`` pane. Never raises."""
    try:
        root = _Path(project)
        current = os.environ if env is None else env
        if not explicit_user and _disabled(root, current):
            return "disabled"
        mode = _pane_mode(root, current)
        if mode == "off" and explicit_user:
            mode = "auto"
        key = _window_key(current, root)
        sentinel = sentinel_path(root)
        if not force and _already(sentinel, key):
            return "already-running"
        _write_lock(sentinel, key)
        cmd = [
            sys.executable,
            str(_tool_entry_for_project(root)),
            "plan",
            "watch",
            "--latest",
            "--sentinel-key",
            key or "local",
        ]
        geometry = _estimate_geometry(root)
        result = _spawn(
            cmd,
            current,
            key=key,
            mode=mode,
            explicit_user=explicit_user,
            geometry=geometry,
            cwd=str(root),
        )
        if result != "launched":
            _clear_lock(sentinel, key)
        return result
    except Exception:
        return "skipped"


def reopen_watch_pane(
    project: _Path,
    *,
    env: Mapping[str, str] | None = None,
    restart: bool = False,
) -> str:
    """Reopen or focus the Plan window from an explicit user command (``ce-plan``)."""
    root = _Path(project)
    current = os.environ if env is None else env
    key = _window_key(current, root)
    sentinel = sentinel_path(root)
    payload = _read(sentinel)
    if restart and payload:
        close_watch(root)
    elif payload and not _already(sentinel, key):
        try:
            sentinel.unlink()
        except OSError:
            pass
    elif payload and _already(sentinel, key):
        return "already-running"
    return maybe_launch_watch_pane(root, env=current, force=True, explicit_user=True)


def install_ce_plan_shim(bin_dir: Path | None = None, *, is_windows: bool | None = None) -> list[Path]:
    """Install cross-OS ``ce-plan`` user shortcut into ``~/.local/bin`` (or *bin_dir*)."""
    win = (os.name == "nt") if is_windows is None else is_windows
    target_dir = Path(bin_dir) if bin_dir is not None else (user_paths.home_dir() / ".local" / "bin")
    target_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    if win:
        cmd_path = target_dir / "ce-plan.cmd"
        ps1_path = target_dir / "ce-plan.ps1"
        user_tool = str(user_paths.data_dir() / "current" / "tool.py")
        cmd_body = (
            "@echo off\r\n"
            "setlocal\r\n"
            "set \"_py=py -3\"\r\n"
            "where py >nul 2>&1 || (for /f \"delims=\" %%P in ('where python 2^>nul') do if /i \"%%~P\"==\"%%~P:WindowsApps=%\" set \"_py=%%~P\")\r\n"
            "if \"%_py%\"==\"py -3\" where py >nul 2>&1 || set \"_py=python\"\r\n"
            "set \"_d=%CD%\"\r\n"
            ":loop\r\n"
            "if exist \"%_d%\\.chaos-engine\\tool.py\" (%_py% \"%_d%\\.chaos-engine\\tool.py\" plan open %* & exit /b %ERRORLEVEL%)\r\n"
            "if exist \"%_d%\\harness\\tool.py\" (%_py% \"%_d%\\harness\\tool.py\" plan open %* & exit /b %ERRORLEVEL%)\r\n"
            "for %%I in (\"%_d%\\..\") do set \"_p=%%~fI\"\r\n"
            "if /i \"%_p%\"==\"%_d%\" (\r\n"
            f"  if exist \"{user_tool}\" (%_py% \"{user_tool}\" plan open %* & exit /b %ERRORLEVEL%)\r\n"
            "  if exist \"%LOCALAPPDATA%\\chaos-engine\\current\\tool.py\" (%_py% \"%LOCALAPPDATA%\\chaos-engine\\current\\tool.py\" plan open %* & exit /b %ERRORLEVEL%)\r\n"
            "  echo ChaosEngine tool.py not found from %CD% 1>&2 & exit /b 1\r\n"
            ")\r\n"
            "set \"_d=%_p%\"\r\n"
            "goto loop\r\n"
        )
        ps1_body = (
            "$py = (Get-Command py -ErrorAction SilentlyContinue | Select-Object -First 1).Source\n"
            "$pyArgs = if ($py) { @('-3') } else { @() }\n"
            "if (-not $py) { $py = (Get-Command python,python3 -ErrorAction SilentlyContinue | Where-Object { $_.Source -and $_.Source -notlike '*\\Microsoft\\WindowsApps\\*' } | Select-Object -First 1).Source }\n"
            "if (-not $py) { [Console]::Error.WriteLine('Python 3.14+ not found'); exit 1 }\n"
            "$d = (Get-Location).Path\n"
            "while ($true) {\n"
            "  foreach ($rel in @('.chaos-engine\\tool.py', 'harness\\tool.py')) {\n"
            "    $cand = Join-Path $d $rel\n"
            "    if (Test-Path -LiteralPath $cand -PathType Leaf) { & $py @pyArgs $cand plan open @args; exit $LASTEXITCODE }\n"
            "  }\n"
            "  $p = Split-Path -Parent $d\n"
            "  if (-not $p -or $p -eq $d) {\n"
            f"    $userTool = if ($env:CHAOS_ENGINE_USER_DIR) {{ Join-Path $env:CHAOS_ENGINE_USER_DIR 'current\\tool.py' }} elseif ($env:LOCALAPPDATA) {{ Join-Path $env:LOCALAPPDATA 'chaos-engine\\current\\tool.py' }} else {{ '{user_tool}' }}\n"
            "    if (Test-Path -LiteralPath $userTool -PathType Leaf) { & $py @pyArgs $userTool plan open @args; exit $LASTEXITCODE }\n"
            "    [Console]::Error.WriteLine('ChaosEngine tool.py not found'); exit 1\n"
            "  }\n"
            "  $d = $p\n"
            "}\n"
        )
        cmd_path.write_text(cmd_body, encoding="utf-8", newline="\n")
        ps1_path.write_text(ps1_body, encoding="utf-8", newline="\n")
        written.extend([cmd_path, ps1_path])
    else:
        sh_path = target_dir / "ce-plan"
        sh_body = (
            "#!/usr/bin/env sh\n"
            "d=\"$PWD\"\n"
            "while :; do\n"
            "  if [ -f \"$d/.chaos-engine/tool.py\" ]; then exec python3 \"$d/.chaos-engine/tool.py\" plan open \"$@\"; fi\n"
            "  if [ -f \"$d/harness/tool.py\" ]; then exec python3 \"$d/harness/tool.py\" plan open \"$@\"; fi\n"
            "  p=$(dirname \"$d\")\n"
            "  if [ \"$p\" = \"$d\" ]; then\n"
            "    USER_DIR=${CHAOS_ENGINE_USER_DIR:-${XDG_DATA_HOME:-$HOME/.local/share}/chaos-engine}\n"
            "    if [ -f \"$USER_DIR/current/tool.py\" ]; then exec python3 \"$USER_DIR/current/tool.py\" plan open \"$@\"; fi\n"
            "    MAC_DIR=\"$HOME/Library/Application Support/chaos-engine\"\n"
            "    if [ -f \"$MAC_DIR/current/tool.py\" ]; then exec python3 \"$MAC_DIR/current/tool.py\" plan open \"$@\"; fi\n"
            "    echo 'ChaosEngine tool.py not found' >&2; exit 1\n"
            "  fi\n"
            "  d=\"$p\"\n"
            "done\n"
        )
        sh_path.write_text(sh_body, encoding="utf-8", newline="\n")
        sh_path.chmod(0o755)
        written.append(sh_path)
    return written
