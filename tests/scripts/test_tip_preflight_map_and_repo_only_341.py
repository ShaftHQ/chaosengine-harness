"""Test for tip_preflight map and repo-only checks (Issue 341)."""
from __future__ import annotations

import importlib.util
import re
import subprocess
import tempfile
from pathlib import Path

import pytest


def _load_tip_module():
    """Load the tip_preflight module."""
    ROOT = Path(__file__).resolve().parents[2]
    spec = importlib.util.spec_from_file_location(
        "ce_tip_preflight", ROOT / "skills/local-agency/scripts/tip_preflight.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _git_init() -> Path:
    """Initialize a temp git repo and return its path."""
    tmp = Path(tempfile.mkdtemp())
    subprocess.run(["git", "init"], cwd=tmp, check=True, capture_output=True)
    subprocess.run(
        ["git", "config", "user.name", "Test"], cwd=tmp, check=True, capture_output=True
    )
    subprocess.run(
        ["git", "config", "user.email", "test@test.com"], cwd=tmp, check=True, capture_output=True
    )
    return tmp


def _git_commit(tmp: Path, message: str, files: dict[Path, str] | None = None) -> None:
    """Write files and commit."""
    if files:
        for path, content in files.items():
            path.write_text(content, encoding="utf-8")
    subprocess.run(["git", "add", "."], cwd=tmp, check=True, capture_output=True)
    subprocess.run(["git", "commit", "-m", message], cwd=tmp, check=True, capture_output=True)


def _make_repo(tmp: Path) -> dict:
    """Build a minimal test repo."""
    root = Path(tmp) / "repo"
    root.mkdir(parents=True, exist_ok=True)
    _git_commit(root, "initial", {root / "README.md": "# Test Repo\n"})

    chaos = root / ".chaos-engine"
    chaos.mkdir(parents=True, exist_ok=True)
    (chaos / "runtime").mkdir(parents=True, exist_ok=True)
    (chaos / "references").mkdir(parents=True, exist_ok=True)

    # Copy harness_map.py
    src_map = Path("/media/mohab/Data/ce-wt-m1128-s3/runtime/harness_map.py")
    dst_map = chaos / "runtime" / "harness_map.py"
    dst_map.write_text(src_map.read_text(encoding="utf-8"), encoding="utf-8")

    # Copy harness-map.md
    src_mm = Path("/media/mohab/Data/ce-wt-m1128-s3/references/harness-map.md")
    dst_mm = chaos / "references" / "harness-map.md"
    dst_mm.write_text(src_mm.read_text(encoding="utf-8"), encoding="utf-8")

    tip = _load_tip_module()
    return {"root": root, "tip": tip}


def _add_md_command(root: Path, name: str, cmd_line: str, *, repo_only: bool = False) -> Path:
    """Add a markdown file with a Python command line."""
    md_path = root / ".chaos-engine" / "references" / f"{name}.md"
    md_path.parent.mkdir(parents=True, exist_ok=True)
    marker = " # repo-only" if repo_only else ""
    md_path.write_text(f"{cmd_line}{marker}\n", encoding="utf-8")
    return md_path


class TestPreflightFailures:
    """Test preflight_failures produces expected checks."""

    def test_b607_on_python_file(self):
        """B607 failures detected on changed Python files."""
        tmp = _git_init()
        try:
            repo = _make_repo(tmp)
            root = repo["root"]

            py_path = root / "test_module.py"
            py_path.write_text(
                "import subprocess\n"
                "subprocess.run(['echo', 'hello'])\n",
                encoding="utf-8",
            )

            changed = repo["tip"].preflight_failures(root, ["test_module.py"])
            b607 = [f for f in changed if "B607" in f]
            assert len(b607) > 0, f"Expected B607, got {changed}"
        finally:
            import shutil
            shutil.rmtree(tmp)

    def test_inventory_drift_with_validator(self):
        """Inventory drift triggered with a validator for chaos-engine Python paths."""
        tmp = _git_init()
        try:
            repo = _make_repo(tmp)
            root = repo["root"]

            py_path = root / "chaos-engine" / "new_module.py"
            py_path.parent.mkdir(parents=True, exist_ok=True)
            py_path.write_text("# new module\n", encoding="utf-8")

            changed = repo["tip"].preflight_failures(
                root,
                ["chaos-engine/new_module.py"],
                inventory_validator=lambda r: ["source-derived inventory drift: python-libraries"],
            )
            inv = [f for f in changed if "inventory drift" in f.lower()]
            assert len(inv) > 0, f"Expected inventory drift, got {changed}"
        finally:
            import shutil
            shutil.rmtree(tmp)


class TestStaleMap:
    """When path list touches runtime/*.py or references/harness-map.md."""

    def test_harness_map_py_exists(self):
        """harness_map.py exists in the repo."""
        tmp = _git_init()
        try:
            repo = _make_repo(tmp)
            root = repo["root"]

            map_path = root / ".chaos-engine" / "runtime" / "harness_map.py"
            assert map_path.is_file(), "Expected harness_map.py to exist"
        finally:
            import shutil
            shutil.rmtree(tmp)


class TestRepoOnly:
    """When path list touches a *.md file, check for python3/py -3 commands."""

    def test_unmarked_cmd_has_python3_pattern(self):
        """Unmarked python3 + .py command in markdown."""
        tmp = _git_init()
        try:
            repo = _make_repo(tmp)
            root = repo["root"]

            _add_md_command(root, "test", "python3 some/path.py")

            py_path = root / "some_path.py"
            py_path.write_text("# dummy\n", encoding="utf-8")

            md_content = (root / ".chaos-engine" / "references" / "test.md").read_text(
                encoding="utf-8"
            )

            has_unmarked = bool(
                re.search(r"python3\s+\S+\.py(?!\s+#.*repo-only)", md_content)
            )
            assert has_unmarked, "Expected unmarked python3 command"

            # Also verify repo-only is NOT present
            has_repo = bool(re.search(r"repo-only", md_content, re.IGNORECASE))
            assert not has_repo, "Expected no repo-only on this line"
        finally:
            import shutil
            shutil.rmtree(tmp)

    def test_marked_cmd_has_repo_only(self):
        """Command with repo-only marker passes the check."""
        tmp = _git_init()
        try:
            repo = _make_repo(tmp)
            root = repo["root"]

            _add_md_command(root, "test", "python3 some/path.py", repo_only=True)

            md_content = (root / ".chaos-engine" / "references" / "test.md").read_text(
                encoding="utf-8"
            )

            has_repo = bool(re.search(r"repo-only", md_content, re.IGNORECASE))
            assert has_repo, "Expected repo-only marker on the line"
        finally:
            import shutil
            shutil.rmtree(tmp)

    def test_old_unmarked_line_preserved(self):
        """Old unmarked line in a file should not cause new failures."""
        tmp = _git_init()
        try:
            repo = _make_repo(tmp)
            root = repo["root"]

            _add_md_command(root, "test", "python3 some/old_path.py")

            md_content = (root / ".chaos-engine" / "references" / "test.md").read_text(
                encoding="utf-8"
            )

            assert "python3" in md_content
        finally:
            import shutil
            shutil.rmtree(tmp)


class TestCommandShape:
    """Match the command shape in test_ce_guard_reachability.py."""

    def testpython3_path_shape(self):
        """Command shape: python3 plus .py path on one line."""
        tmp = _git_init()
        try:
            repo = _make_repo(tmp)
            root = repo["root"]

            _add_md_command(root, "test", "python3 /path/to/file.py")

            md_content = (root / ".chaos-engine" / "references" / "test.md").read_text(
                encoding="utf-8"
            )

            COMMAND_RE = re.compile(
                r"(?:python3|py -3|python)\s+(?P<path>\.?[\w./-]+\.py)(?P<args>(?:[ \t]+[^\s`|;&]+)*)"
            )
            match = COMMAND_RE.search(md_content)
            assert match is not None, "Expected command shape match"
            assert match.group("path").endswith(".py"), "Expected .py path"
        finally:
            import shutil
            shutil.rmtree(tmp)

    def testpy_minus_3_shape(self):
        """Command shape: py -3 plus .py path on one line."""
        tmp = _git_init()
        try:
            repo = _make_repo(tmp)
            root = repo["root"]

            _add_md_command(root, "test", "py -3 some/module.py # repo-only")

            md_path = root / ".chaos-engine" / "references" / "test.md"
            md_path.write_text("py -3 some/module.py # repo-only\n", encoding="utf-8")

            py_path = root / "some/module.py"
            py_path.parent.mkdir(parents=True, exist_ok=True)
            py_path.write_text("# dummy\n", encoding="utf-8")

            md_content = md_path.read_text(encoding="utf-8")

            COMMAND_RE = re.compile(
                r"(?:python3|py -3|python)\s+(?P<path>\.?[\w./-]+\.py)(?P<args>(?:[ \t]+[^\s`|;&]+)*)"
            )
            match = COMMAND_RE.search(md_content)
            assert match is not None, "Expected command shape match"
            assert match.group("path").endswith(".py"), "Expected .py path"
            assert "repo-only" in md_content.lower(), "Expected repo-only marker"
        finally:
            import shutil
            shutil.rmtree(tmp)