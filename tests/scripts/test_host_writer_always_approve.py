"""Headless host writers start with always-approve and ask the orchestrator.

The launch, stall, and byte-budget rules live once, in the chaos-engine skill.
A second copy, or a missing copy, fails this test.
"""

from __future__ import annotations

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

SKILL = "skills/chaos-engine/SKILL.md"
OTHER_LAUNCH_FILES = (
    "references/parallel-streams.md",
    "references/delegation.md",
    "references/delegate-card.md",
    "skills/local-agency/SKILL.md",
    "guides/local-agency.md",
)
ONCE = (
    "Host writer launch:",
    "Do not set --max-turns",
    "--always-approve",
    "consultation note",
    "hit a byte cap",
    "keep the file lean and the instructions clear",
    "A monitor names the processes it watches when it starts",
    "no product-file change",
    "delegate-log progress",
)
NOT_REPEATED = (
    "--always-approve",
    "consultation note",
    "Do not set --max-turns",
    "hit a byte cap",
    "no product-file change",
    "delegate-log progress",
    "A monitor names the processes",
)


class HostWriterLaunchTest(unittest.TestCase):
    def test_launch_rules_live_once_in_the_chaos_engine_skill(self) -> None:
        skill = (ROOT / SKILL).read_text(encoding="utf-8")
        for phrase in ONCE:
            self.assertEqual(1, skill.count(phrase), phrase)
        for relative in OTHER_LAUNCH_FILES:
            text = (ROOT / relative).read_text(encoding="utf-8")
            for phrase in NOT_REPEATED:
                self.assertNotIn(phrase, text, f"{relative} repeats {phrase}")


if __name__ == "__main__":
    unittest.main()
