"""Ordered parts of this module. Edit the part files, not this loader."""
from __future__ import annotations

import importlib.util
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_REPO = _HERE.parent if _HERE.name == "installer" else _HERE
_PARTS = _HERE / "install_parts"
_HELPER = _REPO / "hooks" / "_part_loader.py"


def _load_parts() -> None:
    spec = importlib.util.spec_from_file_location("_ce_part_loader", _HELPER)
    if spec is None or spec.loader is None:
        raise ImportError(_HELPER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.load_parts(globals(), _PARTS, __name__)


_load_parts()
