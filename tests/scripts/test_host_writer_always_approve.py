"""Headless host writers start with always-approve and ask the orchestrator."""

from __future__ import annotations

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

LAUNCH_FILES = (
    "skills/chaos-engine/SKILL.md",
    "references/parallel-streams.md",
    "references/delegation.md",
    "references/delegate-card.md",
    "skills/local-agency/SKILL.md",
    "guides/local-agency.md",
)


class HostWriterLaunchTest(unittest.TestCase):
    def test_every_launch_site_requires_always_approve_and_consultation(self) -> None:
        for relative in LAUNCH_FILES:
            text = (ROOT / relative).read_text(encoding="utf-8")
            with self.subTest(path=relative):
                self.assertIn("--always-approve", text)
                self.assertIn("consultation note", text)


if __name__ == "__main__":
    unittest.main()
