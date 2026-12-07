"""Tests for #667 Wave 1: worktree_overlay adopted-paths.json manifest and unadopt."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HARNESS = ROOT / "harness"
if str(HARNESS) not in sys.path:
    sys.path.insert(0, str(HARNESS))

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


class WorktreeOverlayUnadoptTests(unittest.TestCase):
    def _seed_primary_and_worktree(self, base: Path) -> tuple[Path, Path]:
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

        # Seed primary CE overlay + adopted host files
        skill = primary / ".chaos-engine" / "skills" / "chaos-engine" / "SKILL.md"
        skill.parent.mkdir(parents=True)
        skill.write_text("# CE\n", encoding="utf-8")
        (primary / ".chaos-engine" / "VERSION").write_text("1.20261206.15\n", encoding="utf-8")
        grok_dir = primary / ".grok" / "rules"
        grok_dir.mkdir(parents=True)
        (grok_dir / "companions.md").write_text("# companions\n", encoding="utf-8")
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
        return primary, wt

    def test_materialize_records_adopted_paths_and_unadopt_cleans_unmodified(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            primary, wt = self._seed_primary_and_worktree(Path(raw))
            wo.materialize(primary, wt, transactional=True)

            manifest_path = wt / ".chaos-engine-state" / "adopted-paths.json"
            self.assertTrue(manifest_path.is_file())
            data = json.loads(manifest_path.read_text(encoding="utf-8"))
            files = data["files"]
            self.assertIn(".grok/rules/companions.md", files)
            self.assertIn(".claude/skills/chaos-engine/SKILL.md", files)
            self.assertIn(".agents/skills/chaos-engine/SKILL.md", files)
            expected_sha = hashlib.sha256((wt / ".grok/rules/companions.md").read_bytes()).hexdigest()
            self.assertEqual(expected_sha, files[".grok/rules/companions.md"])

            removed = wo.unadopt(wt, primary=primary)
            self.assertIn(".grok/rules/companions.md", removed)
            self.assertFalse((wt / ".grok/rules/companions.md").exists())
            self.assertFalse(manifest_path.exists())

    def test_unadopt_refuses_fail_closed_on_user_edit_or_extra_file(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            primary, wt = self._seed_primary_and_worktree(Path(raw))
            wo.materialize(primary, wt, transactional=True)

            companions = wt / ".grok" / "rules" / "companions.md"
            companions.write_text("# user edited\n", encoding="utf-8")
            with self.assertRaises(wo.OverlayLocalEditError) as ctx:
                wo.unadopt(wt, primary=primary)
            self.assertIn(".grok/rules/companions.md", str(ctx.exception))
            self.assertTrue(companions.is_file())

            # Restore companions, place unrecorded untracked file in adopted dir
            companions.write_text("# companions\n", encoding="utf-8")
            extra = wt / ".grok" / "notes.txt"
            extra.write_text("user notes\n", encoding="utf-8")
            with self.assertRaises(wo.OverlayLocalEditError) as ctx2:
                wo.unadopt(wt, primary=primary)
            self.assertIn(".grok/notes.txt", str(ctx2.exception))
            self.assertTrue(extra.is_file())
            self.assertTrue(companions.is_file())

    def test_unadopt_cli_returns_nonzero_on_modified_file(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            primary, wt = self._seed_primary_and_worktree(Path(raw))
            wo.materialize(primary, wt, transactional=True)
            (wt / ".grok" / "rules" / "companions.md").write_text("# modified\n", encoding="utf-8")
            self.assertEqual(2, wo.main(["unadopt", "--session", str(wt), "--primary", str(primary)]))
            (wt / ".grok" / "rules" / "companions.md").write_text("# companions\n", encoding="utf-8")
            self.assertEqual(0, wo.main(["unadopt", "--session", str(wt), "--primary", str(primary)]))


if __name__ == "__main__":
    unittest.main()
