#!/usr/bin/env python3
"""Portable deep-research run scaffold. Hosts fill phases with isolated agents."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path


TRACK_BUDGET = 10


def init(query: str, out: Path, breadth: int = 4, slow: bool = False) -> dict[str, object]:
    if breadth < 2 or breadth > 6:
        breadth = 4
    if slow and breadth > 3:
        breadth = 3
    out.mkdir(parents=True, exist_ok=True)
    plan = {
        "query": query,
        "budget": TRACK_BUDGET,
        "breadth": breadth,
        "slow": slow,
    }
    run = {
        "schemaVersion": 1,
        "createdAt": datetime.now(timezone.utc).isoformat(),
        "query": query,
        "breadth": breadth,
        "budget": TRACK_BUDGET,
        "slow": slow,
        "plan": plan,
        "phases": ["plan", "research", "verify", "report"],
        "next": "isolated subagents per references/deep-research.md; do not use a host TUI as owner",
    }
    (out / "run.json").write_text(json.dumps(run, indent=2) + "\n", encoding="utf-8")
    (out / "plan.json").write_text(json.dumps(plan, indent=2) + "\n", encoding="utf-8")
    answer = (
        f"This run has not verified an answer for: {query}.\n"
        "The verify phase is still required before any claim is treated as confirmed.\n"
    )
    (out / "report.md").write_text(answer + "\n## Unresolved\n", encoding="utf-8")
    return run


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="deep_research.py")
    sub = parser.add_subparsers(dest="cmd", required=True)
    init_p = sub.add_parser("init")
    init_p.add_argument("--query", required=True)
    init_p.add_argument("--out", type=Path, required=True)
    init_p.add_argument("--breadth", type=int, default=4)
    init_p.add_argument("--slow", action="store_true")
    args = parser.parse_args(argv)
    if args.cmd == "init":
        run = init(args.query, args.out, args.breadth, slow=args.slow)
        print(json.dumps({"run_dir": str(args.out), **run}))
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
