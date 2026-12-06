#!/usr/bin/env python3
"""Tests for #634 W1: lowest-tier writer/fixer routing helpers."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
from runtime.repo_layout import ensure_import_path, runtime_root  # noqa: E402

ensure_import_path(ROOT)
sys.path.insert(0, str(runtime_root(ROOT)))

import model_routing as mr  # noqa: E402


class TestChooseWriterTier(unittest.TestCase):
    def test_defaults_low(self):
        self.assertEqual(
            mr.choose_writer_tier(),
            {"tier": "low", "reason": "initial-low"},
        )

    def test_first_failure_escalates_medium(self):
        self.assertEqual(
            mr.choose_writer_tier(1),
            {"tier": "medium", "reason": "escalated-after-fail"},
        )

    def test_second_failure_escalates_high(self):
        for attempts in (2, 3, 99):
            self.assertEqual(
                mr.choose_writer_tier(attempts),
                {"tier": "high", "reason": "escalated-after-fail"},
            )

    def test_complex_scope_is_high(self):
        self.assertEqual(
            mr.choose_writer_tier(complex_scope=True),
            {"tier": "high", "reason": "complex-scope"},
        )

    def test_complex_scope_beats_a_single_retry(self):
        self.assertEqual(
            mr.choose_writer_tier(1, complex_scope=True),
            {"tier": "high", "reason": "complex-scope"},
        )

    def test_multi_file_coordination_escalates_medium(self):
        self.assertEqual(
            mr.choose_writer_tier(multi_file=True),
            {"tier": "medium", "reason": "complex-scope"},
        )

    def test_ladder_is_low_medium_high(self):
        self.assertEqual(mr.WRITER_TIER_LADDER, ("low", "medium", "high"))
        self.assertNotIn("xhigh", mr.WRITER_TIER_LADDER)

    def test_reasons_are_the_documented_set(self):
        self.assertEqual(
            set(mr.WRITER_TIER_REASONS),
            {"initial-low", "escalated-after-fail", "complex-scope"},
        )

    def test_choices_stay_inside_ladder_and_reason_set(self):
        cases = (
            {},
            {"failed_attempts": 1},
            {"failed_attempts": 2},
            {"complex_scope": True},
            {"multi_file": True},
            {"failed_attempts": 1, "multi_file": True},
        )
        for kwargs in cases:
            choice = mr.choose_writer_tier(**kwargs)
            self.assertIn(choice["tier"], mr.WRITER_TIER_LADDER)
            self.assertIn(choice["reason"], mr.WRITER_TIER_REASONS)

    def test_invalid_attempt_count_raises(self):
        for bad in (-1, True, "2"):
            with self.assertRaises(ValueError):
                mr.choose_writer_tier(bad)


class TestRolesDocumentation(unittest.TestCase):
    def test_roles_document_writer_lowest_tier_and_reviewer_ceiling(self):
        text = (ROOT / "harness" / "references" / "roles.md").read_text(encoding="utf-8")
        self.assertIn("Writer and fixer subagents", text)
        self.assertIn("lowest viable intelligence tier", text)
        for token in mr.WRITER_TIER_REASONS:
            self.assertIn(token, text)
        self.assertIn("never `xhigh`", text)


if __name__ == "__main__":
    unittest.main()
