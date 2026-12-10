"""Atomic text and JSON writes. Stdlib only. Same behavior on Linux, macOS, and Windows."""

from __future__ import annotations

import json
import os
import threading
import time
from pathlib import Path


def atomic_write_text(
    path: Path,
    text: str,
    *,
    encoding: str = "utf-8",
    fsync: bool = True,
) -> None:
    """Write ``text`` via a sibling temp file and ``os.replace``."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_name(f".{target.name}.{os.getpid()}.{threading.get_ident()}.tmp")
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
) -> None:
    """Serialize JSON with a trailing newline and write it atomically."""
    text = json.dumps(payload, indent=indent, sort_keys=sort_keys) + "\n"
    atomic_write_text(path, text)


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
