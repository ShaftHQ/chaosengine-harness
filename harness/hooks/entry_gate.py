#!/usr/bin/env python3
"""ChaosEngine entry gate: session injection plus entrypoint ack before mutations."""

from __future__ import annotations

import hashlib
import json
import os
import re
import time
from pathlib import Path

STATE_VERSION = 1
STATE_DIR_NAME = "sessions"
ENTRY_SUFFIX = ".entry.json"
DEFAULT_ACTIVE_PILLARS = (
    "caveman=ultra",
    "ponytail=ultra",
    "radio-silence",
    "graphify",
    "mempalace",
    "memory",
)

PROTECTED_TOOL_NAMES = frozenset({"entry", "retrieve", "brain", "graphify", "memory", "plan"})
READ_ONLY_TOOL_NAMES = frozenset(
    {"read", "readfile", "view", "list", "glob", "grep", "search", "find", "ls", "cat", "notebookread"}
)
MUTATING_TOOL_NAMES = frozenset(
    {
        "write",
        "writefile",
        "edit",
        "editfile",
        "multiedit",
        "applypatch",
        "patch",
        "strreplace",
        "creat",
        "createfile",
        "delete",
        "remove",
        "move",
        "copy",
        "drop",
        "push",
        "commit",
        "bash",
        "shell",
        "exec",
        "runcmd",
        "run",
        "apply",
    }
)
DENY_REASON = "entry gate: mutating tool blocked before session entry injection and entrypoint ack"


def session_hash(session_id: str) -> str:
    digest = hashlib.sha256(str(session_id or "").strip().encode("utf-8")).hexdigest()
    return digest[:24]


def entry_state_path(root: Path | None, session_id: str) -> Path:
    base = Path(root) if root is not None else Path.cwd()
    return base / ".chaos-engine-state" / STATE_DIR_NAME / f"{session_hash(session_id)}{ENTRY_SUFFIX}"


def _canonical(tool_name: str) -> str:
    return re.sub(r"[^a-z]", "", str(tool_name or "").casefold())


def default_entry_state(session_id: str, now: float | None = None) -> dict:
    return {
        "schemaVersion": STATE_VERSION,
        "sessionId": str(session_id or ""),
        "injected": False,
        "acked": False,
        "activePillars": [],
        "updatedAt": float(time.time() if now is None else now),
    }


def load_entry_state(root: Path | None, session_id: str, now: float | None = None) -> dict:
    state = default_entry_state(session_id, now=now)
    path = entry_state_path(root, session_id)
    if not path.is_file():
        return state
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return state
    if not isinstance(payload, dict):
        return state
    state["injected"] = bool(payload.get("injected"))
    state["acked"] = bool(payload.get("acked"))
    raw_pillars = payload.get("activePillars")
    if isinstance(raw_pillars, list):
        state["activePillars"] = [
            str(item) for item in raw_pillars if isinstance(item, str) and item.strip()
        ]
    updated = payload.get("updatedAt")
    if isinstance(updated, (int, float)) and not isinstance(updated, bool):
        state["updatedAt"] = float(updated)
    return state


def _write_entry_state(path: Path, state: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f"{path.name}.tmp.{os.getpid()}")
    temporary.write_text(json.dumps(state, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    os.replace(temporary, path)


def mark_session_injected(
    session_id: str,
    *,
    root: Path | None = None,
    now: float | None = None,
    active_pillars: tuple[str, ...] | list[str] | None = None,
) -> dict:
    state = load_entry_state(root, session_id, now=now)
    state["injected"] = True
    state["acked"] = False
    if active_pillars is not None:
        state["activePillars"] = [str(item) for item in active_pillars if str(item).strip()]
    elif not state.get("activePillars"):
        state["activePillars"] = list(DEFAULT_ACTIVE_PILLARS)
    state["updatedAt"] = float(time.time() if now is None else now)
    _write_entry_state(entry_state_path(root, session_id), state)
    return state


def mark_entrypoint_acked(session_id: str, *, root: Path | None = None, now: float | None = None) -> dict:
    state = load_entry_state(root, session_id, now=now)
    state["injected"] = True
    state["acked"] = True
    state["updatedAt"] = float(time.time() if now is None else now)
    _write_entry_state(entry_state_path(root, session_id), state)
    return state


_MUTATION_MARKER = re.compile(
    r"\b(?:write|writefile|edit|editfile|multiedit|multiedit|applypatch|patch|strreplace|creat|create|"
    r"delete|remove|move|copy|drop|push|commit|deploy|destroy|truncate|chmod|chown|mkdir|touch|rm|mv|cp|"
    r"tee|apply|insert|update|replace|install|uninstall|reload|restart|kill|halt|wipe|clean|fetch|pull|push)\b"
)
_SHELL_LIKE = frozenset({"bash", "shell", "exec", "runcmd", "run", "terminal", "console"})


def _mutating(canonical: str, tool_input: object) -> bool:
    if canonical in _SHELL_LIKE:
        text = tool_input if isinstance(tool_input, str) else json.dumps(tool_input, ensure_ascii=False)
        return bool(_MUTATION_MARKER.search(str(text or "").casefold()))
    return canonical in MUTATING_TOOL_NAMES


def check_pretool(
    tool_name: str,
    tool_input: object = None,
    *,
    session_id: str = "",
    root: Path | None = None,
    now: float | None = None,
) -> str | None:
    """Return a denial reason for a mutating tool call before injection and entrypoint ack.

    A blank session id is not denied. Ack cannot be stored without one.
    """
    canonical = _canonical(tool_name)
    if not canonical or canonical in PROTECTED_TOOL_NAMES or canonical in READ_ONLY_TOOL_NAMES:
        return None
    if not _mutating(canonical, tool_input):
        return None
    if not str(session_id or "").strip():
        return None
    state = load_entry_state(root, session_id, now=now)
    if state.get("injected") and state.get("acked"):
        return None
    return f"{DENY_REASON} (tool {canonical})"
