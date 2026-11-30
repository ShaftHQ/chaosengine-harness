"""Load ordered sibling part files as modules without a compile/exec shim."""

from __future__ import annotations

import importlib._bootstrap as _bootstrap
import importlib.machinery
import importlib.util
import sys
from pathlib import Path


class _PartLoader(importlib.machinery.SourceFileLoader):
    def __init__(self, name: str, path: str, parent_name: str, parent_file: str) -> None:
        super().__init__(name, path)
        self._parent_name = parent_name
        self._parent_file = parent_file

    def exec_module(self, module):  # noqa: A003 - importlib API name
        code_name = module.__name__
        if code_name == "__main__":
            module.__name__ = self.name
            code_name = self.name
        code = self.get_code(code_name)
        module.__name__ = self._parent_name
        module.__file__ = self._parent_file
        _bootstrap._call_with_frames_removed(eval, code, module.__dict__)


def load_parts(parent: dict, directory: Path, module_name: str) -> None:
    """Run each part with the parent module's __name__ and __file__."""
    parent_name = str(parent.get("__name__") or module_name)
    parent_file = str(parent.get("__file__") or directory)
    shared = {key: value for key, value in parent.items() if not key.startswith("__")}
    for part in sorted(path for path in directory.glob("*.py") if path.name != "__init__.py"):
        name = f"{module_name}_{part.stem}"
        loader = _PartLoader(name, str(part), parent_name, parent_file)
        spec = importlib.util.spec_from_loader(name, loader, origin=parent_file)
        if spec is None:
            raise ImportError(part)
        module = importlib.util.module_from_spec(spec)
        module.__dict__.update(shared)
        sys.modules[name] = module
        try:
            loader.exec_module(module)
        finally:
            sys.modules.pop(name, None)
        for key, value in module.__dict__.items():
            if not key.startswith("__"):
                shared[key] = value
                parent[key] = value
