"""Issue 411: the published record command names --root."""

from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
COMMANDS = (
    ROOT / "references/delegation.md",
    ROOT / "guides/local-agency.md",
    ROOT / "skills/local-agency/SKILL.md",
)
NOTE = ROOT / "references/details/ce-lessons-2026-11-28/receipt-root.md"
ISSUE = "https://github.com/ShaftHQ/chaosengine-harness/issues/411"
PULL = "https://github.com/ShaftHQ/chaosengine-harness/pull/412"
OMISSION = "Omitting `--root` writes the receipt for the process cwd"


def load_installer():
    spec = importlib.util.spec_from_file_location(
        "chaos_engine_installer_receipt_root_411", ROOT / "install.py"
    )
    if spec is None or spec.loader is None:
        raise RuntimeError("install.py could not be loaded")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def record_line(text: str) -> str:
    for line in text.splitlines():
        if "delegation_gate.py record" in line:
            return line
    return ""


class ReceiptRootLesson411Tests(unittest.TestCase):
    def test_published_record_commands_name_the_worktree(self):
        for path in COMMANDS:
            line = record_line(path.read_text(encoding="utf-8"))
            with self.subTest(path=path.name):
                self.assertIn("--root <worktree>", line)
                self.assertLess(line.index("--root"), line.index("--rung"))
                self.assertIn(OMISSION, path.read_text(encoding="utf-8"))

    def test_a_command_without_root_is_not_accepted(self):
        stale = (
            "delegation_gate.py record --rung free --free selected "
            "--effort high --brief <brief-path>"
        )
        self.assertNotIn("--root", stale)
        self.assertEqual("", record_line("no record command here"))

    def test_lesson_note_is_origin_only_and_cites_the_issue(self):
        installer = load_installer()
        text = NOTE.read_text(encoding="utf-8")
        relative = NOTE.relative_to(ROOT)
        self.assertIn(ISSUE, text)
        self.assertIn(PULL, text)
        self.assertIn("## Outcome changed", text)
        self.assertTrue(installer.is_origin_only(relative))
        payload = {
            path.relative_to(ROOT).as_posix() for path in installer.source_files(ROOT)
        }
        self.assertNotIn(relative.as_posix(), payload)


if __name__ == "__main__":
    unittest.main()
