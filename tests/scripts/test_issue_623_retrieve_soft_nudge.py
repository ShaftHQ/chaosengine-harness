"""#623: one shell retrieve nudge, benign commands pass, Tier-A still denies."""

from __future__ import annotations

import importlib.util
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]


def _load(name: str, relative: str):
    path = ROOT / relative
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def _read(gate, project: Path, command: str, session_id):
    return gate.file_read_block_reason(
        project=project,
        event_name="PreToolUse",
        tool_name="Bash",
        tool_input={"command": command},
        commands=(command,),
        session_id=session_id,
    )


class RetrieveSoftNudgeTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.project = Path(self.tmp.name)
        (self.project / "a.py").write_text("a\n", encoding="utf-8")
        (self.project / "b.py").write_text("b\n", encoding="utf-8")
        self.gate = _load(
            "ce_issue_623_retrieve",
            "harness/hooks/retrieve_justification.py",
        )

    def tearDown(self):
        self.tmp.cleanup()

    def test_shell_blocks_once_then_passes(self):
        command = "cat a.py b.py"
        first = _read(self.gate, self.project, command, "s623")
        self.assertIsNotNone(first)
        self.assertIn("next command will pass through", first)
        self.assertIsNone(_read(self.gate, self.project, command, "s623"))
        self.assertIsNone(_read(self.gate, self.project, "cat a.py", "one-file"))

    def test_retrieved_session_passes_with_missing_id(self):
        self.gate._mark_session(self.project, "grok-host", retrieved=True)
        self.assertIsNone(_read(self.gate, self.project, "cat a.py b.py", None))

    def test_benign_shell_never_blocks(self):
        with mock.patch.object(self.gate, "project_index_state", return_value="ok"):
            for command in (
                "git diff HEAD | head -n 80",
                "pkill -f llama-server",
                "ps aux | grep qwen",
                "git log -n 5",
            ):
                with self.subTest(command=command):
                    self.assertIsNone(_read(self.gate, self.project, command, "benign"))

    def test_delete_guard_stays_hard_deny(self):
        delete = _load("ce_issue_623_delete", "harness/runtime/delete_guard.py")
        repo = self.project / "repo"
        repo.mkdir()
        subprocess.run(["git", "-C", str(repo), "init", "-q"], check=True, capture_output=True)
        (repo / "u.txt").write_text("u\n", encoding="utf-8")
        home = self.project / "home"
        home.mkdir()
        command = f"rm -rf {repo}"
        with mock.patch.object(delete, "DEFAULT_ALLOW", ()), mock.patch.dict(
            os.environ, {"HOME": str(home), "XDG_STATE_HOME": str(home / "state")}
        ):
            first = delete.block_reason(command, self.project, self.project)
            second = delete.block_reason(command, self.project, self.project)
        self.assertIn("Delete guard", first)
        self.assertEqual(first, second)
        self.assertNotIn("pass through", first)
