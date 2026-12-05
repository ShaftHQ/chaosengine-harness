"""Memory provenance gate: structured accept, and refusal of an untrusted stamp.

No runtime function records ``memory save --stdin``. This calls the shipped
provenance gate, which returns a structured decision and refuses a trusted
stamp on an untrusted origin.
"""

from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path
from unittest import mock


ROOT = Path(__file__).resolve().parents[2]
from runtime.repo_layout import hooks_root, runtime_root  # noqa: E402


def _load():
    path = runtime_root(ROOT) / "memory_provenance.py"
    spec = importlib.util.spec_from_file_location("ce_memory_provenance_5852", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Learning5852Test(unittest.TestCase):
    def test_note_gate_returns_a_decision_and_untrusted_stamp_is_refused(self) -> None:
        provenance = _load()
        accepted = provenance.accept_memory_note(
            "A reusable lesson stays local until the owner records it."
        )
        self.assertEqual({"ok": True, "rejected": False, "reasons": []}, accepted)
        caused = provenance.accept_memory_note("The root cause is a missing gate.")
        self.assertFalse(caused["ok"])
        self.assertTrue(caused["rejected"])
        self.assertIn("cause-without-hypothesis-or-verified", caused["reasons"])
        marked = provenance.accept_memory_note(
            {
                "text": "The root cause is a missing gate.",
                "hypothesis": "The gate drops the write.",
            }
        )
        self.assertTrue(marked["ok"])
        self.assertFalse(marked["rejected"])
        stamped = provenance.stamp_fields(origin="owner")
        self.assertEqual("trusted", stamped["trust"])
        self.assertEqual("owner", stamped["origin"])
        with self.assertRaises(ValueError):
            provenance.stamp_fields(origin="web", trust="trusted")

    def test_guard_denies_a_direct_memory_write(self) -> None:
        path = hooks_root(ROOT) / "guard.py"
        spec = importlib.util.spec_from_file_location("ce_guard_memory_5852", path)
        if spec is None or spec.loader is None:
            raise RuntimeError(f"cannot load {path}")
        guard = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = guard
        spec.loader.exec_module(guard)
        base = {"hook_event_name": "PreToolUse", "cwd": str(ROOT)}

        def run(tool_name: str, tool_input: dict) -> int:
            return guard._guarded_event({**base, "tool_name": tool_name, "tool_input": tool_input}, "claude")

        with mock.patch.object(guard, "_record_denial_with_significance"), mock.patch.object(
            guard, "_run_event", return_value=0
        ) as rest:
            self.assertEqual(2, run("Write", {"file_path": ".memory/notes/hand.md", "content": "x"}))
            self.assertEqual(2, run("Edit", {"file_path": ".memory/notes/hand.md", "old_string": "a", "new_string": "b"}))
            self.assertEqual(2, run("Bash", {"command": "echo x > .memory/notes/hand.md"}))
            self.assertEqual(2, run("Bash", {"command": "cp notes.md .memory/notes/hand.md"}))
            self.assertFalse(rest.called)
            self.assertEqual(0, run("Write", {"file_path": "README.md", "content": "ok"}))
            self.assertEqual(0, run("Bash", {"command": "python3 tool.py memory save --stdin"}))
            self.assertEqual(0, run("Read", {"file_path": ".memory/notes/hand.md"}))
            self.assertEqual(3, rest.call_count)


if __name__ == "__main__":
    unittest.main()
