"""Process-lifetime cache for hook modules loaded by path. Stdlib only."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType


def load_cached(module_name: str, path: Path) -> ModuleType:
    """Return the module for ``path``, compiling it once per process."""
    resolved = Path(path).resolve()
    cached = sys.modules.get(module_name)
    cached_file = getattr(cached, "__file__", None) if cached is not None else None
    if cached is not None and cached_file is not None and Path(cached_file).resolve() == resolved:
        return cached
    spec = importlib.util.spec_from_file_location(module_name, resolved)
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot load {resolved}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module
