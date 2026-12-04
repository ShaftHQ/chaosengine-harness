"""#6173 retrieve gate: project reads vs outside-tree and harness-exempt files."""

from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path

import sys

_ROOT = Path(__file__).resolve().parents[2]
_HARNESS = _ROOT / "harness"
if _HARNESS.is_dir() and str(_HARNESS) not in sys.path:
    sys.path.insert(0, str(_HARNESS))
sys.path.insert(0, str(_ROOT))

from tests.scripts.ce_installed_fixture import (
    READ_EVENTS,
    SOURCE,
    build_installed_project,
    load_module,
    parity_hosts,
)


class RetrieveGateScopeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        cls.project = build_installed_project(Path(cls._tmp.name) / "adopter")
        cls.gate = load_module(
            "ce_retrieve_gate_scope",
            cls.project / ".chaos-engine/hooks/retrieve_justification.py",
        )
        (cls.project / "docs").mkdir(exist_ok=True)
        (cls.project / "docs" / "a.md").write_text("x\n", encoding="utf-8")

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def test_project_cat_is_blocked_on_every_host(self):
        command = "cat docs/*.md"
        for host in parity_hosts():
            event = READ_EVENTS.get(host, {"hook_event_name": "PreToolUse", "tool_name": "Read"})
            with self.subTest(host=host):
                reason = self.gate.file_read_block_reason(
                    project=self.project,
                    event_name="PreToolUse",
                    tool_name="Bash",
                    tool_input={"command": command},
                    commands=(command,),
                    session_id=host,
                )
                self.assertIsNotNone(reason)

    def test_outside_tree_read_is_not_a_project_read(self):
        outside = Path(self._tmp.name) / "elsewhere.txt"
        outside.write_text("y\n", encoding="utf-8")
        command = f"cat {outside}"
        reason = self.gate.file_read_block_reason(
            project=self.project,
            event_name="PreToolUse",
            tool_name="Bash",
            tool_input={"command": command},
            commands=(command,),
            session_id="outside",
        )
        self.assertIsNone(reason)

    def test_harness_index_file_is_exempt(self):
        relative = "manifests/harness-index.json"
        path = self.project / ".chaos-engine" / relative
        if not path.is_file():
            path = SOURCE / relative
        command = f"cat {path}"
        reason = self.gate.file_read_block_reason(
            project=self.project,
            event_name="PreToolUse",
            tool_name="Bash",
            tool_input={"command": command},
            commands=(command,),
            session_id="index",
        )
        self.assertIsNone(reason)


if __name__ == "__main__":
    unittest.main()
