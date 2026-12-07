"""#625 SessionStart-only pane launch + #629 bidirectional hook dedupe burst."""

from __future__ import annotations

import importlib.util
import os
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _load(name: str, relative: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "harness" / relative)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_session_start_only_launches_plan_pane(monkeypatch, tmp_path):
    lifecycle = _load("ce_lifecycle_session_only", "hooks/lifecycle.py")
    seen = []
    monkeypatch.setattr(lifecycle, "_launch_plan_pane", lambda project: seen.append(project))
    monkeypatch.setenv("CHAOS_ENGINE_HOOK_EVENT", "SessionStart")
    lifecycle.session_start_context("token", "activation", project=tmp_path)
    assert seen == [tmp_path]


def test_subagent_start_never_launches_plan_pane(monkeypatch, tmp_path):
    lifecycle = _load("ce_lifecycle_no_subagent", "hooks/lifecycle.py")
    seen = []
    monkeypatch.setattr(lifecycle, "_launch_plan_pane", lambda project: seen.append(project))
    monkeypatch.setenv("CHAOS_ENGINE_HOOK_EVENT", "SubagentStart")
    lifecycle.session_start_context("token", "activation", project=tmp_path)
    assert seen == []


def test_user_prompt_submit_in_start_set():
    module = _load("ce_dedupe_start_set", "hooks/hook_dedupe.py")
    assert "UserPromptSubmit" in module._START_EVENTS


def test_start_burst_user_prompt_submit_bidirectional():
    module = _load("ce_dedupe_bidi", "hooks/hook_dedupe.py")
    with tempfile.TemporaryDirectory() as temporary:
        project = Path(temporary)
        digest = "digest-1"
        session_a = "sess-a"
        session_b = "sess-b"
        # SessionStart then UserPromptSubmit dedupes (forward).
        first = module.already_emitted(
            project, host="grok", event_name="SessionStart",
            session_id=session_a, tool_call_id=None, content_digest=digest,
        )
        assert first is False
        forward = module.already_emitted(
            project, host="grok", event_name="UserPromptSubmit",
            session_id=session_a, tool_call_id=None, content_digest=digest,
        )
        assert forward is True
        # UserPromptSubmit then SessionStart dedupes (reverse).
        reverse_first = module.already_emitted(
            project, host="grok", event_name="UserPromptSubmit",
            session_id=session_b, tool_call_id=None, content_digest=digest,
        )
        assert reverse_first is False
        reverse = module.already_emitted(
            project, host="grok", event_name="SessionStart",
            session_id=session_b, tool_call_id=None, content_digest=digest,
        )
        assert reverse is True
        # A different session is not deduped.
        other = module.already_emitted(
            project, host="grok", event_name="SessionStart",
            session_id="sess-c", tool_call_id=None, content_digest=digest,
        )
        assert other is False


def test_project_layer_records_start_dedupe_without_user_layer(monkeypatch, tmp_path):
    monkeypatch.delenv("CHAOS_ENGINE_HOOK_LAYER", raising=False)
    lifecycle = _load("ce_lifecycle_project_dedupe", "hooks/lifecycle.py")
    output = {"additionalContext": "x"}
    bare = {"cwd": str(tmp_path)}
    assert lifecycle._deduped_start(bare, "SessionStart", "claude", output) is False
    assert lifecycle._deduped_start(bare, "SessionStart", "claude", output) is False
    event = {"session_id": "sess-1", "cwd": str(tmp_path)}
    assert lifecycle._deduped_start(event, "SessionStart", "claude", output) is False
    assert lifecycle._deduped_start(event, "SessionStart", "claude", output) is False
    assert lifecycle._deduped_start(event, "UserPromptSubmit", "claude", output) is False
    monkeypatch.setenv("CHAOS_ENGINE_HOOK_LAYER", "user")
    assert lifecycle._deduped_start(event, "SessionStart", "claude", output) is True
    assert lifecycle._deduped_start(bare, "SessionStart", "claude", output) is True


def test_project_layer_records_tool_call_dedupe_without_user_layer(monkeypatch, tmp_path):
    monkeypatch.delenv("CHAOS_ENGINE_HOOK_LAYER", raising=False)
    lifecycle = _load("ce_lifecycle_project_tool", "hooks/lifecycle.py")
    event = {"tool_call_id": "call-1", "session_id": "sess", "cwd": str(tmp_path)}
    assert lifecycle._deduped_tool_call(event, "PreToolUse", "claude") is False
    assert lifecycle._deduped_tool_call(event, "PreToolUse", "claude") is True
