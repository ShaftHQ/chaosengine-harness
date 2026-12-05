"""Issue 448: bootstrap.py is the bootstrap_parts bundle, not a second copy."""

from __future__ import annotations

import importlib.util
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from runtime.repo_layout import installer_entry  # noqa: E402
GENERATOR = ROOT / "scripts" / "ci" / "build_bootstrap.py"


def _load():
    spec = importlib.util.spec_from_file_location("issue_448_build_bootstrap", GENERATOR)
    if spec is None or spec.loader is None:
        raise RuntimeError("could not load build_bootstrap.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


builder = _load()


def test_committed_bootstrap_matches_part_bytes() -> None:
    before = (installer_entry(ROOT, "bootstrap.py")).read_bytes()
    completed = subprocess.run(
        [sys.executable, "-B", str(GENERATOR), "--check"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert completed.returncode == 0, completed.stderr
    assert (installer_entry(ROOT, "bootstrap.py")).read_bytes() == before
    assert before == builder.bundle_bytes()
    assert builder.MARKER.encode("utf-8") in before


def test_generator_rejects_a_hand_edit(tmp_path: Path, monkeypatch) -> None:
    parts = tmp_path / "bootstrap_parts"
    parts.mkdir()
    (parts / "00.py").write_text("#!/usr/bin/env python3\nprint(1)\n", encoding="utf-8")
    target = tmp_path / "bootstrap.py"
    monkeypatch.setattr(builder, "PARTS", parts)
    monkeypatch.setattr(builder, "TARGET", target)
    assert builder.main([]) == 0
    written = target.read_bytes()
    assert written == builder.bundle_bytes()
    assert b"print(1)\n" in written
    assert builder.MARKER.encode("utf-8") in written
    target.write_bytes(written + b"# edited\n")
    assert builder.main(["--check"]) == 1
    assert target.read_bytes() == written + b"# edited\n"


def test_git_ls_files_lists_no_pyc() -> None:
    listed = subprocess.check_output(["git", "ls-files", "*.pyc"], cwd=ROOT, text=True)
    assert listed == ""
