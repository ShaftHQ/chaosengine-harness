"""Ordered parts of this module. Edit the part files, not this loader."""
from __future__ import annotations

from pathlib import Path

_PARTS = Path(__file__).resolve().parent / "retrieve_justification_parts"


def _load_parts() -> None:
    glob = globals()
    for part in sorted(_PARTS.glob("*.py")):
        code = compile(part.read_text(encoding="utf-8"), str(part), "exec")
        exec(code, glob)  # nosec B102 - ordered local parts of this module


_load_parts()
