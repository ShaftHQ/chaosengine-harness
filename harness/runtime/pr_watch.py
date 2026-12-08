"""Blocking pull-request watcher. Backoff is at least 60 seconds (#576)."""

from __future__ import annotations

import argparse
import json
import re
import subprocess  # nosec B404 - fixed gh argv, no shell
import time
from collections.abc import Callable
from pathlib import Path

MIN_BACKOFF_SECONDS = 60

_GREEN = frozenset({"green", "success", "passing"})
_RED = frozenset({"red", "failure", "failed", "fail"})
_TERMINAL_GREEN = frozenset({"success", "skipped", "neutral"})
_TERMINAL_RED = frozenset({"failure", "failed", "cancelled", "timed_out", "error"})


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


def classify_rollup(payload: dict) -> tuple[str, list[str]]:
    """Return ``(state, red_check_names)`` from a gh pr view JSON payload.

    Pending-only checks and green required checks with pending optional checks
    return ``'pending'`` (never ``'red'``).
    """
    if str(payload.get("state") or "").upper() == "MERGED":
        return "merged", []
    rollup = payload.get("statusCheckRollup")
    states: list[str] = []
    red_names: list[str] = []
    if isinstance(rollup, list):
        for item in rollup:
            if not isinstance(item, dict):
                continue
            state = str(item.get("conclusion") or item.get("state") or "").casefold()
            states.append(state)
            if state in _TERMINAL_RED:
                name = str(item.get("name") or item.get("context") or "check")
                red_names.append(name)
    if red_names:
        return "red", red_names
    if states and all(item in _TERMINAL_GREEN for item in states):
        return "green", []
    return "pending", []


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
    state, _red_names = classify_rollup(payload)
    return state


def _current_head_sha(root: Path) -> str:
    if not (Path(root) / ".git").exists():
        return ""
    completed = subprocess.run(
        ["git", "-C", str(root), "rev-parse", "HEAD"],
        capture_output=True,
        text=True,
        check=False,
    )
    return completed.stdout.strip() if completed.returncode == 0 else ""


def _target_paths(tool_input: object) -> list[str]:
    if not isinstance(tool_input, dict):
        return []
    found: list[str] = []
    for key in ("file_path", "path", "TargetFile", "AbsolutePath", "target_file"):
        value = tool_input.get(key)
        if isinstance(value, str) and value.strip():
            found.append(value.strip().replace("\\", "/"))
    return found


def _is_state_only_mutation(tool_name: str, tool_input: object, commands: tuple[str, ...]) -> bool:
    canonical = re.sub(r"[^a-z]", "", str(tool_name or "").casefold())
    if canonical in {"read", "readfile", "view", "viewfile", "readmanyfiles", "glob", "grep", "grepsearch", "listdir", "findbyname", "search", "find", "ls", "cat"}:
        return True
    paths = _target_paths(tool_input)
    if paths and all(".chaos-engine-state/" in p or p.startswith(".chaos-engine-state") for p in paths):
        return True
    if commands:
        text = "\n".join(commands).casefold()
        if ".chaos-engine-state/" in text and not re.search(r"\b(?:harness|src|tests|scripts|installer)/", text):
            return True
    return False


def red_head_edit_block(
    root: Path,
    *,
    tool_name: str = "",
    tool_input: object = None,
    commands: tuple[str, ...] = (),
) -> str:
    """Deny product-file mutations on a watched red head until the analyst report exists (#653/#665)."""
    from runtime import orchestrator_state

    root = Path(root)
    state = orchestrator_state.load_head_ci_status(root)
    if state.get("status") != "red":
        return ""
    sha = str(state.get("sha") or "").strip()
    if not sha:
        return ""
    current = _current_head_sha(root)
    if current and not (current.startswith(sha) or sha.startswith(current)):
        return ""
    if _is_state_only_mutation(tool_name, tool_input, commands):
        return ""
    report_rel = str(state.get("analyst_report") or orchestrator_state.default_ci_analyst_report(sha))
    report_path = Path(report_rel) if Path(report_rel).is_absolute() else root / report_rel
    if report_path.is_file() and report_path.read_text(encoding="utf-8", errors="ignore").strip():
        return ""
    return (
        f"red-head CI analyst gate: watched head {sha[:12]} has red check(s); "
        f"write full-scope analyst report to {report_rel} before product edits"
    )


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
