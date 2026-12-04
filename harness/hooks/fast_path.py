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
    if any(token in folded for token in _SECRET):
        return False
    root = Path.cwd() if cwd is None else cwd
    target = root / path
    return target.is_file()


def handled(raw: str, cwd: Path | None = None) -> bool:
    payload = _payload(raw)
    return bool(payload and safe_read(payload, cwd))
