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
import sys
import time
from pathlib import Path

_STILL_ACTIVE = 259
_PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
_MAX_PID = 0x7FFFFFFF


def _coerce_pid(pid: object) -> int | None:
    if isinstance(pid, bool):
        return None
    try:
        number = int(pid)
    except (TypeError, ValueError, OverflowError):
        return None
    return number if 0 < number <= _MAX_PID else None


def pid_start_token(pid: object, *, proc_root: Path | None = None) -> str:
    """Return kernel process start-time fingerprint when available (guards against PID recycling)."""
    number = _coerce_pid(pid)
    if number is None:
        return ""
    proot = Path("/proc") if proc_root is None else Path(proc_root)
    try:
        stat = (proot / str(number) / "stat").read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""
    rparen = stat.rfind(")")
    if rparen < 0:
        return ""
    fields = stat[rparen + 2 :].split()
    if len(fields) >= 20 and fields[19].isdigit():
        return f"proc:{fields[19]}"
    return ""


def _posix_zombie(pid: int) -> bool:
    try:
        stat = Path(f"/proc/{pid}/stat").read_text(encoding="utf-8", errors="replace")
    except OSError:
        return False
    return stat.rsplit(")", 1)[-1].split()[:1] == ["Z"]


def _windows_pid_alive(pid: int) -> bool:  # pragma: no cover - Windows only
    if sys.platform != "win32" or not (0 < pid <= _MAX_PID):
        return False
    try:
        import ctypes
        import ctypes.wintypes
    except ImportError:
        return False

    dll_factory = getattr(ctypes, "WinDLL", None)
    if dll_factory is None:
        return True
    kernel32 = dll_factory("kernel32", use_last_error=True)
    kernel32.OpenProcess.argtypes = [
        ctypes.wintypes.DWORD,
        ctypes.wintypes.BOOL,
        ctypes.wintypes.DWORD,
    ]
    kernel32.OpenProcess.restype = ctypes.wintypes.HANDLE
    kernel32.GetExitCodeProcess.argtypes = [
        ctypes.wintypes.HANDLE,
        ctypes.POINTER(ctypes.wintypes.DWORD),
    ]
    kernel32.GetExitCodeProcess.restype = ctypes.wintypes.BOOL
    kernel32.CloseHandle.argtypes = [ctypes.wintypes.HANDLE]
    kernel32.CloseHandle.restype = ctypes.wintypes.BOOL
    try:
        handle = kernel32.OpenProcess(_PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
    except ( ctypes.ArgumentError, OverflowError, OSError, SystemError ):
        return False
    if not handle:
        return ctypes.get_last_error() == 5  # ERROR_ACCESS_DENIED => process exists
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
    except (ProcessLookupError, OverflowError):
        return False
    except PermissionError:
        return True
    except OSError:
        return False
    return not _posix_zombie(number)


def _signal_posix(pid: int, sig: int, *, tree: bool, pgid: int | None) -> None:
    if pgid and pgid > 1:
        with contextlib.suppress(ProcessLookupError, PermissionError, OSError, OverflowError):
            os.killpg(pgid, sig)
    elif tree:
        with contextlib.suppress(ProcessLookupError, PermissionError, OSError, OverflowError):
            if os.getpgid(pid) == pid:
                os.killpg(pid, sig)
    with contextlib.suppress(ProcessLookupError, PermissionError, OSError, OverflowError):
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
        taskkill = shutil.which("taskkill")
        if not taskkill:
            return not pid_alive(number)
        argv = [taskkill, "/PID", str(number)]
        if tree:
            argv.append("/T")
        if force:
            argv.append("/F")
        with contextlib.suppress(OSError, subprocess.TimeoutExpired):
            subprocess.run(argv, capture_output=True, check=False, timeout=max(1.0, float(timeout) + 5.0))  # nosec B603
        if not force and timeout > 0 and pid_alive(number):
            deadline = time.monotonic() + float(timeout)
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
