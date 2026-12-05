#!/usr/bin/env python3
"""Root forwarder for installer/bootstrap.py (SHIM_POLICY)."""

from __future__ import annotations

import runpy
from pathlib import Path

_TARGET = Path(__file__).resolve().parent / "installer" / "bootstrap.py"

if __name__ == "__main__":
    runpy.run_path(str(_TARGET), run_name="__main__")
else:
    _ns = runpy.run_path(str(_TARGET))
    globals().update(
        {key: value for key, value in _ns.items() if not key.startswith("__")}
    )
