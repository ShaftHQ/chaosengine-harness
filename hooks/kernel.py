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


def _skip_cold_start(raw: str) -> bool:
    return not raw and not any(arg in {"--help", "-h"} for arg in sys.argv[1:])


if __name__ == "__main__":
    _raw = _stdin_text()
    if _skip_cold_start(_raw):
        raise SystemExit(0)
else:
    _raw = ""

import importlib.util
import io
from pathlib import Path

_PARTS = Path(__file__).resolve().parent / "kernel_parts"


def _sibling(name: str):
    path = Path(__file__).resolve().with_name(name)
    spec = importlib.util.spec_from_file_location(f"_ce_{path.stem}", path)
    if spec is None or spec.loader is None:
        raise ImportError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _load_parts() -> None:
    helper = Path(__file__).resolve().with_name("_part_loader.py")
    spec = importlib.util.spec_from_file_location("_ce_part_loader", helper)
    if spec is None or spec.loader is None:
        raise ImportError(helper)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.load_parts(globals(), _PARTS, __name__)


def _main(raw: str) -> int:
    if raw and _sibling("hook_daemon.py").handled(raw):
        return 0
    if raw and _sibling("fast_path.py").handled(raw):
        return 0
    sys.stdin = io.StringIO(raw)
    _load_parts()
    return 0


if __name__ == "__main__":
    raise SystemExit(_main(_raw))
else:
    _load_parts()
