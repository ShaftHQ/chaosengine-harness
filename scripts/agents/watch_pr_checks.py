#!/usr/bin/env python3
"""Classify pull-request checks without treating a grace-period cancel as red."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

SLOWEST_REQUIRED_CHECK_MINUTES = 45


def default_max_polls(interval: int) -> int:
    """Polls that still cover the slowest required check at this interval."""
    if interval <= 0:
        raise ValueError("interval must be positive")
    needed = SLOWEST_REQUIRED_CHECK_MINUTES * 60
    return max(1, (needed + interval - 1) // interval)


def classify_checks(
    checks: list[dict[str, str]],
    *,
    registration_grace: bool = False,
) -> tuple[str, ...]:
    """PENDING while a required check is still registering; otherwise RED on cancel."""
    states = [str(item.get("state") or "") for item in checks]
    if any(state == "CANCELLED" for state in states):
        if registration_grace:
            return ("PENDING",)
        return ("RED",)
    if any(state not in {"SUCCESS", "NEUTRAL", "SKIPPED"} for state in states):
        return ("PENDING",)
    return ("GREEN",)


def _gh_json(args: list[str], *, json_flag: bool = True) -> tuple[dict | None, str]:
    """Run ``gh <args>`` and return (parsed_dict, stderr).

    When *json_flag* is True the caller controls whether ``--json`` is already
    in *args; when False no ``--json`` flag is appended.
    """
    if json_flag:
        # Append --json only if the caller did not already include it.
        if "--json" not in args:
            args = list(args) + ["--json"]
    result = subprocess.run(
        ["gh"] + args,
        capture_output=True, text=True, timeout=30,
    )
    if result.returncode != 0:
        return None, result.stderr
    try:
        return json.loads(result.stdout), ""
    except (json.JSONDecodeError, TypeError):
        return None, result.stdout


def _fetch_head_sha(pr_number: str) -> str | None:
    """Return the current head SHA for the given PR number."""
    data, err = _gh_json(["pr", "view", pr_number, "--json", "headRefOid"])
    if data is None or err:
        return None
    return data.get("headRefOid")


def _fetch_checks(pr_number: str) -> list[dict] | None:
    """Return the check-run list for the PR's current head, or ``None`` on fetch failure."""
    data, err = _gh_json(
        ["pr", "checks", pr_number, "--json", "name,state,bucket"],
        json_flag=False,
    )
    if data is None or err:
        return None
    if not isinstance(data, list):
        return None
    checks: list[dict] = []
    for item in data:
        checks.append({
            "name": item.get("name", ""),
            "state": item.get("state", ""),
            "conclusion": "",
            "bucket": item.get("bucket", ""),
        })
    return checks


def _is_merged(pr_number: str) -> bool:
    """Return True when the PR has been merged."""
    data, err = _gh_json(["pr", "view", pr_number, "--json", "isMerged"])
    if data is None or err:
        return False
    return bool(data.get("isMerged"))


def main(
    argv: list[str] | None = None,
    *,
    _sleep: callable | None = None,
    _max_polls: int | None = None,
) -> int:
    parser = argparse.ArgumentParser(
        description="Watch a PR's required checks until they go green.",
    )
    parser.add_argument("--pr", required=True, help="Pull-request number")
    parser.add_argument(
        "--until-merged", action="store_true", default=False,
        help="Exit 0 only when the PR is merged (after checks go green).",
    )
    parser.add_argument(
        "--digest", action="store_true", default=False,
        help="Print a one-line digest with the head SHA on first green.",
    )
    parser.add_argument(
        "--interval", type=int, default=30,
        help="Seconds between polls (default: 30). Must be > 0.",
    )
    args = parser.parse_args(argv)

    if args.interval <= 0:
        raise ValueError("interval must be positive")

    max_polls = _max_polls if _max_polls is not None else default_max_polls(args.interval)
    pr_number = str(args.pr)
    seen_sha: str | None = None
    was_green = False
    sleep_fn = _sleep or time.sleep

    for _poll in range(1, max_polls + 1):
        # Check merge status first when --until-merged is set
        if args.until_merged and _is_merged(pr_number):
            return 0

        head_sha = _fetch_head_sha(pr_number)
        checks = _fetch_checks(pr_number)

        # Fetch failure (gh error or non-list payload) — never exit 0 on bad data.
        if checks is None:
            print(f"FETCH_FAIL pr={pr_number} head={head_sha}", file=sys.stderr)
            return 1

        classification = classify_checks(checks)

        is_green = classification == ("GREEN",)

        # Adopt the head SHA from every poll and classify its checks.
        seen_sha = head_sha

        if is_green:
            if not was_green and args.digest:
                print(f"GREEN head={head_sha} pr={pr_number}")
            was_green = True
            if args.until_merged:
                # Checks are green; now wait for merge
                sleep_fn(args.interval)
                continue
            return 0
        else:
            was_green = False

        sleep_fn(args.interval)

    # Exhausted polls without going green
    if args.until_merged:
        print(f"TIMEOUT pr={pr_number} not merged", file=sys.stderr)
        return 1
    print(f"TIMEOUT pr={pr_number} checks red/pending", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
