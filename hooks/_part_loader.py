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
    """Run each part in the parent globals so later parts see earlier names."""
    for part in sorted(path for path in directory.glob("*.py") if path.name != "__init__.py"):
        name = f"{module_name}_{part.stem}"
        loader = importlib.machinery.SourceFileLoader(name, str(part))
        code = loader.get_code(name)
        _bootstrap._call_with_frames_removed(eval, code, parent)
