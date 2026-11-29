"""Issue 417: a lessons REQ names a use case before it is filed."""

from __future__ import annotations

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LESSONS = ROOT / "skills" / "learn-from-external-harnesses" / "SKILL.md"
WORK_ITEM = ROOT / "skills" / "work-item" / "SKILL.md"


class FilingGate417Test(unittest.TestCase):
    def test_lessons_skill_states_the_filing_gate(self) -> None:
        text = LESSONS.read_text(encoding="utf-8")
        self.assertIn(
            "Each REQ carries `use-case:` naming an incident, a current job, or an owner ask.",
            text,
        )
        self.assertIn("reopen-trigger:", text)
        self.assertIn("Only **improve-existing** or **new** verdicts become tickets.", text)
        self.assertIn("**already-have** and **reject** never do.", text)
        self.assertIn("planned count recorded on the spec is 0", text)
        self.assertNotIn("file every candidate REQ", text)

    def test_work_item_points_at_the_same_gate(self) -> None:
        text = WORK_ITEM.read_text(encoding="utf-8")
        self.assertIn("`use-case:`", text)
        self.assertIn("reopen-trigger:", text)
        self.assertIn("already-have and reject never do", text)


if __name__ == "__main__":
    unittest.main()
