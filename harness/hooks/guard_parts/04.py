"""Third-read hint. The loader evals this into the guard module after part 03."""

from __future__ import annotations

if "_post_tool_activity" not in globals():
    raise RuntimeError("04.py cannot see _post_tool_activity")

_post_tool_activity_previous = _post_tool_activity
_read_dedupe = _load_sibling("read_dedupe")


def _post_tool_activity(event, event_name, commands, session_id, receipt_command, mutation):
    _post_tool_activity_previous(event, event_name, commands, session_id, receipt_command, mutation)
    if _read_dedupe is None or event_name != "PostToolUse" or receipt_command:
        return
    hint = _read_dedupe.hint_from_hook(event if isinstance(event, dict) else {}, str(session_id or ""))
    if hint:
        print(json.dumps({"additionalContext": hint}))
