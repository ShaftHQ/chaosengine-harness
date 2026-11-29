"""Issue 418: a decision names its speaker."""

from __future__ import annotations

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SKILLS = (
    ROOT / "skills" / "learn-from-external-harnesses" / "SKILL.md",
    ROOT / "skills" / "work-item" / "SKILL.md",
)


class Attribution418Test(unittest.TestCase):
    def test_both_skills_name_the_speaker(self) -> None:
        for path in SKILLS:
            text = path.read_text(encoding="utf-8")
            with self.subTest(path=path.name):
                self.assertIn(
                    "Every decision, number, or preference names its speaker.",
                    text,
                )
                self.assertIn(
                    "without a message id fails the check",
                    text,
                )
                self.assertIn(
                    "| Date (Africa/Cairo) | Decided by | Delegated by | Decision |",
                    text,
                )
                self.assertIn(
                    "Decided by the agent and Delegated by the owner with an id",
                    text,
                )


if __name__ == "__main__":
    unittest.main()
