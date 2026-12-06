"""A worktree-remove loop must name the delete-guard failure (#590)."""

from __future__ import annotations

import importlib.util
import io
import json
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from runtime.repo_layout import hooks_root  # noqa: E402

HOOK = hooks_root(ROOT) / "guard.py"
LIFECYCLE = hooks_root(ROOT) / "lifecycle.py"
GENERIC = "Lifecycle hook produced invalid JSON output."


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _git(repo: Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)


class WorktreeRemoveJsonTest(unittest.TestCase):
    def setUp(self) -> None:
        self.guard = _load("ce_guard_590", HOOK)
        self.lifecycle = _load("ce_lifecycle_590", LIFECYCLE)
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        base = Path(self.temp.name)
        origin = base / "origin.git"
        self.repo = base / "repo"
        subprocess.run(["git", "init", "--bare", str(origin)], check=True, capture_output=True)
        subprocess.run(["git", "clone", str(origin), str(self.repo)], check=True, capture_output=True)
        _git(self.repo, "checkout", "-B", "main")
        _git(self.repo, "config", "user.email", "t@example.invalid")
        _git(self.repo, "config", "user.name", "Test")
        (self.repo / "a.txt").write_text("base\n", encoding="utf-8")
        _git(self.repo, "add", "a.txt")
        _git(self.repo, "commit", "-m", "base")
        _git(self.repo, "push", "-u", "origin", "main")
        _git(self.repo, "remote", "set-head", "origin", "main")
        self.dirty = base / "wt-dirty"
        subprocess.run(
            ["git", "-C", str(self.repo), "worktree", "add", "-b", "feat-dirty", str(self.dirty), "origin/main"],
            check=True,
            capture_output=True,
        )
        (self.dirty / "dirty.txt").write_text("wip\n", encoding="utf-8")

    def _decision(self, command: str) -> tuple[int, dict]:
        event = {
            "hook_event_name": "PreToolUse",
            "tool_name": "Bash",
            "cwd": str(self.repo),
            "tool_input": {"command": command},
        }
        stdout = io.StringIO()
        stderr = io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            code = self.lifecycle.run_hook_protocol(
                json.dumps(event),
                {"PreToolUse": self.guard._guarded_event},
                host_for_input=lambda _raw: "portable",
            )
        rendered = stdout.getvalue().strip()
        self.assertTrue(rendered, stderr.getvalue())
        payload = json.loads(rendered)
        self.assertIsInstance(payload, dict)
        return code, payload

    def test_single_remove_names_delete_guard(self) -> None:
        code, payload = self._decision(f"git worktree remove --force {self.dirty}")
        self.assertEqual(2, code)
        self.assertIn("dirty", payload["reason"])
        self.assertNotEqual(GENERIC, payload["reason"])

    def test_many_literal_removes_name_delete_guard(self) -> None:
        missing = [str(Path(self.temp.name) / f"missing-{index}") for index in range(12)]
        command = "\n".join(
            [f"git worktree remove --force {path}" for path in missing]
            + [f"git worktree remove --force {self.dirty}", "git worktree list"]
        )
        code, payload = self._decision(command)
        self.assertEqual(2, code)
        self.assertIn("dirty", payload["reason"])
        self.assertNotEqual(GENERIC, payload["reason"])

    def test_variable_remove_loop_names_the_failure(self) -> None:
        command = (
            "for path in /tmp/ce-wt-a /tmp/ce-wt-b; do\n"
            '  git worktree remove --force "$path"\n'
            "done\n"
        )
        code, payload = self._decision(command)
        self.assertEqual(2, code)
        reason = payload["reason"]
        self.assertNotEqual(GENERIC, reason)
        self.assertIn("Delete guard (#489)", reason)
        self.assertNotIn(GENERIC, reason)

    def test_generic_callback_exception_stays_protocol_error(self) -> None:
        def boom(_event, _host):
            raise RuntimeError("boom")

        stdout = io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(io.StringIO()):
            code = self.lifecycle.run_hook_protocol(
                json.dumps({"hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_input": {}}),
                {"PreToolUse": boom},
                host_for_input=lambda _raw: "portable",
            )
        self.assertEqual(2, code)
        self.assertEqual(GENERIC, json.loads(stdout.getvalue())["reason"])

    def test_overlay_checker_crash_stays_named(self) -> None:
        project = Path(self.temp.name) / "overlay-project"
        script = project / "scripts" / "ci" / "overlay_pre_push.py"
        script.parent.mkdir(parents=True)
        script.write_text(
            "def overlay_pre_push_failures(project):\n    raise RuntimeError('boom overlay')\n",
            encoding="utf-8",
        )
        reason = self.guard._overlay_one_push([], None, [], project)
        self.assertTrue(reason.startswith("overlay pre-push contract failed:"))
        self.assertIn("boom overlay", reason)
        self.assertNotIn(GENERIC, reason)
