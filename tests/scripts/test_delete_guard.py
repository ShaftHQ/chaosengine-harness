"""Tests for #667: CE-owned self-cleanup recognition in delete_guard."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HARNESS = ROOT / "harness"
if str(HARNESS) not in sys.path:
    sys.path.insert(0, str(HARNESS))

from runtime import delete_guard  # noqa: E402
from runtime import worktree_overlay as wo  # noqa: E402


def _git(cwd: Path, *args: str) -> None:
    subprocess.run(
        [
            "git",
            "-C",
            str(cwd),
            "-c",
            "user.name=Test",
            "-c",
            "user.email=test@example.invalid",
            "-c",
            "commit.gpgsign=false",
            *args,
        ],
        check=True,
        capture_output=True,
    )


class DeleteGuardSelfCleanupTests(unittest.TestCase):
    def setUp(self) -> None:
        self._allow_patch = unittest.mock.patch.object(delete_guard, "DEFAULT_ALLOW", ())
        self._allow_patch.start()
        self.addCleanup(self._allow_patch.stop)
    def _seed(self, base: Path) -> tuple[Path, Path]:
        origin = base / "origin.git"
        primary = base / "repo"
        subprocess.run(["git", "init", "--bare", str(origin)], check=True, capture_output=True)
        subprocess.run(["git", "clone", str(origin), str(primary)], check=True, capture_output=True)
        _git(primary, "checkout", "-B", "main")
        (primary / "README.md").write_text("base\n", encoding="utf-8")
        _git(primary, "add", "README.md")
        _git(primary, "commit", "-m", "init")
        _git(primary, "push", "-u", "origin", "main")
        _git(primary, "remote", "set-head", "origin", "main")

        skill = primary / ".chaos-engine" / "skills" / "chaos-engine" / "SKILL.md"
        skill.parent.mkdir(parents=True)
        skill.write_text("# CE\n", encoding="utf-8")
        (primary / ".chaos-engine" / "VERSION").write_text("1.20261206.15\n", encoding="utf-8")
        (primary / ".grok" / "rules").mkdir(parents=True)
        (primary / ".grok" / "rules" / "companions.md").write_text("# companions\n", encoding="utf-8")
        (primary / ".claude" / "skills" / "chaos-engine").mkdir(parents=True)
        (primary / ".claude" / "skills" / "chaos-engine" / "SKILL.md").write_text("# claude\n", encoding="utf-8")
        (primary / ".agents" / "skills" / "chaos-engine").mkdir(parents=True)
        (primary / ".agents" / "skills" / "chaos-engine" / "SKILL.md").write_text("# agents\n", encoding="utf-8")

        wt = primary / ".chaos-engine-state" / "worktrees" / "epic-652"
        wt.parent.mkdir(parents=True)
        subprocess.run(
            ["git", "-C", str(primary), "worktree", "add", "-b", "epic-652", str(wt), "origin/main"],
            check=True,
            capture_output=True,
        )
        wo.materialize(primary, wt, transactional=True)
        return primary, wt

    def test_merged_session_worktree_with_unmodified_ce_files_allows_cleanup(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            primary, wt = self._seed(Path(raw))
            self.assertEqual("", delete_guard.block_reason("rm -rf .chaos-engine-state/worktrees/epic-652", primary, primary))
            self.assertEqual("", delete_guard.block_reason("rm -rf .chaos-engine-state/worktrees/epic-652/.grok", primary, primary))
            self.assertEqual("", delete_guard.block_reason(f"git worktree remove {wt}", primary, primary))

    def test_modified_adopted_file_or_unrecorded_file_stays_refused(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            primary, wt = self._seed(Path(raw))
            companions = wt / ".grok" / "rules" / "companions.md"
            companions.write_text("# edited by user\n", encoding="utf-8")

            reason1 = delete_guard.block_reason("rm -rf .chaos-engine-state/worktrees/epic-652", primary, primary)
            self.assertIn(".grok/rules/companions.md", reason1)
            reason2 = delete_guard.block_reason("rm -rf .chaos-engine-state/worktrees/epic-652/.grok", primary, primary)
            self.assertIn(".grok/rules/companions.md", reason2)
            reason_wt = delete_guard.block_reason(f"git worktree remove {wt}", primary, primary)
            self.assertIn(".grok/rules/companions.md", reason_wt)

            # Restore companions, add unrecorded notes.txt
            companions.write_text("# companions\n", encoding="utf-8")
            (wt / "notes.txt").write_text("user notes\n", encoding="utf-8")
            reason_notes = delete_guard.block_reason("rm -rf .chaos-engine-state/worktrees/epic-652", primary, primary)
            self.assertIn("notes.txt", reason_notes)

    def test_locked_or_unmerged_worktree_and_dirty_primary_stay_refused(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            primary, wt = self._seed(Path(raw))
            # Unmerged commit inside worktree -> refused
            (wt / "feature.txt").write_text("work\n", encoding="utf-8")
            _git(wt, "add", "feature.txt")
            _git(wt, "commit", "-m", "unmerged")
            reason_unmerged = delete_guard.block_reason("rm -rf .chaos-engine-state/worktrees/epic-652", primary, primary)
            self.assertTrue(reason_unmerged)

            # Reset back to origin/main, then lock worktree -> refused
            _git(wt, "reset", "--hard", "origin/main")
            git_dir = Path(
                subprocess.check_output(
                    ["git", "-C", str(wt), "rev-parse", "--path-format=absolute", "--git-dir"],
                    text=True,
                ).strip()
            )
            (git_dir / "locked").write_text("other session\n", encoding="utf-8")
            reason_locked = delete_guard.block_reason("rm -rf .chaos-engine-state/worktrees/epic-652", primary, primary)
            self.assertIn("locked", reason_locked)

            # Dirty primary checkout -> refused
            (primary / "dirty.txt").write_text("dirty\n", encoding="utf-8")
            self.assertTrue(delete_guard.block_reason(f"rm -rf {primary}", primary.parent, primary))


class OperationBoundaryFdRedirectionAndCliFlagTests(unittest.TestCase):
    def test_fd_redirections_and_cli_text_flags_in_relayed_delete_block(self) -> None:
        from rules.operation_boundary_pkg import parser, policy

        self.assertEqual(
            ["tool.py delete-check --code ABCD12 --command 'rm -rf foo' 2>&1"],
            parser._command_pieces("tool.py delete-check --code ABCD12 --command 'rm -rf foo' 2>&1"),
        )
        self.assertIsNone(
            policy.relayed_delete_block("tool.py delete-check --code ABCD12 --command 'rm -rf foo' 2>&1")
        )
        self.assertIsNone(
            policy.relayed_delete_block("python3 .chaos-engine/tool.py delete-check --code ABCD12 --command 'rm -rf foo' 1>&2")
        )
        self.assertIsNone(
            policy.relayed_delete_block('gh issue create --title "delete-check --code ABCD12" --body "notes"')
        )
        self.assertEqual(
            "relayed-delete-code",
            policy.relayed_delete_block("cleanup --delete-code ABCD12"),
        )
        self.assertEqual(
            "relayed-delete-code",
            policy.relayed_delete_block("tool.py delete-check --code ABCD12 --command 'rm -rf foo' 2>&1; cleanup --delete-code ABCD12"),
        )
        self.assertEqual(
            "relayed-delete-code",
            policy.relayed_delete_block('gh issue create --title "$(cleanup --delete-code ABCD12)"'),
        )


if __name__ == "__main__":
    unittest.main()
