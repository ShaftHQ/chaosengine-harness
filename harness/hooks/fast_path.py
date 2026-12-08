"""Cheap PreToolUse decisions that return before the heavy hook stacks load."""

from __future__ import annotations

import json
from pathlib import Path

_SECRET = (
    ".env",
    "id_rsa",
    "id_ed25519",
    "credentials",
    "secrets.properties",
    ".pem",
    ".key",
)
_DUMP_BYTES = 8192
_ANY_BYTES = 262144
_DUMP_SUFFIXES = frozenset({".html", ".xml", ".log", ".har"})
_RANGE_KEYS = frozenset({
    "offset",
    "limit",
    "start_line",
    "end_line",
    "startLine",
    "endLine",
})


def _payload(raw: str) -> dict | None:
    text = (raw or "").strip()
    if not text:
        return None
    try:
        payload = json.loads(text)
    except json.JSONDecodeError:
        return None
    return payload if isinstance(payload, dict) else None


def safe_read(payload: dict, cwd: Path | None = None) -> bool:
    """True for one in-repo Read whose path is not a secret file."""
    event = str(payload.get("hook_event_name") or payload.get("hookEventName") or "")
    if event not in {"PreToolUse", "pretooluse"}:
        return False
    tool = str(payload.get("tool_name") or payload.get("toolName") or "").casefold()
    if tool != "read":
        return False
    tool_input = payload.get("tool_input") or payload.get("toolInput") or {}
    if not isinstance(tool_input, dict):
        return False
    raw_path = tool_input.get("file_path") or tool_input.get("path") or ""
    if not isinstance(raw_path, str) or not raw_path.strip():
        return False
    path = Path(raw_path)
    if path.is_absolute() or ".." in path.parts:
        return False
    folded = path.as_posix().casefold()
    if folded.endswith("skill.md"):
        return False
    if any(token in folded for token in _SECRET):
        return False
    root = Path.cwd() if cwd is None else cwd
    target = root / path
    if not target.is_file():
        return False
    if any(key in tool_input for key in _RANGE_KEYS):
        return True
    try:
        size = target.stat().st_size
    except OSError:
        return False
    if target.suffix.casefold() in _DUMP_SUFFIXES and size >= _DUMP_BYTES:
        return False
    return size < _ANY_BYTES


def handled(raw: str, cwd: Path | None = None) -> bool:
    payload = _payload(raw)
    return bool(payload and safe_read(payload, cwd))
