"""Blocking pull-request watcher. Backoff is at least 60 seconds (#576)."""

from __future__ import annotations

import argparse
import json
import subprocess  # nosec B404 - fixed gh argv, no shell
import time
from collections.abc import Callable

MIN_BACKOFF_SECONDS = 60

_GREEN = frozenset({"green", "success", "passing"})
_RED = frozenset({"red", "failure", "failed", "fail"})


def backoff_seconds(requested: float | None = None) -> float:
    if requested is None:
        return float(MIN_BACKOFF_SECONDS)
    return max(float(MIN_BACKOFF_SECONDS), float(requested))


def _satisfied(state: str, until: str) -> bool:
    folded = state.strip().casefold()
    if until == "merged":
        return folded == "merged"
    if until == "green":
        return folded in _GREEN
    if until == "red":
        return folded in _RED
    return False


def _gh_fetch(number: int) -> str:
    """One ``gh pr view``. Tests pass ``fetch`` and do not call this."""
    completed = subprocess.run(
        ["gh", "pr", "view", str(number), "--json", "state,statusCheckRollup"],
        capture_output=True,
        text=True,
        check=False,
    )
    if completed.returncode != 0:
        return "pending"
    try:
        payload = json.loads(completed.stdout)
    except json.JSONDecodeError:
        return "pending"
    if not isinstance(payload, dict):
        return "pending"
    if str(payload.get("state") or "").upper() == "MERGED":
        return "merged"
    rollup = payload.get("statusCheckRollup")
    states: list[str] = []
    if isinstance(rollup, list):
        for item in rollup:
            if isinstance(item, dict):
                states.append(str(item.get("conclusion") or item.get("state") or "").casefold())
    if states and all(item in {"success", "skipped", "neutral"} for item in states):
        return "green"
    if any(item in {"failure", "failed", "cancelled", "timed_out", "error"} for item in states):
        return "red"
    return "pending"


def main(
    argv: list[str] | None = None,
    *,
    fetch: Callable[[int], str] | None = None,
    sleep: Callable[[float], None] | None = None,
) -> int:
    """Block until the pull request matches ``--until``. Sleep at least 60 seconds."""
    parser = argparse.ArgumentParser(prog="pr_watch", description=__doc__)
    parser.add_argument("number", type=int)
    parser.add_argument("--until", required=True, choices=("merged", "green", "red"))
    parser.add_argument("--backoff", type=float, default=MIN_BACKOFF_SECONDS)
    args = parser.parse_args(argv)
    pause = backoff_seconds(args.backoff)
    read = fetch or _gh_fetch
    pause_for = sleep or time.sleep
    previous = ""
    while True:
        state = str(read(int(args.number)))
        if state != previous:
            print(f"pr {args.number} {state}")
            previous = state
        if _satisfied(state, args.until):
            return 0
        pause_for(pause)
