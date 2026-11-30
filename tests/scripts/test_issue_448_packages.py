"""Issue 448: production loaders do not compile and exec numbered part files."""

from __future__ import annotations

import importlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LOADERS = (
    "install.py",
    "runtime/stores.py",
    "runtime/dependencies.py",
    "runtime/retrieve.py",
    "runtime/delete_guard.py",
    "runtime/hosts.py",
    "hooks/kernel.py",
    "hooks/guard.py",
    "hooks/retrieve_justification.py",
    "plugins/chaos-engine/hooks/kernel.py",
    "plugins/chaos-engine/hooks/guard.py",
)
_FORBIDDEN = re.compile(r"\b(?:compile|exec)\s*\(")


def test_loaders_do_not_compile_or_exec_parts() -> None:
    for relative in LOADERS:
        text = (ROOT / relative).read_text(encoding="utf-8")
        assert "_parts" in text, relative
        assert _FORBIDDEN.search(text) is None, relative


def test_runtime_packages_import() -> None:
    root = str(ROOT)
    if root not in sys.path:
        sys.path.insert(0, root)
    for name in (
        "runtime.stores",
        "runtime.dependencies",
        "runtime.retrieve",
        "runtime.delete_guard",
        "runtime.hosts",
    ):
        assert importlib.import_module(name).__file__
