"""Atomic text and JSON writes + cross-platform advisory file locking. Stdlib only."""

from __future__ import annotations

import contextlib
import errno
import itertools
import json
import os
import threading
import time
from collections.abc import Iterator
from pathlib import Path

_NONCE = itertools.count()
_THREAD_LOCKS_GUARD = threading.Lock()
_THREAD_LOCKS: dict[str, threading.RLock] = {}
_LOCK_DEPTH: dict[tuple[str, int], int] = {}


def _thread_lock_for(key: str) -> threading.RLock:
    with _THREAD_LOCKS_GUARD:
        lock = _THREAD_LOCKS.get(key)
        if lock is None:
            lock = threading.RLock()
            _THREAD_LOCKS[key] = lock
        return lock


def _lock_file_path(path: Path | str) -> Path:
    target = Path(path)
    if target.name.endswith(".lock"):
        return target
    return target.with_name(f".{target.name}.lock")


def _try_acquire_os_lock(fd: int) -> bool:
    if os.name == "nt":
        import msvcrt

        try:
            os.lseek(fd, 0, os.SEEK_SET)
            msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
            return True
        except OSError:
            return False
    import fcntl

    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return True
    except BlockingIOError:
        return False
    except OSError as exc:
        if exc.errno in {errno.EAGAIN, errno.EACCES, errno.EWOULDBLOCK}:
            return False
        raise


def _release_os_lock(fd: int) -> None:
    if os.name == "nt":
        import msvcrt

        with contextlib.suppress(OSError):
            os.lseek(fd, 0, os.SEEK_SET)
            msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
        return
    import fcntl

    with contextlib.suppress(OSError):
        fcntl.flock(fd, fcntl.LOCK_UN)


@contextlib.contextmanager
def file_lock(
    path: Path | str,
    timeout: float = 10.0,
    *,
    poll_interval: float = 0.02,
) -> Iterator[Path]:
    """Cross-platform exclusive advisory file lock (POSIX fcntl.flock, Windows msvcrt)."""
    lock_path = _lock_file_path(path)
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    deadline = time.monotonic() + max(0.0, float(timeout))
    sleep_step = max(0.001, float(poll_interval))

    try:
        key = str(lock_path.resolve())
    except OSError:
        key = str(lock_path)
    tlock = _thread_lock_for(key)

    remaining = max(0.0, deadline - time.monotonic())
    if not tlock.acquire(timeout=remaining):
        raise TimeoutError(f"timed out acquiring thread lock on {lock_path}")

    depth_key = (key, threading.get_ident())
    with _THREAD_LOCKS_GUARD:
        prev_depth = _LOCK_DEPTH.get(depth_key, 0)
        _LOCK_DEPTH[depth_key] = prev_depth + 1
    handle = None
    os_locked = False
    try:
        if prev_depth == 0:
            handle = lock_path.open("a+b")
            fd = handle.fileno()
            while True:
                if _try_acquire_os_lock(fd):
                    os_locked = True
                    break
                if time.monotonic() >= deadline:
                    raise TimeoutError(f"timed out acquiring file lock on {lock_path}")
                time.sleep(min(sleep_step, max(0.001, deadline - time.monotonic())))
        yield lock_path
    finally:
        with _THREAD_LOCKS_GUARD:
            cur = _LOCK_DEPTH.get(depth_key, 1) - 1
            if cur <= 0:
                _LOCK_DEPTH.pop(depth_key, None)
            else:
                _LOCK_DEPTH[depth_key] = cur
        if handle is not None:
            if os_locked:
                _release_os_lock(handle.fileno())
            with contextlib.suppress(OSError):
                handle.close()
        tlock.release()


def atomic_write_text(
    path: Path,
    text: str,
    *,
    encoding: str = "utf-8",
    fsync: bool = True,
) -> None:
    """Write ``text`` via a PID+thread+nonce-unique sibling temp file and ``os.replace``."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary: Path | None = target.with_name(
        f".{target.name}.{os.getpid()}.{threading.get_ident()}.{next(_NONCE)}.tmp"
    )
    try:
        with temporary.open("w", encoding=encoding, newline="\n") as handle:
            handle.write(text)
            handle.flush()
            if fsync:
                os.fsync(handle.fileno())
        _replace(temporary, target)
        temporary = None
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def atomic_write_json(
    path: Path,
    payload: object,
    *,
    indent: int | None = 2,
    sort_keys: bool = True,
    fsync: bool = True,
) -> None:
    """Serialize JSON with a trailing newline and write it atomically."""
    text = json.dumps(payload, indent=indent, sort_keys=sort_keys) + "\n"
    atomic_write_text(path, text, fsync=fsync)


def _replace(source: Path, target: Path) -> None:
    delay = 0.01
    for attempt in range(3):
        try:
            os.replace(source, target)
            return
        except PermissionError as error:
            winerror = getattr(error, "winerror", None)
            if winerror not in {5, 32} or attempt == 2:
                raise
            time.sleep(delay)
            delay *= 2
