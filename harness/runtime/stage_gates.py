#!/usr/bin/env python3
"""Stage-gate contract: shift-left, Swiss-cheese testing for every kind of work.

A workflow declares its stages. Every stage carries cheap gates that run right
after it (or right before it, for inputs). Each gate belongs to one independent
layer and names the risks it covers. The final gate stays the last layer, never
the only one. A failing gate stops the run at the earliest stage with a fix hint.

Contract: harness/references/stage-gates.md. Declaration file: JSON
(`*.stage-gates.json`). A skill QA file in YAML is audited by
`audit_qa_tree`.

CLI:
  stage_gates.py validate SPEC.json [--coverage]
  stage_gates.py run SPEC.json [--cwd DIR] [--ack GATE_ID ...] [--log-dir DIR]
  stage_gates.py audit-qa SKILLS_DIR [--stages a,b,c]
"""
from __future__ import annotations

import argparse
import json
import re
import shlex
import subprocess  # nosec B404 - argv list only, never shell=True
import sys
import time
from pathlib import Path
from typing import Any, Callable

SCHEMA = "chaos-engine/stage-gates/v1"
WORK_TYPES = ("code", "media", "docs", "web", "data", "other")
COSTS = ("cheap", "medium", "expensive")
SEVERITIES = ("blocker", "major", "minor")
# Independent slices of the cheese. Two gates of one layer count once.
LAYERS = ("input", "static", "unit", "smoke", "metric", "review", "final")
EARLY_LAYERS = ("input", "static", "unit", "smoke")
FINAL_STAGE = "final"
MAX_EARLY_GATE_S = 300
MIN_HINT_CHARS = 10
MIN_EXEMPT_CHARS = 20
_ID = re.compile(r"^[a-z0-9][a-z0-9_.-]*$")


class Finding(dict):
    """One problem: code, where, message."""

    def __init__(self, code: str, where: str, message: str) -> None:
        super().__init__(code=code, where=where, message=message)

    def __str__(self) -> str:
        return f"{self['code']} {self['where']}: {self['message']}"


def _list(value: Any) -> list:
    return value if isinstance(value, list) else []


def _dict(value: Any) -> dict:
    return value if isinstance(value, dict) else {}


def execution_order(spec: dict) -> list[tuple[str, dict]]:
    """Flatten the spec to (stage id, gate) in run order: before-gates, stage, after-gates."""
    order: list[tuple[str, dict]] = []
    for stage in _list(spec.get("stages")):
        sid = str(_dict(stage).get("id"))
        gates = [g for g in _list(_dict(stage).get("gates")) if isinstance(g, dict)]
        order += [(sid, g) for g in gates if g.get("when") == "before"]
        order += [(sid, g) for g in gates if g.get("when") != "before"]
    for gate in _list(_dict(spec.get("final_gate")).get("gates")):
        if isinstance(gate, dict):
            order.append((FINAL_STAGE, gate))
    return order


def validate(spec: Any) -> list[Finding]:
    """Return findings. Empty means the declaration meets the contract."""
    out: list[Finding] = []
    if not isinstance(spec, dict):
        return [Finding("SG001", "spec", "declaration must be a JSON object")]
    if spec.get("schema") != SCHEMA:
        out.append(Finding("SG001", "schema", f"must equal {SCHEMA}"))
    if not spec.get("workflow"):
        out.append(Finding("SG001", "workflow", "name the workflow"))
    if spec.get("work_type") not in WORK_TYPES:
        out.append(Finding("SG001", "work_type", f"one of {', '.join(WORK_TYPES)}"))
    risks = {}
    for risk in _list(spec.get("risks")):
        rid = _dict(risk).get("id")
        if not isinstance(rid, str) or not _ID.match(rid):
            out.append(Finding("SG001", "risks", f"bad risk id {rid!r}"))
            continue
        if rid in risks:
            out.append(Finding("SG011", f"risks.{rid}", "duplicate id"))
        if risk.get("severity") not in SEVERITIES:
            out.append(Finding("SG001", f"risks.{rid}", f"severity one of {', '.join(SEVERITIES)}"))
        risks[rid] = risk
    if not risks:
        out.append(Finding("SG001", "risks", "declare at least one risk"))
    stages = [s for s in _list(spec.get("stages")) if isinstance(s, dict)]
    if not stages:
        out.append(Finding("SG001", "stages", "declare at least one stage"))
    seen_ids: set[str] = set()
    for stage in stages:
        sid = stage.get("id")
        if not isinstance(sid, str) or not _ID.match(sid) or sid == FINAL_STAGE:
            out.append(Finding("SG001", "stages", f"bad stage id {sid!r} ({FINAL_STAGE!r} is reserved)"))
            continue
        if sid in seen_ids:
            out.append(Finding("SG011", f"stages.{sid}", "duplicate id"))
        seen_ids.add(sid)
        if stage.get("cost") not in COSTS:
            out.append(Finding("SG001", f"stages.{sid}", f"cost one of {', '.join(COSTS)}"))
        gates = [g for g in _list(stage.get("gates")) if isinstance(g, dict)]
        exempt = stage.get("exempt")
        if not gates:
            if not (isinstance(exempt, str) and len(exempt.strip()) >= MIN_EXEMPT_CHARS):
                out.append(Finding("SG002", f"stages.{sid}", "stage has no gate; add one, or exempt with a reason of 20+ characters (cheap stages only)"))
            elif stage.get("cost") != "cheap":
                out.append(Finding("SG002", f"stages.{sid}", "only a cheap stage may be exempt from a gate"))
    final = _dict(spec.get("final_gate"))
    final_gates = [g for g in _list(final.get("gates")) if isinstance(g, dict)]
    if not final_gates:
        out.append(Finding("SG003", "final_gate", "the final gate stays: declare final_gate.gates"))
    gate_ids: set[str] = set()
    covered: dict[str, list[tuple[int, str, str]]] = {r: [] for r in risks}
    order = execution_order(spec)
    for pos, (sid, gate) in enumerate(order):
        gid = gate.get("id")
        where = f"{sid}.{gid}"
        if not isinstance(gid, str) or not _ID.match(gid):
            out.append(Finding("SG001", sid, f"bad gate id {gid!r}"))
            continue
        if gid in gate_ids:
            out.append(Finding("SG011", where, "duplicate gate id"))
        gate_ids.add(gid)
        layer = gate.get("layer")
        if layer not in LAYERS:
            out.append(Finding("SG010", where, f"layer one of {', '.join(LAYERS)}"))
        elif (sid == FINAL_STAGE) != (layer == "final"):
            out.append(Finding("SG010", where, "layer 'final' belongs to final_gate only, and final_gate gates use layer 'final'"))
        hint = gate.get("fix_hint")
        if not (isinstance(hint, str) and len(hint.strip()) >= MIN_HINT_CHARS):
            out.append(Finding("SG005", where, "fix_hint missing (10+ characters): say what to fix, not just that it failed"))
        check = _dict(gate.get("check"))
        if check.get("command"):
            if not isinstance(check["command"], str):
                out.append(Finding("SG013", where, "check.command must be a string run as an argv list, no shell"))
        elif check.get("manual"):
            manual = _dict(check["manual"])
            if not (manual.get("how") and manual.get("evidence")):
                out.append(Finding("SG013", where, "manual check needs how and evidence"))
        else:
            out.append(Finding("SG013", where, "check needs command or manual"))
        cost_s = gate.get("cost_s")
        if not isinstance(cost_s, (int, float)) or cost_s < 0:
            out.append(Finding("SG006", where, "cost_s (expected seconds) required"))
        elif sid != FINAL_STAGE and layer != "review" and cost_s > MAX_EARLY_GATE_S:
            out.append(Finding("SG006", where, f"early gate over {MAX_EARLY_GATE_S}s is not cheap; split it or move it later"))
        for rid in _list(gate.get("covers")):
            if rid not in risks:
                out.append(Finding("SG010", where, f"covers unknown risk {rid!r}"))
            else:
                covered[rid].append((pos, sid, str(layer)))
        if not _list(gate.get("covers")):
            out.append(Finding("SG010", where, "covers must name at least one risk"))
    events = _events(spec)
    for stage in stages:
        sid = stage.get("id")
        if stage.get("cost") != "expensive":
            continue
        run_at = next((i for i, (kind, s, _) in enumerate(events) if kind == "stage" and s == sid), 0)
        if not any(kind == "gate" and g.get("layer") in EARLY_LAYERS for kind, _, g in events[:run_at]):
            out.append(Finding("SG004", f"stages.{sid}", "expensive stage has no input/static/unit/smoke gate before it runs"))
    for rid, hits in covered.items():
        sev = risks[rid].get("severity")
        layers = {layer for _, _, layer in hits}
        early = [h for h in hits if h[1] != FINAL_STAGE]
        if not hits:
            out.append(Finding("SG007", f"risks.{rid}", "no gate covers this risk"))
        elif sev == "blocker" and len(layers) < 2:
            out.append(Finding("SG008", f"risks.{rid}", f"blocker risk needs 2+ independent layers; has {sorted(layers)}"))
        if hits and sev in ("blocker", "major") and not early:
            out.append(Finding("SG009", f"risks.{rid}", f"{sev} risk is caught only by the final gate; add an earlier layer"))
    return out


def _events(spec: dict) -> list[tuple[str, str, dict]]:
    """Run order with the stage's own work marked: ('gate'|'stage', stage id, gate)."""
    ev: list[tuple[str, str, dict]] = []
    for stage in _list(spec.get("stages")):
        sid = str(_dict(stage).get("id"))
        gates = [g for g in _list(_dict(stage).get("gates")) if isinstance(g, dict)]
        ev += [("gate", sid, g) for g in gates if g.get("when") == "before"]
        ev.append(("stage", sid, {}))
        ev += [("gate", sid, g) for g in gates if g.get("when") != "before"]
    ev += [("gate", FINAL_STAGE, g) for g in _list(_dict(spec.get("final_gate")).get("gates")) if isinstance(g, dict)]
    return ev


def coverage_map(spec: dict) -> dict:
    """Risk -> layers, stages, and the earliest stage that catches it. Gaps are visible."""
    risks = {r["id"]: r for r in _list(spec.get("risks")) if isinstance(r, dict) and "id" in r}
    stage_ids = [s.get("id") for s in _list(spec.get("stages")) if isinstance(s, dict)] + [FINAL_STAGE]
    cmap = {rid: {"severity": r.get("severity"), "layers": [], "stages": [], "earliest": None} for rid, r in risks.items()}
    for sid, gate in execution_order(spec):
        for rid in _list(gate.get("covers")):
            if rid in cmap:
                if gate.get("layer") not in cmap[rid]["layers"]:
                    cmap[rid]["layers"].append(gate.get("layer"))
                if sid not in cmap[rid]["stages"]:
                    cmap[rid]["stages"].append(sid)
    for entry in cmap.values():
        idx = [stage_ids.index(s) for s in entry["stages"] if s in stage_ids]
        entry["earliest"] = stage_ids[min(idx)] if idx else None
        entry["holes_aligned"] = len(entry["layers"]) < 2
    total = sum(len(e["stages"]) for e in cmap.values())
    early = sum(len([s for s in e["stages"] if s != FINAL_STAGE]) for e in cmap.values())
    return {"workflow": spec.get("workflow"), "risks": cmap,
            "shift_left_ratio": round(early / total, 2) if total else 0.0}


def coverage_markdown(spec: dict) -> str:
    cm = coverage_map(spec)
    lines = [f"# Coverage map: {cm['workflow']}", "", f"Shift-left ratio (gate coverings before the final stage): {cm['shift_left_ratio']}", "",
             "| Risk | Severity | Layers | Stages | Earliest | One layer only |", "| --- | --- | --- | --- | --- | --- |"]
    for rid, e in cm["risks"].items():
        lines.append(f"| {rid} | {e['severity']} | {', '.join(e['layers']) or '-'} | {', '.join(e['stages']) or '-'} | {e['earliest'] or 'NONE'} | {'yes' if e['holes_aligned'] else 'no'} |")
    return "\n".join(lines) + "\n"


Executor = Callable[[str, dict], "tuple[str, str]"]


def subprocess_executor(cwd: Path, acked: set[str]) -> Executor:
    """Run gate commands as argv lists. Returns (status, output): pass, fail, manual, skipped."""

    def run(stage: str, gate: dict) -> tuple[str, str]:
        check = _dict(gate.get("check"))
        if check.get("manual"):
            return ("pass", "acknowledged") if gate.get("id") in acked else ("manual", str(_dict(check["manual"]).get("how")))
        timeout = max(30.0, float(gate.get("cost_s") or 0) * 4)
        try:
            proc = subprocess.run(shlex.split(check["command"]), cwd=cwd, capture_output=True, text=True, timeout=timeout)  # nosec B603
        except (OSError, subprocess.TimeoutExpired) as exc:
            return "fail", f"{type(exc).__name__}: {exc}"
        return ("pass" if proc.returncode == 0 else "fail"), (proc.stdout + proc.stderr)[-2000:]

    return run


def run_workflow(spec: dict, executor: Executor) -> dict:
    """Run gates in order and stop at the first failure or unacknowledged manual gate."""
    results: list[dict] = []
    stopped: dict | None = None
    for sid, gate in execution_order(spec):
        started = time.monotonic()
        status, output = executor(sid, gate)
        results.append({"stage": sid, "gate": gate.get("id"), "layer": gate.get("layer"), "status": status,
                        "seconds": round(time.monotonic() - started, 2), "output": output[-500:]})
        if status != "pass":
            stopped = {"stage": sid, "gate": gate.get("id"), "status": status, "fix_hint": gate.get("fix_hint"),
                       "skipped": [g.get("id") for _, g in execution_order(spec)][len(results):]}
            break
    return {"workflow": spec.get("workflow"), "ok": stopped is None, "stopped": stopped, "results": results}


def audit_qa_tree(skills_dir: Path, stages: list[str] | None = None) -> dict:
    """Audit a tree of per-skill qa.yaml files (video-producer layout) against the contract.

    Counts items per stage and per layer (an item's `layer` key, else inferred:
    manual -> review, stage qa/deliver/render -> final, otherwise unit) and lists stages with no
    mechanical item, stages with a single layer, and skills whose items all sit in late stages.
    """
    import yaml  # PyYAML, only needed for this audit

    stages = stages or ["plan", "script", "voice", "aroll", "broll", "captions", "compose", "render", "qa", "deliver", "rights"]
    per_stage: dict[str, dict] = {s: {"items": 0, "mechanical": 0, "layers": set()} for s in stages}
    late = {"render", "qa", "deliver"}
    skills_late_only: list[str] = []
    no_items: list[str] = []
    for path in sorted(Path(skills_dir).glob("*/qa.yaml")):
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        items = [i for i in _list(data.get("items")) if isinstance(i, dict)]
        if not items:
            no_items.append(path.parent.name)
            continue
        if all(str(i.get("stage", "qa")) in late for i in items):
            skills_late_only.append(path.parent.name)
        for item in items:
            stage = str(item.get("stage", "qa"))
            layer = item.get("layer") or ("review" if item.get("kind") == "manual" else "final" if stage in late else "unit")
            row = per_stage.setdefault(stage, {"items": 0, "mechanical": 0, "layers": set()})
            row["items"] += 1
            row["mechanical"] += 1 if item.get("kind") == "mechanical" else 0
            row["layers"].add(layer)
    gaps = {s: ("no items" if r["items"] == 0 else "no mechanical item" if r["mechanical"] == 0 else "one layer only")
            for s, r in per_stage.items() if r["items"] == 0 or r["mechanical"] == 0 or len(r["layers"]) < 2}
    return {"stages": {s: {**r, "layers": sorted(r["layers"])} for s, r in per_stage.items()},
            "stage_gaps": gaps, "skills_with_late_only_items": skills_late_only, "skills_without_items": no_items}


def _load(path: str) -> Any:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("validate")
    v.add_argument("spec")
    v.add_argument("--coverage", action="store_true")
    r = sub.add_parser("run")
    r.add_argument("spec")
    r.add_argument("--cwd", default=".")
    r.add_argument("--ack", action="append", default=[])
    r.add_argument("--log-dir", default=".chaos-engine-state/logs")
    a = sub.add_parser("audit-qa")
    a.add_argument("skills_dir")
    a.add_argument("--stages")
    args = ap.parse_args(argv)
    if args.cmd == "audit-qa":
        report = audit_qa_tree(Path(args.skills_dir), args.stages.split(",") if args.stages else None)
        print(json.dumps(report, indent=2))
        return 0
    spec = _load(args.spec)
    findings = validate(spec)
    for f in findings:
        print(f, file=sys.stderr)
    if args.cmd == "validate":
        if args.coverage and not findings:
            print(coverage_markdown(spec))
        print(f"stage-gates: {'pass' if not findings else 'FAIL'} ({len(findings)} findings)")
        return 0 if not findings else 1
    if findings:
        print("stage-gates: declaration invalid; fix it before running", file=sys.stderr)
        return 1
    report = run_workflow(spec, subprocess_executor(Path(args.cwd), set(args.ack)))
    log_dir = Path(args.log_dir)
    log_dir.mkdir(parents=True, exist_ok=True)
    log = log_dir / f"stage-gates-{spec['workflow']}-{int(time.time())}.json"
    log.write_text(json.dumps(report, indent=2), encoding="utf-8")
    if report["ok"]:
        print(f"stage-gates: pass ({len(report['results'])} gates). log {log}")
        return 0
    stop = report["stopped"]
    print(f"stage-gates: STOP at stage {stop['stage']} gate {stop['gate']} ({stop['status']}). Fix: {stop['fix_hint']}. log {log}", file=sys.stderr)
    return 3 if stop["status"] == "manual" else 2


if __name__ == "__main__":
    sys.exit(main())
