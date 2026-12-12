"""Stage-gate contract: shift-left, Swiss-cheese layers for every workflow."""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "harness" / "runtime"))
sys.path.insert(0, str(ROOT / "scripts" / "ci"))
import check_stage_gates  # noqa: E402
import stage_gates as sg  # noqa: E402

EXAMPLES = sorted((ROOT / "harness" / "references" / "stage-gates").glob("*.stage-gates.json"))


def _gate(gid, layer="unit", covers=("r1",), **extra):
    gate = {"id": gid, "layer": layer, "cost_s": 5, "check": {"command": "true"}, "covers": list(covers),
            "fix_hint": "Fix the thing this gate names."}
    gate.update(extra)
    return gate


def _spec():
    return {
        "schema": sg.SCHEMA, "workflow": "t", "work_type": "code",
        "risks": [{"id": "r1", "title": "x", "severity": "blocker"}],
        "stages": [
            {"id": "a", "cost": "cheap", "gates": [_gate("a-in", "input")]},
            {"id": "b", "cost": "medium", "gates": [_gate("b-unit", "unit")]},
        ],
        "final_gate": {"gates": [_gate("f", "final")]},
    }


def _codes(spec):
    return {f["code"] for f in sg.validate(spec)}


def test_examples_exist_and_pass():
    assert len(EXAMPLES) >= 2
    for path in EXAMPLES:
        assert sg.validate(json.loads(path.read_text(encoding="utf-8"))) == [], path.name
    assert check_stage_gates.findings(ROOT) == []


def test_valid_baseline():
    assert sg.validate(_spec()) == []


def test_final_gate_only_is_rejected():
    spec = _spec()
    for stage in spec["stages"]:
        stage["gates"] = []
        stage["exempt"] = "Cheap text-only stage with nothing to check."
    spec["stages"][1]["cost"] = "medium"
    assert "SG002" in _codes(spec)
    assert "SG009" in _codes(spec)


def test_exempt_needs_cheap_stage_and_reason():
    spec = _spec()
    spec["stages"][0]["gates"] = []
    spec["stages"][0]["exempt"] = "short"
    assert "SG002" in _codes(spec)
    spec["stages"][0]["exempt"] = "Planning stage is plain text only."
    spec["stages"][0]["gates"] = []
    assert "SG002" not in _codes(spec)
    spec["stages"][0]["cost"] = "expensive"
    assert "SG002" in _codes(spec)


def test_missing_final_gate():
    spec = _spec()
    spec["final_gate"] = {"gates": []}
    assert "SG003" in _codes(spec)


def test_expensive_stage_needs_an_earlier_cheap_gate():
    spec = _spec()
    spec["stages"][0]["gates"] = [_gate("a-review", "review")]
    spec["stages"].append({"id": "c", "cost": "expensive", "gates": [_gate("c-m", "metric")]})
    assert "SG004" in _codes(spec)
    spec["stages"][2]["gates"].append(_gate("c-pre", "smoke", when="before"))
    assert "SG004" not in _codes(spec)


def test_gate_needs_fix_hint_check_and_cost():
    spec = _spec()
    gate = spec["stages"][0]["gates"][0]
    del gate["fix_hint"], gate["check"], gate["cost_s"]
    assert {"SG005", "SG013", "SG006"} <= _codes(spec)


def test_early_gate_must_be_cheap():
    spec = _spec()
    spec["stages"][0]["gates"][0]["cost_s"] = sg.MAX_EARLY_GATE_S + 1
    assert "SG006" in _codes(spec)


def test_manual_gate_needs_evidence():
    spec = _spec()
    spec["stages"][1]["gates"][0]["check"] = {"manual": {"how": "look"}}
    assert "SG013" in _codes(spec)


def test_blocker_needs_two_independent_layers():
    spec = _spec()
    spec["stages"][0]["gates"] = [_gate("a-unit", "unit")]
    spec["stages"][1]["gates"] = [_gate("b-unit2", "unit")]
    spec["final_gate"]["gates"] = [_gate("f", "final", covers=("r1",))]
    assert "SG008" not in _codes(spec)
    spec["final_gate"]["gates"][0]["covers"] = []
    assert "SG008" in _codes(spec)


def test_two_gates_of_one_layer_count_once():
    spec = _spec()
    spec["final_gate"]["gates"][0]["covers"] = []
    spec["stages"][0]["gates"] = [_gate("a-1", "unit"), _gate("a-2", "unit")]
    spec["stages"][1]["gates"] = [_gate("b-1", "unit")]
    assert "SG008" in _codes(spec)


def test_blocker_caught_only_at_final_is_rejected():
    spec = _spec()
    spec["risks"].append({"id": "r2", "title": "late", "severity": "blocker"})
    spec["final_gate"]["gates"] = [_gate("f1", "final", covers=("r1", "r2")), _gate("f2", "final", covers=("r1",))]
    assert "SG009" in _codes(spec)
    assert "SG007" not in _codes(spec)


def test_uncovered_and_unknown_risk():
    spec = _spec()
    spec["risks"].append({"id": "r3", "title": "none", "severity": "minor"})
    spec["stages"][0]["gates"][0]["covers"].append("ghost")
    codes = _codes(spec)
    assert "SG007" in codes and "SG010" in codes


def test_duplicate_ids_and_reserved_final():
    spec = _spec()
    spec["stages"][1]["id"] = "a"
    assert "SG011" in _codes(spec)
    spec = _spec()
    spec["stages"][1]["id"] = "final"
    assert "SG001" in _codes(spec)


def test_final_layer_only_in_final_gate():
    spec = _spec()
    spec["stages"][1]["gates"][0]["layer"] = "final"
    assert "SG010" in _codes(spec)


def test_coverage_map_shows_gaps_and_earliest():
    spec = _spec()
    cm = sg.coverage_map(spec)
    assert cm["risks"]["r1"]["earliest"] == "a"
    assert cm["risks"]["r1"]["layers"] == ["input", "unit", "final"]
    assert 0 < cm["shift_left_ratio"] < 1
    assert "| r1 | blocker |" in sg.coverage_markdown(spec)


def test_run_stops_at_first_failure_with_hint():
    spec = _spec()
    seen = []

    def executor(stage, gate):
        seen.append(gate["id"])
        return ("fail", "boom") if gate["id"] == "b-unit" else ("pass", "")

    report = sg.run_workflow(spec, executor)
    assert report["ok"] is False
    assert seen == ["a-in", "b-unit"]
    assert report["stopped"]["stage"] == "b"
    assert report["stopped"]["skipped"] == ["f"]
    assert "Fix the thing" in report["stopped"]["fix_hint"]


def test_run_order_puts_before_gates_ahead_of_stage_work():
    spec = _spec()
    spec["stages"][1]["gates"].insert(0, _gate("b-pre", "smoke", when="before"))
    spec["stages"][1]["gates"].append(_gate("b-after", "metric"))
    assert [g["id"] for _, g in sg.execution_order(spec)] == ["a-in", "b-pre", "b-unit", "b-after", "f"]


def test_run_pauses_on_manual_gate_until_acknowledged(tmp_path):
    spec = _spec()
    spec["stages"][1]["gates"].append(_gate("b-eyes", "review", check={"manual": {"how": "look", "evidence": "frame grab"}}))
    assert sg.run_workflow(spec, sg.subprocess_executor(tmp_path, set()))["stopped"]["status"] == "manual"
    assert sg.run_workflow(spec, sg.subprocess_executor(tmp_path, {"b-eyes"}))["ok"] is True


def test_cli_validate_and_run_write_log(tmp_path, capsys):
    path = tmp_path / "t.stage-gates.json"
    spec = _spec()
    for _, gate in sg.execution_order(spec):
        gate["check"] = {"command": f"{sys.executable} -c pass"}
    path.write_text(json.dumps(spec), encoding="utf-8")
    assert sg.main(["validate", str(path), "--coverage"]) == 0
    logs = tmp_path / ".chaos-engine-state" / "logs"
    assert sg.main(["run", str(path), "--cwd", str(tmp_path), "--log-dir", str(logs)]) == 0
    assert len(list(logs.glob("stage-gates-t-*.json"))) == 1
    spec["stages"][1]["gates"][0]["check"] = {"command": f"{sys.executable} -c 'raise SystemExit(1)'"}
    path.write_text(json.dumps(spec), encoding="utf-8")
    assert sg.main(["run", str(path), "--cwd", str(tmp_path), "--log-dir", str(logs)]) == 2
    assert "STOP at stage b" in capsys.readouterr().err


def test_ci_script_flags_bad_declaration(tmp_path):
    bad = _spec()
    bad["final_gate"] = {}
    (tmp_path / "x.stage-gates.json").write_text(json.dumps(bad), encoding="utf-8")
    problems = check_stage_gates.findings(tmp_path)
    assert any("SG003" in p for p in problems)


def test_audit_qa_tree_reports_gaps(tmp_path):
    yaml = pytest.importorskip("yaml")
    for skill, items in {
        "s1": [{"id": "s1.a", "kind": "mechanical", "stage": "aroll"}, {"id": "s1.b", "kind": "manual", "stage": "aroll"}],
        "s2": [{"id": "s2.a", "kind": "mechanical", "stage": "qa"}],
        "s3": [],
    }.items():
        (tmp_path / skill).mkdir()
        (tmp_path / skill / "qa.yaml").write_text(yaml.safe_dump({"skill": skill, "items": items}), encoding="utf-8")
    report = sg.audit_qa_tree(tmp_path, ["aroll", "captions", "qa"])
    assert report["stage_gaps"]["captions"] == "no items"
    assert report["stage_gaps"]["qa"] == "one layer only"
    assert "aroll" not in report["stage_gaps"]
    assert report["skills_with_late_only_items"] == ["s2"]
    assert report["skills_without_items"] == ["s3"]
