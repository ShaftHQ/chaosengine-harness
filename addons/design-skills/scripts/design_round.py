"""Labels for one design-loop round. Pure. Does not change round caps."""

from __future__ import annotations

import sys
from pathlib import Path

_RUNTIME = Path(__file__).resolve().parents[3] / "runtime"
if str(_RUNTIME) not in sys.path:
    sys.path.insert(0, str(_RUNTIME))

import honesty

_FAIL = frozenset({"failed", "fail"})


def _measured(checks: object) -> list[dict]:
    if not isinstance(checks, list):
        return []
    kept: list[dict] = []
    for check in checks:
        if not isinstance(check, dict):
            continue
        if check.get("ran") is True and check.get("howObtained") in honesty.MEASURED:
            kept.append(check)
    return kept


def _verdict_contradicts(row: dict) -> bool:
    """A review line that disagrees with a measured check stays unverified.

    ``model-only`` is not in the measured set, so it leaves the mechanical
    label alone. "looks fine to me" is not a measurement.
    """
    verdict = " ".join(str(row.get("verdict") or "").split()).casefold()
    if not verdict or verdict == "looks fine to me":
        return False
    verdict_pass = verdict in honesty.PASS_STATUS
    groups: dict[str, list[dict]] = {}
    for check in _measured(row.get("checks")):
        groups.setdefault(str(check.get("id") or ""), []).append(check)
    for group in groups.values():
        status = str(group[-1].get("status") or "").strip().casefold()
        check_pass = status in honesty.PASS_STATUS
        check_fail = status in _FAIL
        if verdict_pass and check_fail:
            return True
        if not verdict_pass and check_pass:
            return True
    return False


def _numbers(row: dict) -> tuple[bool, bool]:
    before = row.get("actionable_before")
    after = row.get("actionable_after")
    if isinstance(before, bool) or isinstance(after, bool):
        return False, False
    if not isinstance(before, (int, float)) or not isinstance(after, (int, float)):
        return False, False
    return after < before, before == after


def label_round(row: dict, previous: dict | None = None) -> str:
    """rejected, unverified, improved, cycle, or unchecked."""
    if not isinstance(row, dict) or not str(row.get("tool") or "").strip():
        return "unchecked"
    if isinstance(previous, dict) and row.get("artifact_sha256") == previous.get("artifact_sha256"):
        return "cycle"
    if _verdict_contradicts(row):
        return "unverified"
    mechanical = row.get("mechanical_pass") is True
    viewed = row.get("viewed") is not False
    down, equal = _numbers(row)
    if row.get("round") == 1 and previous is None:
        if mechanical and viewed:
            return "improved"
        if not mechanical:
            return "rejected"
        return "unverified"
    if not mechanical and down:
        return "rejected"
    if mechanical and equal:
        return "unverified"
    if mechanical and down and viewed:
        return "improved"
    return "unverified"
