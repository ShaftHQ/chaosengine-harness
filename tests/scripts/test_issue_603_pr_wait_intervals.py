"""Offline contract for PR wait intervals (issue 603). No network."""

from __future__ import annotations

import importlib.util
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _load():
    spec = importlib.util.spec_from_file_location(
        "watch_pr_checks_603",
        ROOT / "scripts" / "agents" / "watch_pr_checks.py",
    )
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


WPC = _load()


class WaitPolicyTests(unittest.TestCase):
    def test_event_wake_sleeps_zero(self):
        seconds, mode = WPC.wait_policy(
            phase="in_progress", adaptive=True, static_interval=30, wake_ready=True,
        )
        self.assertEqual(0, seconds)
        self.assertEqual("event-wake", mode)

    def test_adaptive_bounds_respect_floor(self):
        running, mode = WPC.wait_policy(
            phase="in_progress", adaptive=True, static_interval=30, wake_ready=False,
        )
        queued, _ = WPC.wait_policy(
            phase="queued", adaptive=True, static_interval=30, wake_ready=False,
        )
        idle, _ = WPC.wait_policy(
            phase="idle", adaptive=True, static_interval=5, wake_ready=False,
        )
        self.assertEqual("adaptive", mode)
        self.assertEqual(15, running)
        self.assertEqual(30, queued)
        self.assertEqual(60, idle)
        self.assertGreaterEqual(running, WPC.RATE_LIMIT_FLOOR_SECONDS)
        self.assertLess(running, WPC.STATIC_DEFAULT_SECONDS)

    def test_static_floor_blocks_sub_15(self):
        seconds, mode = WPC.wait_policy(
            phase="in_progress", adaptive=False, static_interval=5, wake_ready=False,
        )
        self.assertEqual("static", mode)
        self.assertEqual(WPC.RATE_LIMIT_FLOOR_SECONDS, seconds)
        self.assertGreaterEqual(seconds, 15)

    def test_phase_from_buckets(self):
        self.assertEqual(
            "queued",
            WPC.check_phase([{"state": "QUEUED", "bucket": "queued"}]),
        )
        self.assertEqual(
            "in_progress",
            WPC.check_phase([{"state": "IN_PROGRESS", "bucket": "pending"}]),
        )
        self.assertEqual(
            "idle",
            WPC.check_phase([{"state": "SUCCESS", "bucket": "pass"}]),
        )

    def test_wake_file_token_offline(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "wake"
            self.assertIsNone(WPC.wake_file_token(path))
            path.write_text("pending\n", encoding="utf-8")
            first = WPC.wake_file_token(path)
            path.write_text("failure\n", encoding="utf-8")
            second = WPC.wake_file_token(path)
            self.assertNotEqual(first, second)

    def test_llm_poll_forbidden_in_economy_doc(self):
        text = (
            ROOT / "harness" / "references" / "workflows" / "09-ci-status-economy.md"
        ).read_text(encoding="utf-8")
        self.assertIn("never by LLM poll", text)
        self.assertIn("--wake-file", text)
        self.assertIn("--adaptive", text)
        self.assertIn("15s", text)
        skill = (ROOT / "harness" / "skills" / "ci-cd" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("--wake-file", skill)
        self.assertIn("must not poll CI", skill)

    def test_main_adaptive_in_progress_sleeps_15(self):
        slept: list[int] = []

        def fake_run(cmd, **_kwargs):
            if cmd[:3] == ["gh", "pr", "view"] and "headRefOid" in cmd:
                return mock.MagicMock(
                    returncode=0, stdout='{"headRefOid": "abc"}', stderr="",
                )
            if cmd[:3] == ["gh", "pr", "checks"]:
                return mock.MagicMock(
                    returncode=0,
                    stdout='[{"name": "ci", "state": "IN_PROGRESS", "bucket": "pending"}]',
                    stderr="",
                )
            return mock.MagicMock(returncode=1, stdout="", stderr="x")

        with mock.patch.object(WPC.subprocess, "run", side_effect=fake_run):
            code = WPC.main(
                ["--pr", "1", "--adaptive"],
                _sleep=slept.append,
                _max_polls=1,
            )
        self.assertEqual(1, code)
        self.assertEqual([15], slept)


if __name__ == "__main__":
    sys.exit(unittest.main())
