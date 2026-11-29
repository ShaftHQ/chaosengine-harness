"""Round 1: one contradictory intake clause is gone; exit 0 is not completion."""

from __future__ import annotations

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LEARN = ROOT / "skills" / "learn-from-external-harnesses" / "SKILL.md"
FOLLOW = ROOT / "references" / "orchestrator-follow-through.md"

CLAUSE = (
    "The trigger stays an external repository, skill set, or agent harness, "
    "and also those inputs."
)
HEADLESS = (
    "A headless process that exits 0 is not done until the commit named "
    "by the brief is on the branch."
)


class RetroRound1Test(unittest.TestCase):
    def test_contradictory_trigger_clause_is_gone(self) -> None:
        text = LEARN.read_text(encoding="utf-8")
        self.assertNotIn(CLAUSE, text)
        self.assertIn(
            "external repository, skill set, or agent harness",
            text.split("---", 2)[1],
        )
        self.assertLess(len(text.splitlines()), 150)

    def test_headless_exit_is_not_completion(self) -> None:
        text = FOLLOW.read_text(encoding="utf-8")
        self.assertEqual(1, text.count(HEADLESS))
        cadence = text.split("## Cadence and inspection", 1)[1].split("## ", 1)[0]
        self.assertIn(HEADLESS, cadence)
