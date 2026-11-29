#!/usr/bin/env python3
"""Classify pull-request checks without treating a grace-period cancel as red."""

from __future__ import annotations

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
