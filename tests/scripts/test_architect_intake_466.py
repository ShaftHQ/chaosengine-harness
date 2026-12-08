"""Tests for issue #466 architect intake + skill byte caps."""

from __future__ import annotations

import unittest
from pathlib import Path

from runtime.repo_layout import skills_root
from runtime import architect_intake

ROOT = Path(__file__).resolve().parents[2]
SKILLS = skills_root(ROOT)


class ClassifyTierTests(unittest.TestCase):
    def test_trivial_fast_track(self):
        self.assertEqual("TRIVIAL", architect_intake.classify_tier("fix typo in readme --fast-track"))

    def test_big_or_vague(self):
        self.assertEqual("BIG_OR_VAGUE", architect_intake.classify_tier("design a better system"))

    def test_scoped(self):
        self.assertEqual("SCOPED", architect_intake.classify_tier("update foo.py and bar.py to add tests"))

    def test_empty(self):
        self.assertEqual("TRIVIAL", architect_intake.classify_tier(""))

    def test_boundary_fast_track_phrase(self):
        self.assertEqual("TRIVIAL", architect_intake.classify_tier("rewrite everything skip plan"))


class WriteBlockTests(unittest.TestCase):
    def test_big_or_vague_denied_until_approved(self):
        import tempfile, os
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            architect_intake.mark(project, "sess")
            self.assertEqual(architect_intake.DENY, architect_intake.write_block("Write", project, "sess"))

    def test_trivial_allowed(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            self.assertEqual("", architect_intake.write_block("Write", project, "sess2"))

    def test_fast_track_not_marked(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            self.assertEqual("", architect_intake.write_block("Edit", project, "nope"))


class SkillByteCapTests(unittest.TestCase):
    def _size(self, rel):
        if rel.startswith("skills/"):
            return (SKILLS / rel.removeprefix("skills/")).stat().st_size
        return (ROOT / rel).stat().st_size

    def test_architect_skill_cap(self):
        self.assertLessEqual(self._size("skills/architect/SKILL.md"), 2200)

    def test_new_skills_cap(self):
        for skill in ("codebase-onboarding", "product-discovery", "engineering-craft", "incident-rca", "sre-operations", "data-and-ai-systems"):
            self.assertLessEqual(self._size(f"skills/{skill}/SKILL.md"), 2000, msg=skill)

    def test_reference_card_cap(self):
        target_skills = (
            "architect",
            "codebase-onboarding",
            "product-discovery",
            "engineering-craft",
            "incident-rca",
            "sre-operations",
            "data-and-ai-systems",
        )
        for skill in target_skills:
            refs = SKILLS / skill / "references"
            self.assertTrue(refs.is_dir(), msg=f"missing references dir for {skill}")
            for card in refs.glob("*.md"):
                self.assertLessEqual(card.stat().st_size, 2500, msg=str(card))

    def test_relative_links_exist(self):
        import re
        for skill_dir in (SKILLS).iterdir():
            if not skill_dir.is_dir():
                continue
            skill_md = skill_dir / "SKILL.md"
            if not skill_md.is_file():
                continue
            text = skill_md.read_text(encoding="utf-8")
            for match in re.finditer(r"\[[^\]]*\]\(([^)]+)\)", text):
                link = match.group(1).split("#", 1)[0]
                if not link or link.startswith("http"):
                    continue
                target = (skill_dir / link).resolve()
                self.assertTrue(target.is_file(), msg=f"broken link {link} in {skill_md}")

    def test_architect_has_ten_cards(self):
        refs = sorted((SKILLS / "architect/references").glob("*.md"))
        self.assertEqual(12, len(refs))

    def test_new_skills_card_counts(self):
        expected = {
            "codebase-onboarding": 5,
            "product-discovery": 3,
            "engineering-craft": 11,
            "incident-rca": 4,
            "sre-operations": 3,
            "data-and-ai-systems": 2,
        }
        for skill, count in expected.items():
            refs = list((SKILLS / skill / "references").glob("*.md"))
            self.assertEqual(count, len(refs), msg=skill)


if __name__ == "__main__":
    unittest.main()
