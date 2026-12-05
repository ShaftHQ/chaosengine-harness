#!/usr/bin/env python3
"""Opt-in sticky GitHub comment for one live plan. Off unless the owner enables it."""

from __future__ import annotations

import json
import re
import subprocess
import sys
import time
from pathlib import Path

_DIR = str(Path(__file__).resolve().parent)
if _DIR not in sys.path:
    sys.path.insert(0, _DIR)

import content_scan_preflight  # noqa: E402
import install_config  # noqa: E402
import plan_render  # noqa: E402
import secret_guard  # noqa: E402
from client_name_scrub import load_denylist  # noqa: E402

RATE_S = 60
_PRICE = re.compile(
    r"\$\s?\d[\d,]*(?:\.\d+)?|\b\d[\d,]*(?:\.\d+)?\s?(?:USD|EUR|GBP)\b",
    re.IGNORECASE,
)
_NUMBER = re.compile(r"(?:#|/(?:pull|issues)/)(\d+)\b")


def comment_marker(task: str) -> str:
    return f"<!-- ce-plan:{task} -->"


def linked_number(plan: dict) -> str | None:
    """Return the PR or issue number stored on plan evidence, if one is linked."""
    for step in plan.get("steps") or []:
        for item in step.get("evidence") or []:
            if str(item.get("kind") or "") not in {"pr", "url"}:
                continue
            ref = str(item.get("ref") or "").strip()
            if ref.isdigit():
                return ref
            match = _NUMBER.search(ref)
            if match:
                return match.group(1)
    return None


def render_comment(plan: dict) -> str:
    task = str(plan.get("task") or "")
    markdown = plan_render.render(plan, "md").rstrip()
    chart = plan_render.render(plan, "mermaid").rstrip()
    return f"{markdown}\n\n```mermaid\n{chart}\n```\n{comment_marker(task)}\n"


def scrub_text(text: str, denylist: tuple[str, ...]) -> str:
    raw = secret_guard.ASSIGNMENT.sub(b"[redacted]", text.encode("utf-8"))
    raw = secret_guard.TOKEN.sub(b"[redacted]", raw)
    cleaned = raw.decode("utf-8", errors="replace")
    for token in denylist:
        if token:
            cleaned = content_scan_preflight.token_pattern(token).sub("[redacted]", cleaned)
    return _PRICE.sub("[redacted]", cleaned)


def sticky_enabled(root: Path) -> bool:
    resolved = install_config.resolve_config(root, environ={})
    return bool(resolved.values.get("plan.sticky_comment"))


def _state_path(root: Path) -> Path:
    return root / ".chaos-engine-state" / "plan-sticky.json"


def _load_state(root: Path) -> dict:
    path = _state_path(root)
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {"tasks": {}}
    if not isinstance(payload, dict) or not isinstance(payload.get("tasks"), dict):
        return {"tasks": {}}
    return payload


def _save_state(root: Path, payload: dict) -> None:
    path = _state_path(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def _default_runner(argv: list[str], cwd: Path):
    return subprocess.run(  # nosec B603 - fixed gh argv, no shell
        argv,
        cwd=cwd,
        capture_output=True,
        text=True,
        check=False,
    )


def _comments(stdout: str) -> list[dict]:
    text = (stdout or "").strip()
    if not text:
        return []
    try:
        payload = json.loads(text)
    except json.JSONDecodeError:
        payload = []
        decoder = json.JSONDecoder()
        index = 0
        while index < len(text):
            while index < len(text) and text[index].isspace():
                index += 1
            if index >= len(text):
                break
            item, index = decoder.raw_decode(text, index)
            if isinstance(item, list):
                payload.extend(item)
            elif isinstance(item, dict):
                payload.append(item)
    if isinstance(payload, dict):
        payload = payload.get("comments") or []
    if not isinstance(payload, list):
        return []
    return [item for item in payload if isinstance(item, dict)]


def publish(
    plan: dict,
    *,
    root: Path,
    runner=None,
    now: float | None = None,
    enabled: bool | None = None,
    denylist: tuple[str, ...] | None = None,
    target: str | None = None,
) -> dict[str, str]:
    """Edit one sticky comment, or skip. Never raises for a GitHub failure."""
    if enabled is None:
        enabled = sticky_enabled(root)
    if not enabled:
        return {"status": "disabled"}
    moment = time.time() if now is None else now
    task = str(plan.get("task") or "")
    state = _load_state(root)
    prior = state["tasks"].get(task) if isinstance(state["tasks"].get(task), dict) else {}
    last = prior.get("at")
    if isinstance(last, (int, float)) and moment - float(last) < RATE_S:
        return {"status": "rate-limited"}
    number = target or linked_number(plan)
    if not number:
        return {
            "status": "unlinked",
            "warning": "plan-sticky: skipped; the plan has no linked pull request or issue",
        }
    names = load_denylist(root) if denylist is None else denylist
    body = scrub_text(render_comment(plan), tuple(names))
    run = runner or _default_runner
    try:
        repo = run(["gh", "repo", "view", "--json", "nameWithOwner", "-q", ".nameWithOwner"], root)
    except OSError:
        return {"status": "skipped", "warning": "plan-sticky: skipped; gh is not available"}
    if getattr(repo, "returncode", 1) != 0:
        return {"status": "skipped", "warning": "plan-sticky: skipped; gh is not authenticated"}
    slug = str(repo.stdout or "").strip()
    if not slug or "/" not in slug:
        return {"status": "skipped", "warning": "plan-sticky: skipped; gh is not authenticated"}
    listed = run(["gh", "api", "--paginate", f"repos/{slug}/issues/{number}/comments"], root)
    if getattr(listed, "returncode", 1) != 0:
        return {"status": "skipped", "warning": "plan-sticky: skipped; gh is not authenticated"}
    marker = comment_marker(task)
    existing = next(
        (item for item in _comments(listed.stdout) if marker in str(item.get("body") or "")),
        None,
    )
    if existing is not None:
        comment_id = str(existing.get("id") or "")
        argv = [
            "gh",
            "api",
            "--method",
            "PATCH",
            f"repos/{slug}/issues/comments/{comment_id}",
            "--raw-field",
            f"body={body}",
        ]
        status = "updated"
    else:
        argv = [
            "gh",
            "api",
            "--method",
            "POST",
            f"repos/{slug}/issues/{number}/comments",
            "--raw-field",
            f"body={body}",
        ]
        status = "created"
    wrote = run(argv, root)
    if getattr(wrote, "returncode", 1) != 0:
        return {"status": "skipped", "warning": "plan-sticky: skipped; gh is not authenticated"}
    comment_id = str((existing or {}).get("id") or "")
    if status == "created":
        try:
            comment_id = str(json.loads(wrote.stdout or "{}").get("id") or "")
        except json.JSONDecodeError:
            comment_id = ""
    state["tasks"][task] = {"at": moment, "comment_id": comment_id, "number": number}
    _save_state(root, state)
    return {"status": status}


def after_change(plan: dict, *, root: Path) -> None:
    """Plan commands call this after a local save. A skip does not fail the plan."""
    try:
        result = publish(plan, root=root)
    except Exception as exc:  # noqa: BLE001 - the plan save already succeeded
        print(f"plan-sticky: skipped ({exc})", file=sys.stderr)
        return
    warning = result.get("warning")
    if warning:
        print(warning, file=sys.stderr)
