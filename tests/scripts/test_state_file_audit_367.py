"""Corrupt or foreign review-round state cannot silently reset the gate (#367)."""

from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AUDIT = ROOT / "references" / "state-file-audit.md"


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


GATE = load("ce_state_file_audit_367", ROOT / "hooks" / "delegation_gate.py")

PROMPT = "Read-only adversarial review. Do not edit. review-subject: ChaosEngine/audit"


def _project(root: Path) -> None:
    skill = root / "skills" / "chaos-engine"
    skill.mkdir(parents=True)
    (skill / "SKILL.md").write_text("x", encoding="utf-8")


def _deny(root: Path) -> str:
    denied = GATE.check_review_chain(
        {"subagent_type": "chaos-engine-reviewer", "prompt": PROMPT},
        root,
        now=1_000.0,
    )
    if not denied:
        raise AssertionError("gate passed")
    return denied


class StateFileAudit367(unittest.TestCase):
    def test_audit_lists_each_counter_gate_the_test_calls(self) -> None:
        text = AUDIT.read_text(encoding="utf-8")
        self.assertIn(GATE.REVIEW_ROUNDS_NAME, text)
        self.assertIn(GATE.REVIEW_ROUNDS_LOG, text)
        self.assertIn("Counter gate.", text)

    def test_invalid_json_names_the_file_and_the_recovery_step(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            _project(root)
            path = root / GATE.REVIEW_ROUNDS_NAME
            path.parent.mkdir(parents=True)
            path.write_text("{", encoding="utf-8")
            denied = _deny(root)
            self.assertIn(GATE.REVIEW_ROUNDS_NAME, denied)
            self.assertIn(GATE.REVIEW_ROUNDS_LOG, denied)
            self.assertIn("Do not lower a count.", denied)

    def test_unknown_field_does_not_drop_the_count(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            _project(root)
            path = root / GATE.REVIEW_ROUNDS_NAME
            path.parent.mkdir(parents=True)
            path.write_text(
                json.dumps(
                    {
                        "subjects": {"ChaosEngine/audit": 2},
                        "foreign": "not a harness field",
                    }
                ),
                encoding="utf-8",
            )
            denied = _deny(root)
            self.assertIn("ChaosEngine/audit", denied)
            self.assertIn("two adversarial reviews", denied)

    def test_a_lowered_counter_is_denied_against_the_append_only_log(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            _project(root)
            tool_input = {"subagent_type": "chaos-engine-reviewer", "prompt": PROMPT}
            self.assertIsNone(GATE.record_review_round(tool_input, root))
            self.assertIsNone(GATE.record_review_round(tool_input, root))
            path = root / GATE.REVIEW_ROUNDS_NAME
            payload = json.loads(path.read_text(encoding="utf-8"))
            payload["subjects"]["ChaosEngine/audit"] = 0
            path.write_text(json.dumps(payload), encoding="utf-8")
            denied = _deny(root)
            self.assertIn(GATE.REVIEW_ROUNDS_NAME, denied)
            self.assertIn("lowered", denied)
            self.assertIn(GATE.REVIEW_ROUNDS_LOG, denied)

    def test_a_missing_counter_file_does_not_pass_when_the_log_has_rounds(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            _project(root)
            log = root / GATE.REVIEW_ROUNDS_LOG
            log.parent.mkdir(parents=True)
            line = json.dumps({"subject": "ChaosEngine/audit"}) + "\n"
            log.write_text(line + line, encoding="utf-8")
            denied = _deny(root)
            self.assertIn("lowered", denied)
            self.assertIn(GATE.REVIEW_ROUNDS_NAME, denied)

    def test_an_unknown_field_on_the_log_still_counts(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            _project(root)
            log = root / GATE.REVIEW_ROUNDS_LOG
            log.parent.mkdir(parents=True)
            line = json.dumps({"subject": "ChaosEngine/audit", "foreign": True}) + "\n"
            log.write_text(line + line, encoding="utf-8")
            denied = _deny(root)
            self.assertIn(GATE.REVIEW_ROUNDS_NAME, denied)

    def test_a_shortened_log_does_not_lower_a_higher_counter(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            _project(root)
            state = root / ".chaos-engine-state"
            state.mkdir(parents=True)
            (state / "review-rounds.json").write_text(
                json.dumps({"subjects": {"ChaosEngine/audit": 2}}),
                encoding="utf-8",
            )
            (state / "review-rounds.jsonl").write_text("", encoding="utf-8")
            denied = _deny(root)
            self.assertIn("two adversarial reviews", denied)

    def test_a_corrupt_log_line_denies(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            _project(root)
            log = root / GATE.REVIEW_ROUNDS_LOG
            log.parent.mkdir(parents=True)
            log.write_text('{"subject":"ChaosEngine/audit"}\nnot-json\n', encoding="utf-8")
            denied = _deny(root)
            self.assertIn(GATE.REVIEW_ROUNDS_LOG, denied)
            self.assertIn(GATE.REVIEW_ROUNDS_NAME, denied)
