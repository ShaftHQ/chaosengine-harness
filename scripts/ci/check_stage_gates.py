#!/usr/bin/env python3
"""Fail when a tracked stage-gate declaration breaks the contract.

Scans tracked `*.stage-gates.json` files (git ls-files, else a tree walk). Each must pass
harness/runtime/stage_gates.py validate: every stage gated, final gate kept, blocker
risks covered by two independent layers with one before the final stage. Contract:
harness/references/stage-gates.md.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "harness" / "runtime"))
import stage_gates  # noqa: E402

SUFFIX = ".stage-gates.json"


def declarations(root: Path) -> list[Path]:
    try:
        done = subprocess.run(["git", "-C", str(root), "ls-files", "-z"], capture_output=True, check=False)
        if done.returncode == 0:
            names = [n.decode() for n in done.stdout.split(b"\0") if n]
            return sorted(root / n for n in names if n.endswith(SUFFIX) and (root / n).is_file())
    except OSError:
        pass
    return sorted(p for p in root.rglob("*" + SUFFIX) if ".git" not in p.parts)


def findings(root: Path) -> list[str]:
    out: list[str] = []
    for path in declarations(root):
        rel = path.relative_to(root)
        try:
            spec = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            out.append(f"{rel}: unreadable JSON: {exc}")
            continue
        out += [f"{rel}: {f}" for f in stage_gates.validate(spec)]
    return out


def main() -> int:
    problems = findings(ROOT)
    for line in problems:
        print(line, file=sys.stderr)
    print(f"stage gates: {'pass' if not problems else 'FAIL'} ({len(declarations(ROOT))} declarations, {len(problems)} findings)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
