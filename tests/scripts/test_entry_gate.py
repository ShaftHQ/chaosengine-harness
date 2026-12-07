"""The ChaosEngine entry gate blocks mutating tools until the session is injected and acked (#629)."""

from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from runtime.repo_layout import hooks_root  # noqa: E402


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


ENTRY_GATE = _load("ce_entry_gate_test", hooks_root(ROOT) / "entry_gate.py")


class EntryGateTest(unittest.TestCase):
    def setUp(self) -> None:
        self._temporary = tempfile.TemporaryDirectory()
        self.root = Path(self._temporary.name)

    def tearDown(self) -> None:
        self._temporary.cleanup()

    def test_state_file_path_is_hashed_under_sessions(self) -> None:
        path = ENTRY_GATE.entry_state_path(self.root, "sess-hash-me")
        self.assertEqual(path.parent, self.root / ".chaos-engine-state" / "sessions")
        self.assertTrue(path.name.endswith(".entry.json"))
        self.assertEqual(24, len(ENTRY_GATE.session_hash("sess-hash-me")))

    def test_mutating_tool_blocked_before_injection_and_ack(self) -> None:
        reason = ENTRY_GATE.check_pretool(
            "Edit", {"file_path": "harness/hooks/entry_gate.py"}, session_id="sess-block", root=self.root
        )
        self.assertIsNotNone(reason)
        self.assertIn("entry gate", reason)

    def test_mutating_bash_blocked_before_entry(self) -> None:
        reason = ENTRY_GATE.check_pretool("Bash", {"command": "git commit -m wip"}, session_id="sess-bash", root=self.root)
        self.assertIsNotNone(reason)

    def test_read_only_tools_never_blocked(self) -> None:
        for tool in ("Read", "View", "List", "Grep", "Glob", "Find", "Cat"):
            with self.subTest(tool=tool):
                self.assertIsNone(
                    ENTRY_GATE.check_pretool(tool, {"file_path": "x"}, session_id="sess-ro", root=self.root), tool
                )

    def test_protected_entry_tools_never_blocked(self) -> None:
        for tool in ("entry", "retrieve", "brain", "graphify", "memory", "plan"):
            with self.subTest(tool=tool):
                self.assertIsNone(ENTRY_GATE.check_pretool(tool, {}, session_id="sess-prot", root=self.root), tool)

    def test_read_only_bash_command_not_blocked(self) -> None:
        self.assertIsNone(ENTRY_GATE.check_pretool("Bash", {"command": "ls -la"}, session_id="sess-bashro", root=self.root))

    def test_allowed_after_injected_and_acked(self) -> None:
        ENTRY_GATE.mark_session_injected("sess-ack", root=self.root, now=1_000.0)
        blocked = ENTRY_GATE.check_pretool(
            "Write", {"file_path": "x"}, session_id="sess-ack", root=self.root, now=1_000.0
        )
        self.assertIsNotNone(blocked)
        state = ENTRY_GATE.mark_entrypoint_acked("sess-ack", root=self.root, now=2_000.0)
        self.assertTrue(state["acked"])
        self.assertTrue(state["injected"])
        self.assertIsNone(ENTRY_GATE.check_pretool("Write", {"file_path": "x"}, session_id="sess-ack", root=self.root, now=2_000.0))

    def test_mark_session_injected_writes_state_file(self) -> None:
        state = ENTRY_GATE.mark_session_injected("sess-mark", root=self.root, now=1_000.0)
        self.assertTrue(state["injected"])
        self.assertFalse(state["acked"])
        path = ENTRY_GATE.entry_state_path(self.root, "sess-mark")
        self.assertTrue(path.is_file())
        payload = json.loads(path.read_text(encoding="utf-8"))
        self.assertTrue(payload["injected"])
        self.assertFalse(payload["acked"])
        self.assertEqual(1_000.0, float(payload["updatedAt"]))

    def test_mark_entrypoint_acked_writes_state_file(self) -> None:
        ENTRY_GATE.mark_session_injected("sess-ack2", root=self.root, now=1_000.0)
        state = ENTRY_GATE.mark_entrypoint_acked("sess-ack2", root=self.root, now=2_000.0)
        self.assertTrue(state["acked"])
        self.assertTrue(state["injected"])
        payload = json.loads(ENTRY_GATE.entry_state_path(self.root, "sess-ack2").read_text(encoding="utf-8"))
        self.assertTrue(payload["acked"])
        self.assertTrue(payload["injected"])

    def test_fail_closed_on_unreadable_state(self) -> None:
        path = ENTRY_GATE.entry_state_path(self.root, "sess-corrupt")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("{not json", encoding="utf-8")
        reason = ENTRY_GATE.check_pretool("Edit", {"file_path": "x"}, session_id="sess-corrupt", root=self.root)
        self.assertIsNotNone(reason)

    def test_blank_session_id_does_not_deny_mutation(self) -> None:
        edit = {"file_path": "harness/hooks/entry_gate.py"}
        self.assertIsNone(ENTRY_GATE.check_pretool("Edit", edit, root=self.root))
        self.assertIsNone(ENTRY_GATE.check_pretool("Edit", edit, session_id="", root=self.root))
        self.assertIsNone(ENTRY_GATE.check_pretool("Edit", edit, session_id="   ", root=self.root))
        self.assertIsNone(
            ENTRY_GATE.check_pretool("Bash", {"command": "git commit -m wip"}, session_id="", root=self.root)
        )

    def test_blank_session_ignores_unacked_state_file(self) -> None:
        state = ENTRY_GATE.mark_session_injected("   ", root=self.root, now=1_000.0)
        self.assertTrue(state["injected"])
        self.assertFalse(state["acked"])
        self.assertIsNone(
            ENTRY_GATE.check_pretool("Write", {"file_path": "x"}, session_id="", root=self.root)
        )
        self.assertIsNone(
            ENTRY_GATE.check_pretool("Write", {"file_path": "x"}, session_id="   ", root=self.root)
        )


if __name__ == "__main__":
    unittest.main()
