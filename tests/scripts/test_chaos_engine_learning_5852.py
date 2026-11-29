"""Memory provenance gate: structured accept, and refusal of an untrusted stamp.

No runtime function records ``memory save --stdin``. This calls the shipped
provenance gate, which returns a structured decision and refuses a trusted
stamp on an untrusted origin.
"""

from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


def _load():
    path = ROOT / "runtime" / "memory_provenance.py"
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


if __name__ == "__main__":
    unittest.main()
