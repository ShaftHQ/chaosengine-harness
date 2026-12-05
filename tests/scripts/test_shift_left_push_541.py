"""Issue 541 slice 1: overlay pre-push sees git -C and --git-dir/--work-tree.

A stub checker that always fails must deny plain ``git push`` and
``git -C <wt> push`` through PreToolUse. The project passed to the checker
is the repository being pushed.
"""
from __future__ import annotations

import importlib.util
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
from runtime.repo_layout import hooks_root  # noqa: E402

GUARD = hooks_root(ROOT) / "guard.py"
DENIAL = "overlay pre-push contract failed"
STUB = """
def overlay_pre_push_failures(root, paths=None):
    from pathlib import Path
    Path({sentinel!r}).write_text(str(Path(root).resolve()))
    return ["stub denied"]
"""


def load_guard():
    spec = importlib.util.spec_from_file_location("ce_guard_shift_left_541", GUARD)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def init_repo(path: Path) -> None:
    subprocess.run(["git", "init"], cwd=path, check=True, capture_output=True)


class ShiftLeftPush541Test(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.guard = load_guard()

    def reason(self, command: str) -> str:
        _receipt, _mutation, reason = self.guard._command_guard_state(
            {"cwd": str(ROOT), "hook_event_name": "PreToolUse"},
            "PreToolUse",
            (command,),
            "Bash",
            {"command": command},
            "",
            "",
            "s541",
        )
        return reason

    def test_delivery_command_sees_directory_flag(self) -> None:
        self.assertTrue(self.guard.delivery_command("git push"))
        self.assertTrue(self.guard.delivery_command("git -C /tmp/wt541 push"))
        self.assertFalse(self.guard.delivery_command("git -C /tmp/wt541 status"))

    def test_stub_denies_plain_and_dash_c_through_pre_tool_use(self) -> None:
        previous = Path.cwd()
        with tempfile.TemporaryDirectory(prefix="ce541-") as raw:
            work = Path(raw)
            init_repo(work)
            sentinel = work / "seen.txt"
            script = work / "scripts" / "ci" / "overlay_pre_push.py"
            script.parent.mkdir(parents=True)
            script.write_text(STUB.format(sentinel=str(sentinel)), encoding="utf-8")
            try:
                os.chdir(work)
                plain = self.reason("git push")
            finally:
                os.chdir(previous)
            self.assertIn(DENIAL, plain)
            self.assertEqual(Path(sentinel.read_text(encoding="utf-8")), work.resolve())
            sentinel.unlink()
            os.chdir(ROOT)
            try:
                dashed = self.reason(f"git -C {work} push")
            finally:
                os.chdir(previous)
            self.assertIn(DENIAL, dashed)
            self.assertEqual(Path(sentinel.read_text(encoding="utf-8")), work.resolve())

    def test_git_dir_and_work_tree_resolve_the_pushed_repository(self) -> None:
        previous = Path.cwd()
        with tempfile.TemporaryDirectory(prefix="ce541b-") as raw:
            work = Path(raw)
            init_repo(work)
            sentinel = work / "seen.txt"
            script = work / "scripts" / "ci" / "overlay_pre_push.py"
            script.parent.mkdir(parents=True)
            script.write_text(STUB.format(sentinel=str(sentinel)), encoding="utf-8")
            git_dir = work / ".git"
            try:
                os.chdir(ROOT)
                reason = self.reason(
                    f"git --git-dir {git_dir} --work-tree {work} push"
                )
            finally:
                os.chdir(previous)
            self.assertIn(DENIAL, reason)
            recorded = Path(sentinel.read_text(encoding="utf-8"))
            self.assertEqual(recorded, work.resolve())
            self.assertNotEqual(recorded, ROOT.resolve())
