"""Opt-in per-session hook worker. CE_HOOK_DAEMON=1. Idle cutoff is 5 minutes.

The clock is an argument. Tests advance it. The process does not sleep for the cutoff.
"""

from __future__ import annotations

import hashlib
import os
import socket
import tempfile
import time
from collections.abc import Callable
from pathlib import Path

IDLE_S = 300.0


def idle_expired(last: float, now: float, idle_s: float = IDLE_S) -> bool:
    """True when the worker has been idle for the cutoff. Equal to the cutoff exits."""
    return (now - last) >= idle_s


class Worker:
    """In-process worker. ``clock`` returns seconds. ``poll`` stops it at the cutoff."""

    def __init__(self, clock: Callable[[], float], idle_s: float = IDLE_S) -> None:
        self.clock = clock
        self.idle_s = idle_s
        self.last = clock()
        self.alive = True

    def poll(self) -> bool:
        if idle_expired(self.last, self.clock(), self.idle_s):
            self.alive = False
        return self.alive

    def handle(self, payload: str) -> str:
        if not self.poll():
            return ""
        self.last = self.clock()
        return payload


def socket_path(session: str, root: Path | None = None) -> Path:
    base = root or Path(os.environ.get("XDG_RUNTIME_DIR") or tempfile.gettempdir())
    safe = "".join(char for char in session if char.isalnum() or char in "-_")[:80] or "session"
    candidate = base / f"ce-hook-{safe}.sock"
    if len(str(candidate).encode("utf-8")) >= 96:
        digest = hashlib.sha256(session.encode("utf-8")).hexdigest()[:16]
        candidate = base / f"ce-{digest}.sock"
    return candidate


def worker_up(path: Path) -> bool:
    if not path.exists():
        return False
    try:
        client = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        client.settimeout(0.05)
        client.connect(str(path))
        client.close()
    except OSError:
        return False
    return True


def ask(path: Path, payload: str) -> str | None:
    """Send one payload. None when the worker is absent, so the caller cold-starts."""
    try:
        client = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        client.settimeout(0.2)
        client.connect(str(path))
        client.sendall(payload.encode("utf-8"))
        client.shutdown(socket.SHUT_WR)
        chunks = []
        while True:
            piece = client.recv(65536)
            if not piece:
                break
            chunks.append(piece)
        client.close()
    except OSError:
        return None
    return b"".join(chunks).decode("utf-8")


def serve(path: Path, clock: Callable[[], float] | None = None) -> None:
    """One session worker. Stops after the idle cutoff with no request."""
    clock = clock or time.monotonic
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        path.unlink()
    server = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    server.bind(str(path))
    server.listen(8)
    server.settimeout(0.05)
    worker = Worker(clock)
    try:
        while worker.poll():
            try:
                conn, _addr = server.accept()
            except socket.timeout:
                continue
            data = b""
            while True:
                piece = conn.recv(65536)
                if not piece:
                    break
                data += piece
            text = data.decode("utf-8")
            conn.sendall(worker.handle(text).encode("utf-8"))
            conn.close()
    finally:
        server.close()
        if path.exists():
            path.unlink()


def handled(raw: str) -> bool:
    """When the daemon is requested and a worker answers, the cold path is skipped."""
    if os.environ.get("CE_HOOK_DAEMON") != "1" or not raw:
        return False
    path = Path(os.environ["CE_HOOK_DAEMON_SOCK"]) if os.environ.get("CE_HOOK_DAEMON_SOCK") else socket_path(
        os.environ.get("CE_HOOK_SESSION") or "session"
    )
    answer = ask(path, raw)
    if answer is None:
        return False
    import sys

    sys.stdout.write(answer)
    return True
