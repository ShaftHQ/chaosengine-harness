"""Issue 448: operation_boundary.py stays a facade over a real package."""

from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
from runtime.repo_layout import rules_root  # noqa: E402
RULES = rules_root(ROOT)
FACADE = RULES / "operation_boundary.py"
PACKAGE = RULES / "operation_boundary_pkg"
PUBLIC = (
    "force_push_block",
    "force_push_hint",
    "head_destination_block",
    "private_remote_block",
    "relayed_delete_block",
    "secret_failures",
    "stage_of_command",
    "record_stage_event",
    "observe_commands",
    "output_secret_block",
    "committed_secret_failures",
    "pdca_push_failures",
    "command_blocks",
    "disk_blocks",
    "_shell_statements",
    "_output_has_guarded_secret",
)


def _modules() -> list[Path]:
    if not PACKAGE.is_dir():
        return []
    return sorted(
        path
        for path in PACKAGE.glob("*.py")
        if path.is_file() and path.name != "__init__.py"
    )


def test_operation_boundary_is_split_across_package_modules() -> None:
    modules = _modules()
    py_files = [path for path in RULES.glob("*.py") if path.is_file()]
    only_facade = len(py_files) == 1 and py_files[0].name == "operation_boundary.py"
    assert FACADE.is_file()
    assert not (only_facade and len(modules) < 2)
    assert len(modules) >= 2
    facade_text = FACADE.read_text(encoding="utf-8")
    assert "operation_boundary_pkg" in facade_text
    assert "def force_push_block" not in facade_text
    assert "def _shell_statements" not in facade_text
    package_text = "\n".join(path.read_text(encoding="utf-8") for path in modules)
    assert "def force_push_block" in package_text
    assert "def _shell_statements" in package_text
    spec = importlib.util.spec_from_file_location("ce_operation_boundary_448", FACADE)
    if spec is None or spec.loader is None:
        raise RuntimeError(FACADE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    for name in PUBLIC:
        assert callable(getattr(module, name)), name
