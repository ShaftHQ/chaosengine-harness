#!/usr/bin/env python3
"""Stage gates (harness/references/stage-gates.md): validate F [--coverage] | scan [ROOT] | run F [--cwd D] [--ack G]."""
import argparse
import json
import math
import os
import re
import shlex
import subprocess  # nosec B404 - argv list, never shell=True
import sys
import time
from pathlib import Path

SCHEMA = "chaos-engine/stage-gates/v1"
LAYERS = ("input", "static", "unit", "smoke", "metric", "review", "final")
EARLY = LAYERS[:4]
_ID = re.compile(r"^[a-z0-9][a-z0-9_.-]*\Z")
_L = lambda v: v if isinstance(v, list) else []  # noqa: E731
_D = lambda v: v if isinstance(v, dict) else {}  # noqa: E731


def _is_id(value: object) -> bool:
    return isinstance(value, str) and bool(_ID.fullmatch(value))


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
    if spec.get("schema") != SCHEMA or not _is_id(spec.get("workflow")) or spec.get("work_type") not in ("code", "media", "docs", "web", "data", "other"):
        bad("SG001", "header", "schema, slug workflow id and work_type (code|media|docs|web|data|other)")
    raw_risks = _L(spec.get("risks"))
    if any(not isinstance(r, dict) for r in raw_risks):
        bad("SG001", "risks", "each risk must be a JSON object")
    risks = {}
    for r in (item for item in raw_risks if isinstance(item, dict)):
        rid, sev = r.get("id"), r.get("severity")
        if not _is_id(rid) or sev not in ("blocker", "major", "minor"):
            bad("SG001", "risks", f"bad risk {rid!r}")
        elif rid in risks:
            bad("SG011", rid, "duplicate risk")
        else:
            risks[rid] = sev
    raw_stages = _L(spec.get("stages"))
    if any(not isinstance(st, dict) for st in raw_stages):
        bad("SG001", "stages", "each stage must be a JSON object")
    stages = [st for st in raw_stages if isinstance(st, dict)]
    if not raw_risks or not raw_stages:
        bad("SG001", "spec", "declare risks and stages")
    ids = set()
    for st in stages:
        sid = st.get("id")
        if not _is_id(sid) or sid == "final" or st.get("cost") not in ("cheap", "medium", "expensive"):
            bad("SG001", repr(sid), "id (slug, not 'final') and cost cheap|medium|expensive")
        elif sid in ids:
            bad("SG011", sid, "duplicate stage id")
        if _is_id(sid):
            ids.add(sid)
        raw_gates = _L(st.get("gates"))
        if any(not isinstance(g, dict) for g in raw_gates):
            bad("SG001", str(sid), "each gate must be a JSON object")
        dict_gates = [g for g in raw_gates if isinstance(g, dict)]
        ex = st.get("exempt")
        if not dict_gates and not (st.get("cost") == "cheap" and isinstance(ex, str) and len(ex.strip()) >= 20):
            bad("SG002", sid, "no gate; only a cheap stage may exempt itself (20+ character reason)")
    raw_final = _L(_D(spec.get("final_gate")).get("gates"))
    if any(not isinstance(g, dict) for g in raw_final):
        bad("SG001", "final_gate", "each gate must be a JSON object")
    if not any(isinstance(g, dict) for g in raw_final):
        bad("SG003", "final_gate", "declare the final gate")
    ev, seen, hits = events(spec), set(), {r: [] for r in risks}
    for _, sid, g in (e for e in ev if e[0] == "gate"):
        gid, layer, raw_check, s = g.get("id"), g.get("layer"), g.get("check"), g.get("cost_s")
        w = f"{sid}.{gid}"
        if not _is_id(gid) or gid in seen:
            bad("SG011", w, "gate id missing or duplicate")
        if _is_id(gid):
            seen.add(gid)
        when = g.get("when")
        if when is not None and when not in ("before", "after"):
            bad("SG010", w, "when must be 'before' or 'after'")
        if layer not in LAYERS or (sid == "final") != (layer == "final"):
            bad("SG010", w, f"layer in {LAYERS}; 'final' only in final_gate")
        hint = g.get("fix_hint")
        if not isinstance(hint, str) or len(hint.strip()) < 10:
            bad("SG005", w, "fix_hint (10+ non-whitespace characters)")
        c = raw_check if isinstance(raw_check, dict) else {}
        cmd, manual = c.get("command"), c.get("manual")
        cmd_tokens = None
        if isinstance(cmd, str) and cmd.strip():
            try:
                cmd_tokens = shlex.split(cmd)
            except ValueError:
                cmd_tokens = None
        has_cmd = bool(cmd_tokens) and "manual" not in c
        has_manual = (
            isinstance(manual, dict)
            and "command" not in c
            and isinstance(manual.get("how"), str)
            and bool(manual["how"].strip())
            and isinstance(manual.get("evidence"), str)
            and bool(manual["evidence"].strip())
        )
        if not (has_cmd ^ has_manual):
            bad("SG013", w, "check: non-empty parseable command OR manual with non-empty how and evidence")
        if (
            not isinstance(s, (int, float))
            or isinstance(s, bool)
            or not math.isfinite(s)
            or s < 0
            or (sid != "final" and layer != "review" and s > 300)
        ):
            bad("SG006", w, "cost_s required; early gates stay finite, >= 0, and <= 300 s")
        covers = _L(g.get("covers"))
        if not covers:
            bad("SG010", w, "covers must name a risk")
        for r in covers:
            if not isinstance(r, str):
                bad("SG010", w, f"non-string risk id {r!r}")
            elif r in hits:
                hits[r].append((sid, layer))
            else:
                bad("SG010", w, f"unknown risk {r!r}")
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
    rows = {_D(r).get("id"): (_D(r).get("severity"), [], []) for r in _L(spec.get("risks")) if isinstance(r, dict) and isinstance(r.get("id"), str)}
    for _, sid, g in (e for e in events(spec) if e[0] == "gate"):
        for r in _L(g.get("covers")):
            if not isinstance(r, str) or r not in rows:
                continue
            for lst, v in ((rows[r][1], g.get("layer")), (rows[r][2], sid)):
                if v not in lst:
                    lst.append(v)
    lines = [f"# Coverage: {spec.get('workflow')}", "", "| Risk | Severity | Layers | Stages | Earliest | One layer |", "| --- | --- | --- | --- | --- | --- |"]
    for r, (sev, lay, st) in rows.items():
        lines.append(f"| {r} | {sev} | {', '.join(str(x) for x in lay) or '-'} | {', '.join(str(x) for x in st) or '-'} | {min(st, key=order.index) if st else 'NONE'} | {'YES' if len(lay) < 2 else 'no'} |")
    return "\n".join(lines) + "\n"


def run(spec, cwd=".", acked=()):
    res, gates = [], [e for e in events(spec) if e[0] == "gate"]
    for i, (_, sid, g) in enumerate(gates):
        c = _D(g.get("check"))
        manual = c.get("manual")
        if isinstance(manual, dict) and "command" not in c:
            status, out = ("pass", "") if g.get("id") in acked else ("manual", str(manual.get("how") or ""))
        else:
            cmd_str = c.get("command") if isinstance(c.get("command"), str) else ""
            try:
                argv = shlex.split(cmd_str)
                if not argv:
                    raise ValueError("empty command")
                cost_s = g.get("cost_s")
                timeout_s = max(30.0, 4.0 * float(cost_s)) if isinstance(cost_s, (int, float)) and not isinstance(cost_s, bool) else 30.0
                p = subprocess.run(argv, cwd=cwd, capture_output=True, text=True, timeout=timeout_s)  # nosec B603
                status, out = ("pass" if p.returncode == 0 else "fail"), (p.stdout + p.stderr)[-500:]
            except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
                status, out = "fail", str(exc)
        res.append({"stage": sid, "gate": g.get("id"), "layer": g.get("layer"), "status": status, "output": out})
        if status != "pass":
            stop = {"stage": sid, "gate": g.get("id"), "status": status, "fix_hint": g.get("fix_hint"), "skipped": [x[2].get("id") for x in gates[i + 1:]]}
            return {"ok": False, "results": res, "stopped": stop}
    return {"ok": True, "results": res, "stopped": None}


def scan(root):
    clean_env = {k: v for k, v in os.environ.items() if k not in {"GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"}}
    git = subprocess.run(["git", "-C", str(root), "ls-files"], env=clean_env, capture_output=True, text=True, check=False)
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
    p_val = sub.add_parser("validate")
    p_val.add_argument("spec")
    p_val.add_argument("--coverage", action="store_true")
    p_run = sub.add_parser("run")
    p_run.add_argument("spec")
    p_run.add_argument("--cwd", default=".")
    p_run.add_argument("--ack", action="append", default=[])
    p_run.add_argument("--log-dir", default=".chaos-engine-state/logs")
    a = ap.parse_args(argv)
    if a.cmd == "scan":
        bad = scan(a.root)
        if bad:
            print("\n".join(bad), file=sys.stderr)
        print(f"stage gates: {'FAIL' if bad else 'pass'} ({len(bad)} findings)")
        return int(bool(bad))
    try:
        spec = json.loads(Path(a.spec).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"{a.spec}: unreadable JSON: {exc}", file=sys.stderr)
        return 1
    bad = validate(spec)
    if bad:
        print("\n".join(bad), file=sys.stderr)
        return 1
    if a.cmd == "validate":
        print(coverage(spec) if a.coverage else "stage gates: pass")
        return 0
    rep = run(spec, a.cwd, set(a.ack))
    log_dir = Path(a.log_dir)
    log_dir.mkdir(parents=True, exist_ok=True)
    wf = spec["workflow"]
    (log_dir / f"stage-gates-{wf}-{time.time_ns()}.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    s = rep["stopped"]
    print(f"stage gates: pass ({len(rep['results'])} gates)" if not s else f"stage gates: STOP at stage {s['stage']}, gate {s['gate']} ({s['status']}). Fix: {s['fix_hint']}", file=sys.stderr if s else sys.stdout)
    return 0 if not s else 3 if s["status"] == "manual" else 2


if __name__ == "__main__":
    sys.exit(main())
