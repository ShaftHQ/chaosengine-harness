"""Ordered parts of this module. Edit the part files, not this loader."""
from __future__ import annotations

import sys


def _stdin_text() -> str:
    stream = sys.stdin
    if stream is None or stream.closed:
        return ""
    try:
        if stream.isatty():
            return ""
    except OSError:
        return ""
    return stream.read()


if __name__ == "__main__":
    _raw = _stdin_text()
    if not _raw and not any(arg in {"--help", "-h"} for arg in sys.argv[1:]):
        raise SystemExit(0)
    import io

    sys.stdin = io.StringIO(_raw)

import importlib.util
from pathlib import Path

_PARTS = Path(__file__).resolve().parent / "kernel_parts"


def _load_parts() -> None:
    helper = Path(__file__).resolve().with_name("_part_loader.py")
    spec = importlib.util.spec_from_file_location("_ce_part_loader", helper)
    if spec is None or spec.loader is None:
        raise ImportError(helper)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.load_parts(globals(), _PARTS, __name__)


_load_parts()
