"""Issue 411: the published record command names --root."""

from __future__ import annotations

import sys

import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
_HARNESS = ROOT / "harness"
if _HARNESS.is_dir() and str(_HARNESS) not in sys.path:
    sys.path.insert(0, str(_HARNESS))
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from runtime.repo_layout import execution_workflows_corpus, installer_entry, references_root, skills_root  # noqa: E402
COMMANDS = (
    references_root(ROOT) / "execution-workflows.md",
    ROOT / "docs/guides/local-agency.md",
    skills_root(ROOT) / "local-agency/SKILL.md",
)
ISSUE = "https://github.com/ShaftHQ/chaosengine-harness/issues/411"
PULL = "https://github.com/ShaftHQ/chaosengine-harness/pull/412"
OMISSION = "Omitting `--root` writes the receipt for the process cwd"


def load_installer():
    spec = importlib.util.spec_from_file_location(
        "chaos_engine_installer_receipt_root_411", installer_entry(ROOT, "install.py")
    )
    if spec is None or spec.loader is None:
        raise RuntimeError("install.py could not be loaded")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def rung_sites(line: str) -> list[int]:
    sites = []
    start = 0
    while True:
        at = line.find("--rung ", start)
        if at < 0:
            return sites
        sites.append(at)
        start = at + len("--rung ")


def each_rung_names_root(line: str) -> bool:
    sites = rung_sites(line)
    if not sites:
        return False
    for at in sites:
        window = line[max(0, at - 40):at]
        if "--root <worktree>" not in window:
            return False
    return True


class ReceiptRootLesson411Tests(unittest.TestCase):
    def test_published_record_commands_name_the_worktree(self):
        for path in COMMANDS:
            text = (
                execution_workflows_corpus(ROOT)
                if path.name == "execution-workflows.md"
                else path.read_text(encoding="utf-8")
            )
            hits = [line for line in text.splitlines() if "--rung " in line]
            sites = [at for line in hits for at in rung_sites(line)]
            with self.subTest(path=path.name):
                self.assertGreaterEqual(len(sites), 2)
                for line in hits:
                    self.assertTrue(each_rung_names_root(line), line)
                self.assertIn(OMISSION, text)

    def test_stripping_root_from_a_published_command_fails(self):
        text = execution_workflows_corpus(ROOT)
        published = next(line for line in text.splitlines() if "--rung paid" in line)
        self.assertTrue(each_rung_names_root(published))
        stripped = published.replace("--root <worktree> ", "", 1)
        self.assertFalse(each_rung_names_root(stripped))
        self.assertFalse(each_rung_names_root("no rung flag here"))


if __name__ == "__main__":
    unittest.main()
