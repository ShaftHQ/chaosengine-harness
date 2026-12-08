"""#237 benign mv and computed heads, and #235 Stop background-task report."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import textwrap
import time
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
from runtime.repo_layout import execution_workflows_corpus, hooks_root, references_root, runtime_root  # noqa: E402
HOOK = hooks_root(ROOT) / "guard.py"


def _git(repo: Path, *args: str) -> None:
    subprocess.run(  # nosec B603
        [
            "git", "-C", str(repo),
            "-c", "user.name=t",
            "-c", "user.email=t@example.invalid",
            "-c", "commit.gpgsign=false",
            *args,
        ],
        check=True,
        capture_output=True,
        text=True,
    )


def _init_repo(repo: Path) -> None:
    repo.mkdir(parents=True)
    _git(repo, "init", "-q", "-b", "main")
    (repo / "keep.txt").write_text("keep", encoding="utf-8")
    _git(repo, "add", "keep.txt")
    _git(repo, "commit", "-qm", "init")


class BenignMvAndComputedHeadTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.repo = Path(self.temp.name) / "repo"
        _init_repo(self.repo)
        spec_root = ROOT
        import importlib.util

        spec = importlib.util.spec_from_file_location("ce_delete_guard_237", runtime_root(ROOT) / "delete_guard.py")
        self.guard = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.guard)
        self.allow = mock.patch.object(self.guard, "DEFAULT_ALLOW", ())
        self.allow.start()

    def tearDown(self):
        self.allow.stop()
        self.temp.cleanup()

    def reason(self, command: str) -> str:
        return self.guard.block_reason(command, self.repo, self.repo)

    def test_in_repo_mv_of_untracked_tree_is_allowed(self):
        tree = self.repo / "allure-results"
        tree.mkdir()
        for index in range(44):
            (tree / f"file-{index}.txt").write_text("x", encoding="utf-8")
        reason = self.reason('mv allure-results "target/allure-prev-x"')
        self.assertEqual("", reason)

    def test_mv_outside_repo_or_onto_existing_file_is_refused(self):
        (self.repo / "a").write_text("a", encoding="utf-8")
        existing = self.repo / "existing_untracked_file"
        existing.write_text("old", encoding="utf-8")
        outside = self.reason('mv a "/tmp/outside-repo"')
        self.assertIn("untracked", outside)
        self.assertIn("matched `", outside)
        overwrite = self.reason("mv a existing_untracked_file")
        self.assertIn("untracked", overwrite)
        self.assertIn("matched `", overwrite)

    def test_computed_head_without_delete_verb_is_allowed(self):
        command = textwrap.dedent(
            """\
            cat <<'EOF'
            suite
            EOF
            sed -e 's/a/b/' pom.xml
            mvn -q test
            nohup bash -c 'echo hi' &
            "$MVN_BIN" test
            """
        )
        self.assertEqual("", self.reason(command))

    def test_rm_and_variable_rm_stay_refused_and_name_the_span(self):
        (self.repo / "dir").mkdir()
        (self.repo / "dir" / "only.txt").write_text("x", encoding="utf-8")
        (self.repo / "file").write_text("x", encoding="utf-8")
        removed = self.reason("rm -rf dir")
        self.assertIn("untracked", removed)
        self.assertIn("matched `", removed)
        self.assertIn("rm -rf dir", removed)
        variable = self.reason("CMD=rm; $CMD file")
        self.assertIn("computed command head", variable)
        self.assertIn("matched `", variable)
        self.assertIn("$CMD", variable)


class StopBackgroundJobTest(unittest.TestCase):
    def _run(self, cwd: Path, env: dict[str, str]) -> subprocess.CompletedProcess[str]:
        event = {"hook_event_name": "Stop", "session_id": "wave1-235", "cwd": str(cwd)}
        return subprocess.run(  # nosec B603
            [sys.executable, str(HOOK)],
            input=json.dumps(event),
            capture_output=True,
            text=True,
            check=False,
            env=env,
            cwd=str(cwd),
        )

    def _env(self, temporary: str) -> dict[str, str]:
        env = {
            key: value
            for key, value in os.environ.items()
            if key != "CHAOS_ENGINE_JOBS_DIR"
        }
        env.update({
            "TMPDIR": temporary,
            "TEMP": temporary,
            "TMP": temporary,
            "CHAOS_ENGINE_STORE_REFRESH": "0",
            "PYTHONDONTWRITEBYTECODE": "1",
        })
        return env

    def _lease(self, cwd: Path, name: str, state: str) -> None:
        directory = cwd / ".chaos-engine-state" / "jobs" / name
        directory.mkdir(parents=True)
        payload = {
            "state": state,
            "pid": os.getpid(),
            "command": "appium",
            "heartbeat_at": time.time(),
            "stale_s": 3600,
        }
        (directory / "lease.json").write_text(json.dumps(payload), encoding="utf-8")

    def test_stop_reports_a_live_job(self):
        with tempfile.TemporaryDirectory() as temporary:
            cwd = Path(temporary)
            self._lease(cwd, "emulator", "live")
            result = self._run(cwd, self._env(temporary))
            self.assertIn("emulator", result.stdout)
            self.assertIn(str(os.getpid()), result.stdout)
            self.assertIn("tool.py job stop emulator", result.stdout)

    def test_stop_is_quiet_when_jobs_are_done_or_absent(self):
        with tempfile.TemporaryDirectory() as temporary:
            cwd = Path(temporary)
            self._lease(cwd, "finished", "done")
            self._lease(cwd, "halted", "stopped")
            result = self._run(cwd, self._env(temporary))
            self.assertNotIn("Background tasks still running", result.stdout)
            self.assertNotIn("tool.py job stop", result.stdout)
        with tempfile.TemporaryDirectory() as temporary:
            cwd = Path(temporary)
            result = self._run(cwd, self._env(temporary))
            self.assertNotIn("Background tasks still running", result.stdout)


class WindowsMobileDocTest(unittest.TestCase):
    def test_windows_mobile_start_doc(self):
        path = references_root(ROOT) / "execution-workflows.md"
        self.assertTrue(path.is_file())
        text = execution_workflows_corpus(ROOT)
        self.assertIn("description:", text)
        self.assertIn("adb devices", text)
        self.assertIn("max-time", text)
        self.assertIn("MSYS2_ARG_CONV_EXCL=\"--base-path\"", text)
        self.assertIn("never", text.casefold())
        self.assertIn("unsupported OS", text)
        self.assertIn("getent", text)
        catalog = (references_root(ROOT) / "level-1-catalog.md").read_text(encoding="utf-8")
        self.assertIn("windows-mobile-start.md", catalog)
        durable = (references_root(ROOT) / "durable-jobs.md").read_text(encoding="utf-8")
        self.assertIn("bounded timeout", durable)
        self.assertIn("windows-mobile-start.md", durable)


def _seed_worktree_cleanup(base: Path) -> tuple[Path, Path]:
    from runtime import worktree_overlay as wo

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
    for rel, body in (
        (".chaos-engine/skills/chaos-engine/SKILL.md", "# CE\n"),
        (".chaos-engine/VERSION", "1.20261206.15\n"),
        (".grok/rules/companions.md", "# companions\n"),
        (".claude/skills/chaos-engine/SKILL.md", "# claude\n"),
        (".agents/skills/chaos-engine/SKILL.md", "# agents\n"),
    ):
        target = primary / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(body, encoding="utf-8")
    wt = primary / ".chaos-engine-state" / "worktrees" / "epic-652"
    wt.parent.mkdir(parents=True)
    subprocess.run(["git", "-C", str(primary), "worktree", "add", "-b", "epic-652", str(wt), "origin/main"], check=True, capture_output=True)
    wo.materialize(primary, wt, transactional=True)
    return primary, wt


class DeleteGuardSelfCleanupTests(unittest.TestCase):
    """Consolidated #667 self-cleanup & operation-boundary tests (#673)."""

    def setUp(self) -> None:
        from runtime import delete_guard

        self.dg = delete_guard
        self._allow_patch = mock.patch.object(delete_guard, "DEFAULT_ALLOW", ())
        self._allow_patch.start()
        self.addCleanup(self._allow_patch.stop)

    def test_merged_session_worktree_with_unmodified_ce_files_allows_cleanup(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            primary, wt = _seed_worktree_cleanup(Path(raw))
            for cmd in (
                "rm -rf .chaos-engine-state/worktrees/epic-652",
                "rm -rf .chaos-engine-state/worktrees/epic-652/.grok",
                f"git worktree remove {wt}",
            ):
                self.assertEqual("", self.dg.block_reason(cmd, primary, primary))

    def test_modified_adopted_file_or_unrecorded_file_stays_refused(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            primary, wt = _seed_worktree_cleanup(Path(raw))
            companions = wt / ".grok" / "rules" / "companions.md"
            companions.write_text("# edited by user\n", encoding="utf-8")
            for cmd in (
                "rm -rf .chaos-engine-state/worktrees/epic-652",
                "rm -rf .chaos-engine-state/worktrees/epic-652/.grok",
                f"git worktree remove {wt}",
            ):
                self.assertIn(".grok/rules/companions.md", self.dg.block_reason(cmd, primary, primary))
            companions.write_text("# companions\n", encoding="utf-8")
            (wt / "notes.txt").write_text("user notes\n", encoding="utf-8")
            self.assertIn("notes.txt", self.dg.block_reason("rm -rf .chaos-engine-state/worktrees/epic-652", primary, primary))

    def test_locked_or_unmerged_worktree_and_dirty_primary_stay_refused(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            primary, wt = _seed_worktree_cleanup(Path(raw))
            (wt / "feature.txt").write_text("work\n", encoding="utf-8")
            _git(wt, "add", "feature.txt")
            _git(wt, "commit", "-m", "unmerged")
            self.assertTrue(self.dg.block_reason("rm -rf .chaos-engine-state/worktrees/epic-652", primary, primary))
            _git(wt, "reset", "--hard", "origin/main")
            git_dir = Path(subprocess.check_output(["git", "-C", str(wt), "rev-parse", "--path-format=absolute", "--git-dir"], text=True).strip())
            (git_dir / "locked").write_text("other session\n", encoding="utf-8")
            self.assertIn("locked", self.dg.block_reason("rm -rf .chaos-engine-state/worktrees/epic-652", primary, primary))
            (primary / "dirty.txt").write_text("dirty\n", encoding="utf-8")
            self.assertTrue(self.dg.block_reason(f"rm -rf {primary}", primary.parent, primary))


class OperationBoundaryFdRedirectionAndCliFlagTests(unittest.TestCase):
    def test_fd_redirections_and_cli_text_flags_in_relayed_delete_block(self) -> None:
        from rules.operation_boundary_pkg import parser, policy

        self.assertEqual(
            ["tool.py delete-check --code ABCD12 --command 'rm -rf foo' 2>&1"],
            parser._command_pieces("tool.py delete-check --code ABCD12 --command 'rm -rf foo' 2>&1"),
        )
        for benign in (
            "tool.py delete-check --code ABCD12 --command 'rm -rf foo' 2>&1",
            "python3 .chaos-engine/tool.py delete-check --code ABCD12 --command 'rm -rf foo' 1>&2",
            'gh issue create --title "delete-check --code ABCD12" --body "notes"',
        ):
            self.assertIsNone(policy.relayed_delete_block(benign))
        for blocked in (
            "cleanup --delete-code ABCD12",
            "tool.py delete-check --code ABCD12 --command 'rm -rf foo' 2>&1; cleanup --delete-code ABCD12",
            'gh issue create --title "$(cleanup --delete-code ABCD12)"',
        ):
            self.assertEqual("relayed-delete-code", policy.relayed_delete_block(blocked))


if __name__ == "__main__":
    unittest.main()
