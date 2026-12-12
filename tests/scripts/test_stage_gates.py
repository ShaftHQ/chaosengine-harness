import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "harness" / "runtime"))
import stage_gates as sg  # noqa: E402


def gate(i, layer="unit", covers=("r",), **kw):
    return {"id": i, "layer": layer, "cost_s": 5, "check": {"command": "true"}, "covers": list(covers), "fix_hint": "Fix it now.", **kw}


BASE = {"schema": sg.SCHEMA, "workflow": "t", "work_type": "code", "risks": [{"id": "r", "severity": "blocker"}],
        "stages": [{"id": "a", "cost": "cheap", "gates": [gate("a1", "input")]}, {"id": "b", "cost": "medium", "gates": [gate("b1")]}],
        "final_gate": {"gates": [gate("f", "final")]}}


def codes(mut=lambda s: None):
    spec = copy.deepcopy(BASE)
    mut(spec)
    return {f.split()[0] for f in sg.validate(spec)}


def test_examples_and_baseline_pass():
    assert sg.scan(ROOT) == [] and codes() == set()


def test_rules():
    muts = {
        "SG002": lambda s: s["stages"][1].update(gates=[], exempt="Medium stage may not exempt."),
        "SG003": lambda s: s.update(final_gate={}),
        "SG004": lambda s: [s["stages"][0].update(gates=[gate("x", "review")]), s["stages"][1].update(gates=[gate("y", "review")]),
                            s["stages"].append({"id": "c", "cost": "expensive", "gates": [gate("z", "metric")]})],
        "SG009": lambda s: [s["stages"][0].update(gates=[gate("x", covers=())]), s["stages"][1].update(gates=[gate("y", covers=())]),
                            s["final_gate"]["gates"].append(gate("f2", "final"))],
        "SG008": lambda s: [s["final_gate"]["gates"][0].update(covers=[]), s["stages"][0]["gates"][0].update(layer="unit")],
        "SG005": lambda s: s["stages"][1]["gates"][0].update(fix_hint="x"),
        "SG013": lambda s: s["stages"][1]["gates"][0].update(check={}),
        "SG006": lambda s: s["stages"][1]["gates"][0].update(cost_s=999),
        "SG010": lambda s: s["stages"][1]["gates"][0].update(covers=["ghost"]),
    }
    for code, mut in muts.items():
        assert code in codes(mut), code


def test_coverage_map():
    spec = copy.deepcopy(BASE)
    spec["final_gate"]["gates"][0]["covers"] = []
    assert "| r | blocker | input, unit | a, b | a | no |" in sg.coverage(spec)


def test_run_stops_early_and_pauses_on_manual(tmp_path):
    spec = copy.deepcopy(BASE)
    for _, _, g in sg.events(spec):
        g["check"] = {"command": f"{sys.executable} -c pass"}
    assert sg.run(spec, tmp_path)["ok"]
    spec["stages"][1]["gates"][0]["check"] = {"command": f"{sys.executable} -c 'raise SystemExit(1)'"}
    stop = sg.run(spec, tmp_path)["stopped"]
    assert (stop["stage"], stop["skipped"], stop["fix_hint"]) == ("b", ["f"], "Fix it now.")
    spec["stages"][1]["gates"][0]["check"] = {"manual": {"how": "look", "evidence": "grab"}}
    assert sg.run(spec, tmp_path)["stopped"]["status"] == "manual" and sg.run(spec, tmp_path, {"b1"})["ok"]


def test_scan_flags_bad_file(tmp_path):
    (tmp_path / "x.stage-gates.json").write_text(json.dumps({**BASE, "final_gate": {}}), encoding="utf-8")
    assert sg.main(["scan", str(tmp_path)]) == 1
