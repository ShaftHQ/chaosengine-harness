"""Unit tests for runtime.repo_layout dual-layout helpers."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from runtime.repo_layout import (  # noqa: E402
    evals_experiments_root,
    harness_root,
    installer_root,
    manifest_path,
)


class RepoLayoutHelpersTest(unittest.TestCase):
    def test_legacy_flat_checkout(self):
        with tempfile.TemporaryDirectory() as temporary:
            repo = Path(temporary)
            (repo / "identity.md").write_text("x\n", encoding="utf-8")
            (repo / "install.py").write_text("x\n", encoding="utf-8")
            (repo / "always-loaded-budget.json").write_text("{}\n", encoding="utf-8")
            (repo / "experiments").mkdir()
            self.assertEqual(harness_root(repo), repo)
            self.assertEqual(installer_root(repo), repo)
            self.assertEqual(manifest_path(repo, "always-loaded-budget.json"), repo / "always-loaded-budget.json")
            self.assertEqual(evals_experiments_root(repo), repo / "experiments")

    def test_new_harness_and_installer_layout(self):
        with tempfile.TemporaryDirectory() as temporary:
            repo = Path(temporary)
            harness = repo / "harness"
            installer = repo / "installer"
            manifests = harness / "manifests"
            harness.mkdir()
            installer.mkdir()
            manifests.mkdir()
            (harness / "identity.md").write_text("x\n", encoding="utf-8")
            (installer / "install.py").write_text("x\n", encoding="utf-8")
            (manifests / "always-loaded-budget.json").write_text("{}\n", encoding="utf-8")
            (repo / "evals" / "experiments").mkdir(parents=True)
            (repo / "experiments").mkdir()
            self.assertEqual(harness_root(repo), harness)
            self.assertEqual(installer_root(repo), installer)
            self.assertEqual(
                manifest_path(repo, "always-loaded-budget.json"),
                manifests / "always-loaded-budget.json",
            )
            self.assertEqual(evals_experiments_root(repo), repo / "evals" / "experiments")


if __name__ == "__main__":
    unittest.main()
