"""Tests for issue 527: install.ps1 BOM stripping and empty-directory resolve."""

from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import tempfile
import unittest
import unittest.mock as mock
from pathlib import Path
from urllib.parse import unquote, urlparse

sys_path_insert = 0
try:
    sys_path_insert = [p for p in __import__("sys").path if "tests/scripts" in p][0]
except (IndexError, ValueError):
    pass
__import__("sys").path.insert(0, str(Path(__file__).resolve().parents[2]))

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from tests.scripts.test_chaos_engine_bootstrap import (
    Response,
    blob_tree_entry,
    clear_fixture_caches,
    pack_payload,
    source_payload,
)


ROOT = Path(__file__).resolve().parents[2]
BOOTSTRAP = ROOT / "bootstrap.py"
COMMIT_ONE = "1" * 40

OPENER_COMMITS = [(COMMIT_ONE, "one")]


def _load_bootstrap():
    specification = importlib.util.spec_from_file_location(
        "issue_527_bootstrap", BOOTSTRAP
    )
    if specification is None or specification.loader is None:
        raise RuntimeError("bootstrap test module could not be loaded")
    module = importlib.util.module_from_spec(specification)
    specification.loader.exec_module(module)
    return module


def _make_opener(commits):
    calls = []
    commit, marker = commits[0]
    payload = source_payload(marker)
    packs = pack_payload()
    tree_body = json.dumps(
        {
            "tree": [
                blob_tree_entry(f"chaos-engine/{relative}", content)
                for relative, content in payload.items()
            ]
            + [blob_tree_entry(path, content) for path, content in packs.items()],
            "truncated": False,
        }
    ).encode()
    commit_body = json.dumps({"sha": commit}).encode()

    def open_url(request, timeout=0):
        del timeout
        url = request.full_url if hasattr(request, "full_url") else str(request)
        calls.append(url)
        if "/commits/" in url:
            return Response(commit_body)
        if "/git/trees/" in url:
            return Response(tree_body)
        assert "raw.githubusercontent.com" == urlparse(url).netloc
        encoded_path = unquote(urlparse(url).path.split(f"/{commit}/", 1)[1])
        if not encoded_path.startswith("chaos-engine/"):
            return Response(packs[encoded_path])
        return Response(payload[encoded_path.removeprefix("chaos-engine/")])

    return open_url, calls


class BOMStripTest(unittest.TestCase):
    """Verify install.ps1 no longer starts with UTF-8 BOM."""

    def test_no_bom_prefix(self):
        ps1 = ROOT / "install.ps1"
        raw = ps1.read_bytes()
        self.assertNotEqual(raw[:3], bytes((239, 187, 191)), "install.ps1 must not start with EF BB BF")

    def test_first_line_starts_with_hash(self):
        ps1 = ROOT / "install.ps1"
        first_bytes = ps1.read_bytes()[:4]
        self.assertEqual(first_bytes, b"# In")


class EmptyDirectoryResolveTest(unittest.TestCase):
    """Empty .chaos-engine directory + OSError opener must raise, not defer."""

    def setUp(self):
        clear_fixture_caches()

    def test_empty_chaos_engine_dir_raises_on_resolve_failure(self):
        module = _load_bootstrap()
        with tempfile.TemporaryDirectory() as temporary:
            project = Path(temporary) / "project"
            project.mkdir()
            # Create an empty .chaos-engine directory (no install.py)
            ce_dir = project / ".chaos-engine"
            ce_dir.mkdir()

            # Opener raises OSError immediately — no prior successful install exists
            open_offline = mock.Mock(side_effect=OSError("offline"))
            with self.assertRaises(RuntimeError):
                module.install_latest(
                    project,
                    repository="ShaftHQ/SHAFT_ENGINE",
                    branch="main",
                    skip_tools=True,
                    opener=open_offline,
                )

    def test_existing_install_py_defers_on_resolve_failure(self):
        module = _load_bootstrap()
        with tempfile.TemporaryDirectory() as temporary:
            project = Path(temporary) / "project"
            project.mkdir()
            ce_dir = project / ".chaos-engine"
            ce_dir.mkdir()

            # First install succeeds, creating install.py in .chaos-engine/
            open_one, _ = _make_opener(OPENER_COMMITS)
            result = module.install_latest(
                project,
                repository="ShaftHQ/SHAFT_ENGINE",
                branch="main",
                skip_tools=True,
                opener=open_one,
            )
            self.assertEqual(COMMIT_ONE, result["commit"])

            # install.py should now exist as a file
            self.assertTrue((ce_dir / "install.py").is_file())

            # Offline failure should defer (upgrade-skipped)
            open_offline = mock.Mock(side_effect=OSError("offline"))
            deferred = module.install_latest(
                project,
                repository="ShaftHQ/SHAFT_ENGINE",
                branch="main",
                skip_tools=True,
                opener=open_offline,
            )
            self.assertEqual("upgrade-skipped", deferred["status"])


class IexBomTest(unittest.TestCase):
    """If pwsh is available, verify BOM causes iex to fail."""

    def test_byte_assertions(self):
        # Required assertion regardless of pwsh availability
        ps1 = ROOT / "install.ps1"
        raw = ps1.read_bytes()
        self.assertNotEqual(raw[:3], bytes((239, 187, 191)))

    def test_iex_bom_prefix_fails(self):
        pwsh = None
        for candidate in ("pwsh", "powershell"):
            found = subprocess.run(
                [candidate, "--version"],
                capture_output=True,
            )
            if found.returncode == 0:
                pwsh = candidate
                break

        if pwsh is None:
            self.skipTest("pwsh not available on PATH")

        ps1 = ROOT / "install.ps1"
        clean_content = ps1.read_text(encoding="utf-8")
        lines = clean_content.splitlines()
        snippet = "\n".join(lines[:51]) + "\nreturn\n"

        bom_snippet = "\ufeff" + snippet

        # Clean version should parse
        result_clean = subprocess.run(
            [pwsh, "-NoProfile", "-Command", snippet],
            capture_output=True,
            timeout=30,
        )
        self.assertEqual(result_clean.returncode, 0, f"Clean version failed: {result_clean.stderr.decode()}")

        # BOM-prefixed version should fail with Unexpected attribute
        result_bom = subprocess.run(
            [pwsh, "-NoProfile", "-Command", bom_snippet],
            capture_output=True,
            timeout=30,
        )
        self.assertNotEqual(result_bom.returncode, 0)
        stderr = result_bom.stderr.decode(errors="replace")
        self.assertIn("Unexpected attribute", stderr)


if __name__ == "__main__":
    unittest.main()
