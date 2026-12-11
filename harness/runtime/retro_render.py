#!/usr/bin/env python3
"""Quantum Mandate 8-state terminal UI renderer for retrospectives (#787 BUG-10)."""

from __future__ import annotations

import json
import os
import sys
import textwrap
from pathlib import Path
from typing import Any

_DIR = str(Path(__file__).resolve().parent)
if _DIR not in sys.path:
    sys.path.insert(0, _DIR)

import ce_ui  # noqa: E402

_POLARITY_BADGE = {"STOP": "■ STOP ", "START": "▲ START", "KEEP": "● KEEP "}
_ALLOWED_STATES = frozenset(
    {"default", "loading", "empty", "error", "offline", "disabled", "partial", "permission-denied"}
)


def _clamp(line: str, limit: int) -> str:
    if limit <= 4:
        return line[:limit]
    if len(line) <= limit:
        return line
    return line[: limit - 1] + "…"


def _detect_mode(caps: ce_ui.Capabilities, *, mode: str | None = None, environ: dict[str, str] | None = None) -> str:
    if mode in {"tty", "log", "json", "quiet"}:
        return mode
    return ce_ui.select_mode(sys.stdout, tty=caps.tty, environ=environ)


def render_retro_card(
    payload: dict[str, Any],
    *,
    state: str = "default",
    caps: ce_ui.Capabilities | None = None,
    mode: str | None = None,
    environ: dict[str, str] | None = None,
) -> str:
    """Render retrospective persistence receipt in wide, compact, log, json, or quiet mode."""
    ui_state = state if state in _ALLOWED_STATES else "default"
    env = os.environ if environ is None else environ
    active_caps = caps if caps is not None else ce_ui.detect_capabilities(sys.stdout, environ=env)
    active_mode = _detect_mode(active_caps, mode=mode, environ=env)

    if active_mode == "json":
        out = {"state": ui_state, **payload}
        return json.dumps(out, indent=2, sort_keys=True) + "\n"

    if active_mode == "quiet":
        quarantined = [m for m in (payload.get("memories") or []) if m.get("status") == "quarantined"]
        if ui_state in {"error", "permission-denied"} or quarantined:
            msg = payload.get("error") or f"{len(quarantined)} rule(s) auto-quarantined"
            return f"[retro:{ui_state}] {msg}\n"
        return ""

    if ui_state == "loading":
        if active_mode != "tty":
            return ""
        return "Consolidating retrospective memories & upstream candidates...\n"

    cols = max(24, int(active_caps.width or 80))
    max_w = max(20, cols - 1)
    episode = payload.get("episode") or {}
    ep_id = str(episode.get("id") or payload.get("episode_id") or "EP-none")
    surprise = str(episode.get("surprise_quadrant") or payload.get("surprise_quadrant") or "CS")
    loop_depth = str(episode.get("loop_depth") or payload.get("loop_depth") or "single-loop").upper()
    memories = list(payload.get("memories") or [])
    pending = list(payload.get("pending") or [])
    superseded = list(payload.get("superseded") or [])
    digest_bytes = int(payload.get("digest_bytes") or 0)
    slots_used = int(payload.get("active_experiments") or 0)

    if active_mode == "log" or active_caps.color in {"", "none"} and not active_caps.tty:
        lines: list[str] = []
        if ui_state in {"error", "permission-denied", "disabled", "empty", "offline", "partial"}:
            detail = str(payload.get("message") or payload.get("error") or ui_state)
            lines.append(_clamp(f"[retro:{ui_state}] {detail}", max_w))
        for mem in memories:
            lines.append(
                _clamp(
                    f"[retro:saved] id={mem.get('id')} polarity={mem.get('polarity')} "
                    f"scope={mem.get('scope')} status={mem.get('status')} text={mem.get('text')}",
                    max_w,
                )
            )
        for apr in pending:
            lines.append(
                _clamp(
                    f"[retro:pending] id={apr.get('id')} kind={apr.get('candidate_kind')} "
                    f"title={apr.get('title')}",
                    max_w,
                )
            )
        if not lines:
            lines.append(_clamp(f"[retro:{ui_state}] episode={ep_id} memories=0 pending=0", max_w))
        return "\n".join(lines) + "\n"

    # TTY wide (>= 80) or compact (44-79)
    if ui_state == "error":
        err = str(payload.get("error") or "Missing required retrospective sections.")
        body = [
            f"RETROSPECTIVE ERROR ({err})",
            "Minimal valid template:",
            "What happened: <summary> | Why: <cause>",
            "Keep: <habit> | Stop: <anti-pattern> | Start: <experiment>",
            "Next action: <step> | ## Enhancements: - awaiting approval: <draft> or - nothing actionable",
        ]
        return "\n".join(_clamp(ln, max_w) for ln in body) + "\n"

    if ui_state == "disabled":
        return _clamp("[retro:disabled] CHAOSENGINE_RETRO_MEMORY=0 — persistence opted out.", max_w) + "\n"

    if ui_state == "permission-denied":
        path_hint = str(payload.get("path") or ".chaos-engine-state/retro")
        return (
            _clamp(f"[retro:permission-denied] Cannot write {path_hint}.", max_w)
            + "\n"
            + _clamp("Fix directory permissions or switch to `--scope user`.", max_w)
            + "\n"
        )

    if ui_state == "empty" and not memories and not pending:
        return (
            _clamp(
                f"RETROSPECTIVE {ep_id}: 0 new memories · {slots_used}/3 experiments · 0 pending approvals",
                max_w,
            )
            + "\n"
        )

    header_badge = " [PARTIAL SYNC]" if ui_state == "partial" else (" [OFFLINE QUEUED]" if ui_state == "offline" else "")
    title = f"CHAOSENGINE RETROSPECTIVE {ep_id} · {surprise}{header_badge}"

    content: list[str] = [f"Loop Depth: {loop_depth} · Experiments: {slots_used}/3"]
    if memories:
        content.append("CARRY-OVER MEMORIES:")
        for mem in memories:
            badge = _POLARITY_BADGE.get(str(mem.get("polarity") or ""), "· RULE ")
            mid = str(mem.get("id") or "RET-?")
            st = str(mem.get("status") or "active")
            wt = int(mem.get("weight") or 1)
            txt = str(mem.get("text") or "")
            content.append(f"{badge} [{mid}] {st} w={wt}: {txt}")
    for sup in superseded:
        content.append(f"✕ SUPERSEDED [{sup.get('id')}] -> {sup.get('superseded_by')}")
    if pending:
        content.append(f"UPSTREAM & PENDING APPROVALS ({len(pending)}):")
        for apr in pending:
            content.append(f"⏳ [{apr.get('id')}] {apr.get('portability_class')} -> {apr.get('title')}")
        try:
            import retro_ledger as _rl  # local runtime sibling

            cli_hint = _rl._tool_cli_hint(None)
        except Exception:
            cli_hint = "harness/tool.py" if (Path.cwd() / "harness" / "tool.py").is_file() and not (Path.cwd() / ".chaos-engine" / "tool.py").is_file() else ".chaos-engine/tool.py"
        content.append(f"Approve: python3 {cli_hint} retro approve {pending[0].get('id')}")
    content.append(f"Wake-Up Digest: {digest_bytes}/320 B · L1 Growth: +0 B")

    if cols >= 80 and active_caps.unicode:
        inner_w = min(max_w - 4, 86)
        top = f"╭─ {_clamp(title, inner_w)} "
        top = top + "─" * max(1, inner_w + 3 - len(top)) + "╮"
        bot = "╰" + "─" * (inner_w + 2) + "╯"
        rows = [_clamp(top, max_w)]
        for raw in content:
            for wrapped in textwrap.wrap(raw, width=inner_w) or [""]:
                rows.append(_clamp(f"│ {wrapped.ljust(inner_w)} │", max_w))
        rows.append(_clamp(bot, max_w))
        return "\n".join(rows) + "\n"

    # Compact / ASCII fallback (< 80 cols or unicode=False): 2-space indented keylines
    rows = [_clamp(title, max_w)]
    for raw in content:
        for wrapped in textwrap.wrap(raw, width=max(16, max_w - 2)) or [""]:
            rows.append(_clamp(f"  {wrapped}", max_w))
    return "\n".join(rows) + "\n"
