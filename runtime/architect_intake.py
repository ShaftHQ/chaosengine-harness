#!/usr/bin/env python3
"""Deterministic architect intake. No LLM and no network.

A vague build or refactor prompt marks the session. A later process denies
Write, Edit, and MultiEdit until a ce-plan/v1 plan for that session is approved.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

DIRECTIVE = (
    "Architect intake: Rephrase → Respec → Replan → Confirm. "
    "This session is intake-required until an approved ce-plan/v1 plan."
)
DENY = (
    "Architect intake: Rephrase → Respec → Replan → Confirm. "
    "Write is denied until a ce-plan/v1 plan for this session has approval.state approved."
)
_BYPASS = ("skip plan", "just patch", "--fast-track")
_ANCHOR = re.compile(r"[\w./-]+\.[A-Za-z][A-Za-z0-9]{0,7}:\d+")
_BROAD = re.compile(
    r"\b(build|create|design|refactor|rewrite|implement|architect|redesign)\b",
    re.IGNORECASE,
)
_NARROW = re.compile(r"\bfix typo\b|\btypo\b", re.IGNORECASE)
_WRITE = frozenset({"write", "edit", "multiedit"})


def intake_required(prompt: str) -> bool:
    """True when the prompt is a broad build or refactor without an anchor or bypass."""
    text = str(prompt or "")
    folded = text.casefold()
    if any(token in folded for token in _BYPASS):
        return False
    if _ANCHOR.search(text):
        return False
    if _NARROW.search(folded):
        return False
    return _BROAD.search(folded) is not None


def _safe(session_id: str) -> str:
    cleaned = "".join(char for char in str(session_id) if char.isalnum() or char in "-_")[:80]
    return cleaned or "session"


def marker_path(project: Path, session_id: str) -> Path:
    return Path(project) / ".chaos-engine-state" / "architect-intake" / _safe(session_id)


def mark(project: Path, session_id: str) -> None:
    if not str(session_id or "").strip():
        return
    path = marker_path(project, session_id)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("required\n", encoding="utf-8")


def marked(project: Path, session_id: str) -> bool:
    if not str(session_id or "").strip():
        return False
    return marker_path(project, session_id).is_file()


def _plan_model():
    path = Path(__file__).resolve().parent / "plan_model.py"
    import importlib.util

    spec = importlib.util.spec_from_file_location("_ce_architect_plan_model", path)
    if spec is None or spec.loader is None:
        raise ImportError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def approved_for_session(session_id: str) -> bool:
    """True when a stored ce-plan/v1 plan for this session is approved at its revision."""
    if not str(session_id or "").strip():
        return False
    model = _plan_model()
    root = model.task_ledger.tasks_root()
    if not root.is_dir():
        return False
    for path in sorted(root.glob("*.plan.json")):
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
            plan = model.normalize(payload)
        except (OSError, UnicodeError, json.JSONDecodeError, model.PlanError, TypeError, ValueError):
            continue
        approval = plan.get("approval") or {}
        if str(approval.get("ref") or "") != session_id and plan.get("task") != session_id:
            continue
        if approval.get("state") == "approved" and not model.blocks(plan):
            return True
    return False


def write_block(tool_name: str, project: Path, session_id: str) -> str:
    kind = re.sub(r"[^a-z]", "", str(tool_name or "").casefold())
    if kind not in _WRITE:
        return ""
    if not marked(project, session_id):
        return ""
    if approved_for_session(session_id):
        return ""
    return DENY
