"""VERSION and bootstrap _EMBEDDED_VERSION match derive_commit_version at HEAD."""

from __future__ import annotations

import importlib.util
import os
import subprocess
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / "scripts/ci/ce_version.py"


def _load():
    spec = importlib.util.spec_from_file_location("ce_version", MOD)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


class VersionSync354Test(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.mod = _load()

    def test_version_and_embedded_match_derived_head(self) -> None:
        # A pull-request checkout is a merge commit. First-parent history is the
        # base branch. The version belongs to the commit that wrote VERSION.
        commit = subprocess.run(
            ["git", "-C", str(ROOT), "rev-list", "-n", "1", "HEAD", "--", "VERSION"],
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
        derived = self.mod.derive_commit_version(ROOT, ref=commit)
        version = self.mod.read_version(ROOT / "VERSION")
        embedded = self.mod.embedded_version(ROOT)
        self.assertEqual(derived, version)
        self.assertEqual(derived, embedded)

    def test_release_labels_follow_the_payload_pin_not_head(self) -> None:
        """Doctor, banner, and receipt use VERSION even when derive(HEAD) differs."""
        install = _load_sibling("ce_version_sync_install", ROOT / "install.py")
        bootstrap = _load_sibling("ce_version_sync_bootstrap", ROOT / "bootstrap.py")
        payload = self.mod.read_version(ROOT / "VERSION")
        derived_head = self.mod.derive_commit_version(ROOT)
        self.assertEqual(payload, install.resolved_source_version(ROOT))
        self.assertEqual(payload, install.source_intended_version(ROOT))
        self.assertEqual(payload, install.overlay_release_version(ROOT))
        report = install.format_health_report(
            {"kind": "doctor", "status": "healthy", "commit": "a" * 40}
        )
        self.assertIn(f"release: {payload}", report)
        self.assertEqual(payload, bootstrap.startup_commit_version())
        self.assertEqual(payload, bootstrap.product_version())
        if derived_head == payload:
            return
        with mock.patch.dict(os.environ, {"CHAOS_ENGINE_DERIVED_VERSION": derived_head}):
            self.assertEqual(payload, install.source_version(ROOT))
            self.assertEqual(payload, install.resolved_source_version(ROOT))
            self.assertEqual(payload, bootstrap.product_version())
            banner = "\n".join(bootstrap.brand_lines(width=80, color=False, unicode=False))
        self.assertIn(payload, banner)
        self.assertNotIn(derived_head, banner)


def _load_sibling(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec is not None and spec.loader is not None
    spec.loader.exec_module(module)
    return module


if __name__ == "__main__":
    unittest.main()
