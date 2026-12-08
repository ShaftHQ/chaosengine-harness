"""Cross-OS process liveness and tree termination helpers (#696).

Stdlib only. Avoids raw ``os.kill(pid, 0)`` / ``SIGTERM`` pitfalls on Windows
(where ``os.kill(pid, 0)`` terminates or raises and ``install_parts`` leaked
snapshots by hardcoding ``True``) and handles POSIX zombie states cleanly.
"""

from __future__ import annotations

import contextlib
import os
import shutil
import signal
import subprocess  # nosec B404 - fixed argv taskkill on Windows only.
import time
from pathlib import Path

_STILL_ACTIVE = 259
_PROCESS_QUERY_LIMITED_INFORMATION = 0x1000


def _coerce_pid(pid: object) -> int | None:
    if isinstance(pid, bool):
        return None
    try:
        number = int(pid)
    except (TypeError, ValueError):
        return None
    return number if number > 0 else None


def _posix_zombie(pid: int) -> bool:
    try:
        stat = Path(f"/proc/{pid}/stat").read_text(encoding="utf-8", errors="replace")
    except OSError:
        return False
    return stat.rsplit(")", 1)[-1].split()[:1] == ["Z"]


def _windows_pid_alive(pid: int) -> bool:  # pragma: no cover - Windows only
    import ctypes
    import ctypes.wintypes

    dll_factory = getattr(ctypes, "WinDLL", None)
    if dll_factory is None:
        return True
    kernel32 = dll_factory("kernel32", use_last_error=True)
    handle = kernel32.OpenProcess(_PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
    if not handle:
        return False
    code = ctypes.wintypes.DWORD(0)
    try:
        ok = kernel32.GetExitCodeProcess(handle, ctypes.byref(code))
    finally:
        kernel32.CloseHandle(handle)
    return bool(ok) and code.value == _STILL_ACTIVE


def pid_alive(pid: object) -> bool:
    """Return True while *pid* is an active non-zombie process."""
    number = _coerce_pid(pid)
    if number is None:
        return False
    if os.name == "nt":
        return _windows_pid_alive(number)
    try:
        os.kill(number, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    except OSError:
        return False
    return not _posix_zombie(number)


def _signal_posix(pid: int, sig: int, *, tree: bool, pgid: int | None) -> None:
    if pgid and pgid > 1:
        with contextlib.suppress(ProcessLookupError, PermissionError, OSError):
            os.killpg(pgid, sig)
    elif tree:
        with contextlib.suppress(ProcessLookupError, PermissionError, OSError):
            os.killpg(pid, sig)
    with contextlib.suppress(ProcessLookupError, PermissionError, OSError):
        os.kill(pid, sig)


def terminate_process(
    pid: object,
    *,
    tree: bool = True,
    pgid: int | None = None,
    timeout: float = 2.0,
    force: bool = False,
) -> bool:
    """Terminate *pid* (and optionally its process tree) across Windows and POSIX."""
    number = _coerce_pid(pid)
    if number is None:
        return False
    if os.name == "nt":
        taskkill = shutil.which("taskkill") or "taskkill"
        argv = [taskkill, "/PID", str(number)]
        if tree:
            argv.append("/T")
        if force:
            argv.append("/F")
        try:
            subprocess.run(argv, capture_output=True, check=False, timeout=max(1.0, float(timeout) + 5.0))  # nosec B603
        except (OSError, subprocess.TimeoutExpired):
            with contextlib.suppress(OSError, ProcessLookupError):
                os.kill(number, getattr(signal, "SIGTERM", 15))
        if not force and timeout > 0 and pid_alive(number):
            deadline = time.monotonic() + min(float(timeout), 1.0)
            while time.monotonic() < deadline and pid_alive(number):
                time.sleep(0.05)
            if pid_alive(number):
                force_argv = [taskkill, "/PID", str(number), *(["/T"] if tree else []), "/F"]
                with contextlib.suppress(OSError, subprocess.TimeoutExpired):
                    subprocess.run(force_argv, capture_output=True, check=False, timeout=5.0)  # nosec B603
        return not pid_alive(number)

    sig = signal.SIGKILL if force else signal.SIGTERM
    _signal_posix(number, sig, tree=tree, pgid=pgid)
    if force or timeout <= 0:
        return not pid_alive(number)
    deadline = time.monotonic() + float(timeout)
    while time.monotonic() < deadline:
        if not pid_alive(number):
            return True
        time.sleep(0.05)
    _signal_posix(number, signal.SIGKILL, tree=tree, pgid=pgid)
    short_wait = time.monotonic() + 0.5
    while time.monotonic() < short_wait and pid_alive(number):
        time.sleep(0.02)
    return not pid_alive(number)
