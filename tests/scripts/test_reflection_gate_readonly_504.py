"""Issue 504/508: verify _skip_git_global_options fix, branch flags, guard_parts/02.py condition, and reflection gate."""

from __future__ import annotations

import importlib.util
import json
import os
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
from runtime.repo_layout import hooks_root, runtime_root  # noqa: E402
GUARD_PATH = hooks_root(ROOT) / "guard.py"
REFLECTION_PATH = hooks_root(ROOT) / "reflection.py"


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class TestReflectionGateReadonly504(unittest.TestCase):
    def setUp(self) -> None:
        self._saved_tmpdir = os.environ.get("TMPDIR")
        self.ledger_root = Path("/tmp") / "ce-504-ledger" / self.id().replace(".", "_")
        shutil.rmtree(self.ledger_root, ignore_errors=True)
        self.ledger_root.mkdir(parents=True)
        os.environ["TMPDIR"] = str(self.ledger_root)
        tempfile.tempdir = None
        self.guard = _load("guard_504", GUARD_PATH)
        self.reflection = _load("reflection_504", REFLECTION_PATH)
        self.guard.reflection = self.reflection
        self.sid = f"test-504-{os.getpid()}"
        self.td = tempfile.TemporaryDirectory()

    def tearDown(self) -> None:
        self.td.cleanup()
        try:
            self.reflection.ledger_path(self.sid).unlink(missing_ok=True)
        except Exception:
            pass
        shutil.rmtree(self.ledger_root, ignore_errors=True)
        if self._saved_tmpdir is not None:
            os.environ["TMPDIR"] = self._saved_tmpdir
        else:
            os.environ.pop("TMPDIR", None)
        tempfile.tempdir = None

    def _trigger_third_fix(self) -> None:
        for target in ("t1", "t2", "t3"):
            self.reflection.record_failure(
                self.sid, phase="tool-outcome", target=target,
                failure_class="tool-failure", attempted=True,
            )
        self.assertIsNotNone(self.reflection.pending_checkpoint(self.sid))

    # ── read_only_diagnostic_command ──────────────────────────────────

    def test_read_only_git_log(self) -> None:
        self.assertTrue(self.guard.read_only_diagnostic_command("git -C /tmp/repo log -n 5"))

    def test_read_only_git_status(self) -> None:
        self.assertTrue(self.guard.read_only_diagnostic_command("git status"))

    def test_read_only_git_cat_file(self) -> None:
        self.assertTrue(self.guard.read_only_diagnostic_command("git cat-file -e HEAD:README.md"))

    def test_read_only_git_merge_base(self) -> None:
        self.assertTrue(
            self.guard.read_only_diagnostic_command("git merge-base --is-ancestor origin/main HEAD")
        )

    def test_read_only_chained_fetch_rev_parse_merge_base(self) -> None:
        cmd = "git fetch origin main && git rev-parse origin/main && git merge-base --is-ancestor origin/main HEAD"
        self.assertTrue(self.guard.read_only_diagnostic_command(cmd))

    def test_read_only_git_log_grep(self) -> None:
        self.assertTrue(
            self.guard.read_only_diagnostic_command("git log --grep='rm cp fix' -n 1")
        )

    # ── branch flags ──────────────────────────────────────────────────

    def test_branch_delete_is_not_read_only(self) -> None:
        self.assertFalse(self.guard.read_only_diagnostic_command("git branch -D feat"))

    def test_branch_show_current_is_read_only(self) -> None:
        self.assertTrue(self.guard.read_only_diagnostic_command("git branch --show-current"))

    # ── mutation_command ──────────────────────────────────────────────

    def test_mutation_git_commit(self) -> None:
        self.assertTrue(self.guard.mutation_command("git commit -m fix"))

    def test_read_only_commands_are_not_mutation(self) -> None:
        for cmd in (
            "git -C /tmp/repo log -n 5",
            "git status",
            "git cat-file -e HEAD:README.md",
        ):
            self.assertFalse(self.guard.mutation_command(cmd))

    # ── _command_guard_state ─────────────────────────────────────────

    def test_guard_state_read_only_returns_empty_reason(self) -> None:
        self._trigger_third_fix()
        for cmd in (
            "git -C /tmp/repo log -n 5",
            "git status",
            "git cat-file -e HEAD:README.md",
            "git merge-base --is-ancestor origin/main HEAD",
            "git fetch origin main && git rev-parse origin/main && git merge-base --is-ancestor origin/main HEAD",
            "git log --grep='rm cp fix' -n 1",
        ):
            event = {"cwd": self.td.name}
            receipt, mutation, reason = self.guard._command_guard_state(
                event, "PreToolUse", (cmd,), "Bash", {}, "", "", self.sid
            )
            self.assertEqual("", reason, f"Expected empty reason for: {cmd}")

    def test_guard_state_mutation_returns_reflection_required(self) -> None:
        self._trigger_third_fix()
        event = {"cwd": self.td.name}
        receipt, mutation, reason = self.guard._command_guard_state(
            event, "PreToolUse", ("git commit -m fix",), "Bash", {}, "", "", self.sid
        )
        self.assertIn("Reflection required", reason)

    # ── _record_failed_result ────────────────────────────────────────

    def test_record_failed_result_marks_attempted_false_on_read_only(self) -> None:
        response = {"exit_code": 1, "stderr": "network error"}
        event = {
            "hook_event_name": "PostToolUseFailure",
            "tool_name": "Bash",
            "session_id": self.sid,
            "tool_use_id": "obs-1",
            "tool_input": {"command": "git fetch origin main"},
            "tool_response": response,
        }
        buffer = StringIO()
        with redirect_stdout(buffer):
            result = self.guard._record_failed_result(
                event, "PostToolUseFailure", ("git fetch origin main",), "Bash", self.sid
            )
        entries_list = self.reflection.entries(self.sid)
        latest = entries_list[-1]
        self.assertFalse(latest.get("attempted"))

    # ── reflection record_failure + pending_checkpoint ────────────────

    def test_three_failures_trigger_checkpoint_third_fix(self) -> None:
        for i, target in enumerate(["t1", "t2", "t3"], 1):
            self.reflection.record_failure(
                self.sid,
                phase="tool-outcome",
                target=target,
                failure_class="tool-failure",
                attempted=True,
            )
        checkpoint = self.reflection.pending_checkpoint(self.sid)
        self.assertIsNotNone(checkpoint)
        self.assertEqual(checkpoint["trigger"], "third-fix")

    # ── ChaosEngine authorship blocking (issue 521/524) ──────────────

    def test_chaosengine_name_blocked_when_origin_unset(self) -> None:
        """ChaosEngine authorship must fail when origin URL is empty."""
        mod = _load("commit_identity_524", runtime_root(ROOT) / "commit_identity.py")
        failures = mod.pre_commit_identity_failures(
            name="ChaosEngine",
            email="chaosengine@mail.grokbot.com",
            remote_url="",
        )
        self.assertEqual(len(failures), 1)
        self.assertIn("unset", failures[0])
        self.assertIn("ChaosEngine authorship blocked", failures[0])

    def test_chaosengine_name_blocked_when_origin_unrecognized(self) -> None:
        """ChaosEngine authorship must fail for an unknown origin."""
        mod = _load("commit_identity_524", runtime_root(ROOT) / "commit_identity.py")
        failures = mod.pre_commit_identity_failures(
            name="ChaosEngine",
            email="chaosengine@mail.grokbot.com",
            remote_url="https://github.com/other/repo.git",
        )
        self.assertEqual(len(failures), 1)
        self.assertIn("ChaosEngine authorship blocked", failures[0])

    def test_non_chaosengine_identity_allowed_when_origin_unset(self) -> None:
        """Non-ChaosEngine identities must be allowed when origin is unset."""
        mod = _load("commit_identity_524", runtime_root(ROOT) / "commit_identity.py")
        failures = mod.pre_commit_identity_failures(
            name="Developer",
            email="dev@example.com",
            remote_url="",
        )
        self.assertEqual(failures, [])


if __name__ == "__main__":
    unittest.main()
