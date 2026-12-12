#!/usr/bin/env python3
"""Stage gates (harness/references/stage-gates.md): validate F [--coverage] | scan [ROOT] | run F [--cwd D] [--ack G]."""
import argparse
import json
import re
import shlex
import subprocess  # nosec B404 - argv list, never shell=True
import sys
import time
from pathlib import Path

SCHEMA = "chaos-engine/stage-gates/v1"
LAYERS = ("input", "static", "unit", "smoke", "metric", "review", "final")
EARLY = LAYERS[:4]
_ID = re.compile(r"^[a-z0-9][a-z0-9_.-]*$")
_L = lambda v: v if isinstance(v, list) else []  # noqa: E731
_D = lambda v: v if isinstance(v, dict) else {}  # noqa: E731


def events(spec):
    ev = []
    for st in map(_D, _L(spec.get("stages"))):
        gs = [g for g in _L(st.get("gates")) if isinstance(g, dict)]
        ev += [("gate", st.get("id"), g) for g in gs if g.get("when") == "before"] + [("stage", st.get("id"), {})]
        ev += [("gate", st.get("id"), g) for g in gs if g.get("when") != "before"]
    return ev + [("gate", "final", g) for g in _L(_D(spec.get("final_gate")).get("gates")) if isinstance(g, dict)]


def validate(spec):
    if not isinstance(spec, dict):
        return ["SG001 spec: must be a JSON object"]
    out = []
    bad = lambda c, w, m: out.append(f"{c} {w}: {m}")  # noqa: E731
    if spec.get("schema") != SCHEMA or not spec.get("workflow") or spec.get("work_type") not in ("code", "media", "docs", "web", "data", "other"):
        bad("SG001", "header", "schema, workflow and work_type (code|media|docs|web|data|other)")
    risks = {}
    for r in map(_D, _L(spec.get("risks"))):
        ok = _ID.match(str(r.get("id"))) and r.get("severity") in ("blocker", "major", "minor")
        bad("SG001", "risks", f"bad risk {r.get('id')!r}") if not ok else bad("SG011", r["id"], "duplicate") if r["id"] in risks else None
        risks[r.get("id")] = r.get("severity")
    stages = list(map(_D, _L(spec.get("stages"))))
    if not risks or not stages:
        bad("SG001", "spec", "declare risks and stages")
    ids = set()
    for st in stages:
        sid = st.get("id")
        if not _ID.match(str(sid)) or sid == "final" or sid in ids or st.get("cost") not in ("cheap", "medium", "expensive"):
            bad("SG001", str(sid), "id (unique, not 'final') and cost cheap|medium|expensive")
        ids.add(sid)
        ex = st.get("exempt")
        if not _L(st.get("gates")) and not (st.get("cost") == "cheap" and isinstance(ex, str) and len(ex.strip()) >= 20):
            bad("SG002", sid, "no gate; only a cheap stage may exempt itself (20+ character reason)")
    if not _L(_D(spec.get("final_gate")).get("gates")):
        bad("SG003", "final_gate", "declare the final gate")
    ev, seen, hits = events(spec), set(), {r: [] for r in risks}
    for _, sid, g in (e for e in ev if e[0] == "gate"):
        w, layer, c, s = f"{sid}.{g.get('id')}", g.get("layer"), _D(g.get("check")), g.get("cost_s")
        if not _ID.match(str(g.get("id"))) or g.get("id") in seen:
            bad("SG011", w, "gate id missing or duplicate")
        seen.add(g.get("id"))
        if layer not in LAYERS or (sid == "final") != (layer == "final"):
            bad("SG010", w, f"layer in {LAYERS}; 'final' only in final_gate")
        if len(str(g.get("fix_hint") or "").strip()) < 10:
            bad("SG005", w, "fix_hint (10+ characters)")
        if not (isinstance(c.get("command"), str) or (_D(c.get("manual")).get("how") and _D(c.get("manual")).get("evidence"))):
            bad("SG013", w, "check: command, or manual with how and evidence")
        if not isinstance(s, (int, float)) or s < 0 or (sid != "final" and layer != "review" and s > 300):
            bad("SG006", w, "cost_s required; early gates stay at or under 300 s")
        if not _L(g.get("covers")):
            bad("SG010", w, "covers must name a risk")
        for r in _L(g.get("covers")):
            hits[r].append((sid, layer)) if r in hits else bad("SG010", w, f"unknown risk {r!r}")
    for st in stages:
        at = next((i for i, e in enumerate(ev) if e[:2] == ("stage", st.get("id"))), 0)
        if st.get("cost") == "expensive" and not any(e[0] == "gate" and e[2].get("layer") in EARLY for e in ev[:at]):
            bad("SG004", st.get("id"), "expensive stage needs an input/static/unit/smoke gate before it")
    for r, h in hits.items():
        if not h:
            bad("SG007", r, "no gate covers it")
        elif risks[r] == "blocker" and len({lay for _, lay in h}) < 2:
            bad("SG008", r, "blocker needs 2+ independent layers")
        if h and risks[r] != "minor" and all(s == "final" for s, _ in h):
            bad("SG009", r, "caught only by the final gate; add an earlier layer")
    return out


def coverage(spec):
    order = [_D(s).get("id") for s in _L(spec.get("stages"))] + ["final"]
    rows = {_D(r).get("id"): (_D(r).get("severity"), [], []) for r in _L(spec.get("risks"))}
    for _, sid, g in (e for e in events(spec) if e[0] == "gate"):
        for r in _L(g.get("covers")):
            for lst, v in ((rows[r][1], g.get("layer")), (rows[r][2], sid)) if r in rows else ():
                lst.append(v) if v not in lst else None
    lines = [f"# Coverage: {spec.get('workflow')}", "", "| Risk | Severity | Layers | Stages | Earliest | One layer |", "| --- | --- | --- | --- | --- | --- |"]
    for r, (sev, lay, st) in rows.items():
        lines.append(f"| {r} | {sev} | {', '.join(lay) or '-'} | {', '.join(st) or '-'} | {min(st, key=order.index) if st else 'NONE'} | {'YES' if len(lay) < 2 else 'no'} |")
    return "\n".join(lines) + "\n"


def run(spec, cwd=".", acked=()):
    res, gates = [], [e for e in events(spec) if e[0] == "gate"]
    for i, (_, sid, g) in enumerate(gates):
        c = _D(g.get("check"))
        if c.get("manual"):
            status, out = ("pass", "") if g.get("id") in acked else ("manual", str(c["manual"].get("how")))
        else:
            try:
                p = subprocess.run(shlex.split(c["command"]), cwd=cwd, capture_output=True, text=True, timeout=max(30, 4 * float(g.get("cost_s") or 0)))  # nosec B603
                status, out = ("pass" if p.returncode == 0 else "fail"), (p.stdout + p.stderr)[-500:]
            except (OSError, subprocess.TimeoutExpired) as exc:
                status, out = "fail", str(exc)
        res.append({"stage": sid, "gate": g.get("id"), "layer": g.get("layer"), "status": status, "output": out})
        if status != "pass":
            stop = {"stage": sid, "gate": g.get("id"), "status": status, "fix_hint": g.get("fix_hint"), "skipped": [x[2].get("id") for x in gates[i + 1:]]}
            return {"ok": False, "results": res, "stopped": stop}
    return {"ok": True, "results": res, "stopped": None}


def scan(root):
    git = subprocess.run(["git", "-C", str(root), "ls-files"], capture_output=True, text=True, check=False)
    names = git.stdout.split("\n") if git.returncode == 0 else [str(q.relative_to(root)) for q in Path(root).rglob("*.stage-gates.json")]
    out = []
    for n in sorted(n for n in names if n.endswith(".stage-gates.json") and (Path(root) / n).is_file()):
        try:
            out += [f"{n}: {f}" for f in validate(json.loads((Path(root) / n).read_text(encoding="utf-8")))]
        except ValueError as exc:
            out.append(f"{n}: unreadable JSON: {exc}")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("scan").add_argument("root", nargs="?", default=str(Path(__file__).resolve().parents[2]))
    for name in ("validate", "run"):
        p = sub.add_parser(name)
        p.add_argument("spec")
        p.add_argument("--coverage", action="store_true")
        p.add_argument("--cwd", default=".")
        p.add_argument("--ack", action="append", default=[])
        p.add_argument("--log-dir", default=".chaos-engine-state/logs")
    a = ap.parse_args(argv)
    if a.cmd == "scan":
        bad = scan(a.root)
        print("\n".join(bad), file=sys.stderr)
        print(f"stage gates: {'FAIL' if bad else 'pass'} ({len(bad)} findings)")
        return int(bool(bad))
    spec = json.loads(Path(a.spec).read_text(encoding="utf-8"))
    bad = validate(spec)
    if bad:
        print("\n".join(bad), file=sys.stderr)
        return 1
    if a.cmd == "validate":
        print(coverage(spec) if a.coverage else "stage gates: pass")
        return 0
    rep = run(spec, a.cwd, set(a.ack))
    Path(a.log_dir).mkdir(parents=True, exist_ok=True)
    (Path(a.log_dir) / f"stage-gates-{spec['workflow']}-{int(time.time())}.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    s = rep["stopped"]
    print(f"stage gates: pass ({len(rep['results'])} gates)" if not s else f"stage gates: STOP at stage {s['stage']}, gate {s['gate']} ({s['status']}). Fix: {s['fix_hint']}", file=sys.stderr if s else sys.stdout)
    return 0 if not s else 3 if s["status"] == "manual" else 2


if __name__ == "__main__":
    sys.exit(main())
