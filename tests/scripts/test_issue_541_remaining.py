"""Issue 541 remainder: git -C push predicate, generated bundle, budget, known-red, pointers."""
from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "harness"))
from runtime.repo_layout import hooks_root, runtime_root  # noqa: E402

GUARD = hooks_root(ROOT) / "guard.py"
NODE = (
    "tests/scripts/test_chaos_engine_bootstrap.py::ChaosEngineBootstrapTest::"
    "test_public_default_path_installs_healthy_hosts_and_local_tools"
)
TEST_NAME = "test_public_default_path_installs_healthy_hosts_and_local_tools"


def load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Remaining541Test(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.guard = load(GUARD, "ce_guard_541_remaining")
        cls.overlay = load(ROOT / "scripts" / "ci" / "overlay_pre_push.py", "ce_overlay_541_remaining")
        cls.budget = load(ROOT / "scripts" / "ci" / "file_budget.py", "ce_file_budget_541")
        cls.known = load(ROOT / "scripts" / "ci" / "known_red.py", "ce_known_red_541")
        cls.worktree = load(runtime_root(ROOT) / "worktree_overlay.py", "ce_worktree_541_remaining")

    def test_git_dash_c_push_keeps_the_destination_branch(self) -> None:
        command = "git -C /tmp/wt541 push -u origin HEAD:ChaosEngine/x"
        self.assertTrue(self.guard.git_push_command(command))
        self.assertTrue(self.guard.git_push_command("git -C /tmp/wt541 push"))
        self.assertFalse(self.guard.git_push_command("git -C /tmp/wt541 status"))
        self.assertEqual(self.guard.push_target_branch(command, "local-branch"), "local-branch")
        self.assertEqual(
            self.guard.push_target_branch("git -C /tmp/wt541 push origin feature", "local-branch"),
            "feature",
        )
        self.assertEqual(
            self.guard.push_target_branch("git push origin feature", "local-branch"),
            "feature",
        )

    def test_direct_bootstrap_edit_names_bootstrap_parts(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            for relative in ("bootstrap.py", "installer/bootstrap.py"):
                reason, _note = self.guard._open_pr_pretool(
                    {
                        "cwd": str(root),
                        "hook_event_name": "PreToolUse",
                        "tool_name": "Write",
                        "tool_input": {"path": relative},
                    },
                    "PreToolUse",
                    (),
                )
                self.assertIn("bootstrap_parts", reason)
                failures = self.overlay.overlay_pre_push_failures(root, [relative])
                self.assertTrue(any("bootstrap_parts" in item for item in failures))
            parts = self.overlay.overlay_pre_push_failures(
                root, ["installer/bootstrap_parts/05.py"]
            )
            self.assertFalse(any("bootstrap_parts" in item for item in parts))
        _receipt, _mutation, shell = self.guard._command_guard_state(
            {"cwd": str(ROOT), "hook_event_name": "PreToolUse"},
            "PreToolUse",
            ("tee installer/bootstrap.py",),
            "Bash",
            {"command": "tee installer/bootstrap.py"},
            "",
            "",
            "s541b",
        )
        self.assertIn("bootstrap_parts", shell)
        _receipt, _mutation, read = self.guard._command_guard_state(
            {"cwd": str(ROOT), "hook_event_name": "PreToolUse"},
            "PreToolUse",
            ("git diff bootstrap.py",),
            "Bash",
            {"command": "git diff bootstrap.py"},
            "",
            "",
            "s541c",
        )
        self.assertNotIn("bootstrap_parts", read)

    def test_remaining_new_files_at_1399_is_one(self) -> None:
        self.assertEqual(self.budget.FILE_BUDGET, 1400)
        with tempfile.TemporaryDirectory() as raw:
            repo = Path(raw) / "repo"
            repo.mkdir()
            subprocess.run(["git", "init"], cwd=repo, check=True, capture_output=True)
            for index in range(1399):
                (repo / f"f{index}.txt").write_text("x", encoding="utf-8")
            subprocess.run(["git", "add", "-A"], cwd=repo, check=True, capture_output=True)
            remaining = self.budget.remaining_new_files(repo)
        self.assertIsInstance(remaining, int)
        self.assertEqual(remaining, 1)

    def test_known_red_uses_the_recorded_origin_main_row_only(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            state = root / ".chaos-engine-state"
            state.mkdir()
            (state / "known-red.json").write_text(
                json.dumps(
                    {
                        "origin/main": {
                            "commit": "f92100c",
                            "tests": [NODE],
                        }
                    }
                ),
                encoding="utf-8",
            )

            def refuse(*_args, **_kwargs):
                raise AssertionError("classify must not run pytest or git")

            with mock.patch("subprocess.run", refuse), mock.patch("subprocess.Popen", refuse):
                kind = self.known.classify(root, TEST_NAME)
                other = self.known.classify(root, "test_not_recorded")
            self.assertEqual(kind, "known-red")
            self.assertEqual(other, "unclassified")
            self.assertEqual(list(root.rglob("*worktree*")), [])

    def test_ensure_delegate_hooks_writes_host_skill_pointers(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            base = Path(raw)
            primary = base / "primary"
            hooks = primary / ".chaos-engine" / "hooks"
            hooks.mkdir(parents=True)
            body = "hook_event_name = 'real'\n"
            for name in self.worktree._REQUIRED_DELEGATE_HOOKS:
                (hooks / name).write_text(body, encoding="utf-8")
            (primary / ".chaos-engine" / "session_token_usage.py").write_text(
                "TOKEN = 'primary'\n", encoding="utf-8"
            )
            session = base / "session"
            session.mkdir()
            self.worktree.ensure_delegate_hooks(primary, session)
            for relative in self.worktree._HOST_SKILL_POINTERS:
                pointer = session / relative
                self.assertTrue(pointer.is_file(), relative)
                self.assertFalse(pointer.is_symlink(), relative)
                text = pointer.read_text(encoding="utf-8")
                self.assertIn(".chaos-engine/skills/chaos-engine/SKILL.md", text)


if __name__ == "__main__":
    unittest.main()
