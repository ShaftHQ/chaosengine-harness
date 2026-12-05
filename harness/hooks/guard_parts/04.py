"""Third-read hint. The loader evals this into the guard module after part 03."""

from __future__ import annotations

if "_post_tool_activity" not in globals():
    raise RuntimeError("04.py cannot see _post_tool_activity")

_post_tool_activity_previous = _post_tool_activity
_run_event_previous = _run_event
_read_dedupe = _load_sibling("read_dedupe")


def _json_objects(rendered: str) -> list[dict] | None:
    text = rendered.strip()
    if not text:
        return []
    decoder = json.JSONDecoder()
    index = 0
    found: list[dict] = []
    size = len(text)
    while index < size:
        while index < size and text[index].isspace():
            index += 1
        if index >= size:
            break
        try:
            value, end = decoder.raw_decode(text, index)
        except json.JSONDecodeError:
            return None
        if not isinstance(value, dict):
            return None
        found.append(value)
        index = end
    return found


def _coalesce_stdout(rendered: str) -> str:
    """run_hook_protocol json.loads one object. A second print drops every note."""
    found = _json_objects(rendered)
    if not found or len(found) == 1:
        return rendered
    merged: dict = {}
    contexts: list[str] = []
    for item in found:
        for key, value in item.items():
            if key == "additionalContext" and isinstance(value, str) and value.strip():
                contexts.append(value.strip())
                continue
            merged.setdefault(key, value)
    if contexts:
        merged["additionalContext"] = "\n".join(contexts)
    return json.dumps(merged) + "\n"


def _append_context(rendered: str, hint: str) -> str:
    found = _json_objects(rendered)
    if found is None:
        return json.dumps({"additionalContext": f"{rendered.strip()}\n{hint}"}) + "\n"
    payload = dict(found[0]) if len(found) == 1 else {}
    if len(found) > 1:
        rendered = _coalesce_stdout(rendered)
        parsed = _json_objects(rendered)
        payload = dict(parsed[0]) if parsed else {}
    existing = payload.get("additionalContext")
    if isinstance(existing, str) and existing.strip():
        payload["additionalContext"] = f"{existing.rstrip()}\n{hint}"
    else:
        payload["additionalContext"] = hint
    return json.dumps(payload) + "\n"


def _post_tool_activity(event, event_name, commands, session_id, receipt_command, mutation):
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        _post_tool_activity_previous(event, event_name, commands, session_id, receipt_command, mutation)
    rendered = buffer.getvalue()
    hint = ""
    if _read_dedupe is not None and event_name == "PostToolUse" and not receipt_command:
        hint = _read_dedupe.hint_from_hook(event if isinstance(event, dict) else {}, str(session_id or ""))
    if hint:
        rendered = _append_context(rendered, hint)
    if rendered:
        sys.stdout.write(rendered)


def _run_event(event, host):
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        result = _run_event_previous(event, host)
    rendered = _coalesce_stdout(buffer.getvalue())
    if rendered:
        sys.stdout.write(rendered)
    return result
