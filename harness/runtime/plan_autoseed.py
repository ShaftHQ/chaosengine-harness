#!/usr/bin/env python3
"""Session plan autoseed + delegation/milestone merge. Stdlib only."""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

_DIR = str(Path(__file__).resolve().parent)
if _DIR not in sys.path:
    sys.path.insert(0, _DIR)

import atomic_io  # noqa: E402
import plan_model  # noqa: E402
import task_ledger  # noqa: E402

DELEGATION_PREFIX = "dlg-"
DELEGATION_STATUSES = frozenset({"pending", "in_progress", "done", "failed", "skipped", "blocked"})
TERMINAL = frozenset({"done", "failed", "skipped", "blocked"})


def _now(now: float | None) -> float:
    return time.time() if now is None else now


def _task(task: str) -> str:
    if not task_ledger.NAME_RE.match(task):
        raise plan_model.PlanError([f"invalid task name: {task!r}"])
    return task


def _is_delegation(step: dict) -> bool:
    sid = str(step.get("id") or "")
    return sid.startswith(DELEGATION_PREFIX) or bool(step.get("delegation"))


def _find_step(plan: dict, step_id: str) -> dict | None:
    for step in plan.get("steps") or []:
        if isinstance(step, dict) and step.get("id") == step_id:
            return step
    return None


def _ensure_step(plan: dict, step_id: str, title: str) -> dict:
    step = _find_step(plan, step_id)
    if step is not None:
        if title and not str(step.get("title") or "").strip():
            step["title"] = plan_model.collapse(title)
        return step
    step = plan_model.blank_step(step_id, title or step_id, "pending")
    plan.setdefault("steps", []).append(step)
    return step


def _save_atomic(plan: dict) -> dict:
    canonical = plan_model.normalize(plan)
    path = plan_model.plan_path(canonical["task"])
    path.parent.mkdir(parents=True, exist_ok=True)
    atomic_io.atomic_write_json(path, canonical, indent=2, sort_keys=True)
    plan_model.write_active_checklist_projection(canonical)
    return canonical


def ensure_session_plan(
    task: str,
    *,
    goal: str = "Active session checklist",
    steps: list[dict] | None = None,
    now: float | None = None,
) -> dict:
    """Create plan if missing. Return normalized plan. Atomic."""
    name = _task(task)
    existing = plan_model.load(name)
    if existing is not None:
        return existing
    moment = _now(now)
    seed = steps if steps is not None else [plan_model.blank_step("s1", "Session started", "in_progress")]
    plan = plan_model.fresh_plan(name, list(seed), goal=goal, now=moment)
    saved = _save_atomic(plan)
    plan_model.seed_ledger(saved, now=moment)
    return saved


def record_delegation_start(
    task: str,
    step_id: str,
    title: str,
    *,
    note: str = "",
    now: float | None = None,
) -> dict:
    """Mark/create delegation step as in_progress. Atomic."""
    name = _task(task)
    plan = ensure_session_plan(name, now=now)
    plan = plan_model.project_status(name, plan_model.read_raw(name) or plan)
    step = _ensure_step(plan, step_id, title)
    if step.get("status") == "failed" or step.get("status") not in TERMINAL:
        step["status"] = "in_progress"
    if note:
        step["note"] = plan_model.collapse(note)
    moment = _now(now)
    plan = _save_atomic(plan)
    plan_model._status_row(name, step, now=moment)
    return plan_model.normalize(plan_model.project_status(name, plan_model.read_raw(name) or plan))


def record_delegation_end(
    task: str,
    step_id: str,
    *,
    status: str = "done",
    note: str = "",
    evidence: list[str] | None = None,
    now: float | None = None,
) -> dict:
    """Mark delegation step done/failed. Atomic."""
    if status not in DELEGATION_STATUSES:
        raise plan_model.PlanError([f"unknown status: {status}"])
    name = _task(task)
    plan = ensure_session_plan(name, now=now)
    plan = plan_model.project_status(name, plan_model.read_raw(name) or plan)
    step = _ensure_step(plan, step_id, step_id)
    step["status"] = status
    if note:
        step["note"] = plan_model.collapse(note)
    if evidence:
        built = [plan_model.build_evidence(spec) for spec in evidence]
        prior = step.get("evidence") or []
        seen = {
            (str(e.get("kind")), str(e.get("ref")), str(e.get("sha256") or ""))
            for e in prior
            if isinstance(e, dict)
        }
        merged = list(prior)
        for item in built:
            key = (str(item.get("kind")), str(item.get("ref")), str(item.get("sha256") or ""))
            if key not in seen:
                seen.add(key)
                merged.append(item)
        step["evidence"] = merged
    moment = _now(now)
    plan = _save_atomic(plan)
    plan_model._status_row(name, step, now=moment)
    return plan_model.normalize(plan_model.project_status(name, plan_model.read_raw(name) or plan))


def record_milestone_evidence(
    task: str,
    step_id: str,
    evidence: list[str] | str,
    *,
    note: str = "",
    now: float | None = None,
) -> dict:
    """Attach milestone evidence to a step without wiping status. Atomic."""
    name = _task(task)
    plan = ensure_session_plan(name, now=now)
    plan = plan_model.project_status(name, plan_model.read_raw(name) or plan)
    step = _ensure_step(plan, step_id, step_id)
    items = [evidence] if isinstance(evidence, str) else list(evidence)
    built = [plan_model.build_evidence(spec) for spec in items if str(spec).strip()]
    prior = step.get("evidence") or []
    seen = {(str(e.get("kind")), str(e.get("ref")), str(e.get("sha256") or "")) for e in prior if isinstance(e, dict)}
    merged = list(prior)
    for item in built:
        key = (str(item.get("kind")), str(item.get("ref")), str(item.get("sha256") or ""))
        if key not in seen:
            seen.add(key)
            merged.append(item)
    step["evidence"] = merged
    if note:
        step["note"] = plan_model.collapse(note)
    # don't downgrade done/failed; mark in_progress only if pending
    if step.get("status") not in TERMINAL:
        step["status"] = "in_progress"
    moment = _now(now)
    plan = _save_atomic(plan)
    plan_model._status_row(name, step, now=moment)
    return plan_model.normalize(plan_model.project_status(name, plan_model.read_raw(name) or plan))


def merge_todo_steps(existing: list[dict], folded: list[dict]) -> list[dict]:
    """Merge folded todo steps into existing plan steps.

    Preserves completed/terminal delegation steps that the folded payload
    doesn't know about. Updates matching steps from folded payload.
    """
    folded_ids = {str(step.get("id")) for step in folded if isinstance(step, dict)}
    merged: list[dict] = []
    # keep folded order/content for folded steps
    by_existing = {str(step.get("id")): step for step in existing if isinstance(step, dict)}
    for step in folded:
        sid = str(step.get("id"))
        old = by_existing.get(sid)
        if old and _is_delegation(old):
            # delegation step: preserve terminal status/evidence from existing
            if old.get("status") in TERMINAL:
                kept = dict(step)
                kept["status"] = old["status"]
                if old.get("evidence"):
                    kept["evidence"] = old["evidence"]
                if old.get("note") and not kept.get("note"):
                    kept["note"] = old["note"]
                kept["delegation"] = True
                merged.append(kept)
                continue
        merged.append(step)
    # append delegation steps missing from folded (especially completed ones)
    for step in existing:
        if not isinstance(step, dict):
            continue
        sid = str(step.get("id"))
        if sid in folded_ids:
            continue
        if _is_delegation(step):
            merged.append(step)
            continue
        # non-delegation step missing from folded: keep if terminal (don't lose history)
        if step.get("status") in TERMINAL:
            merged.append(step)
    return merged
