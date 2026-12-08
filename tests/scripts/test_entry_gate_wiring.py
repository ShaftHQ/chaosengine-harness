"""SessionStart pillars and entry_gate wired through lifecycle and guard_parts/00 (#629)."""

from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _load(name: str, relative: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / relative)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_session_start_marks_injected_and_names_contract_without_brain_map(monkeypatch, tmp_path):
    lifecycle = _load("ce_q_lifecycle", "harness/hooks/lifecycle.py")
    gate = _load("ce_q_gate", "harness/hooks/entry_gate.py")
    monkeypatch.setenv("CHAOS_ENGINE_HOOK_EVENT", "SessionStart")
    monkeypatch.setattr(lifecycle, "_launch_plan_pane", lambda project: None)
    text = lifecycle.session_start_context("token", "activation", session_id="sess-q", project=tmp_path)
    state = gate.load_entry_state(tmp_path, "sess-q")
    assert state["injected"] is True
    assert state["acked"] is False
    assert "caveman=ultra" in text and "ponytail=ultra" in text
    assert "radio silence" in text
    assert "MemPalace" in text and "Graphify" in text
    assert "brain-map" in text


def test_subagent_start_marks_injected_without_pane(monkeypatch, tmp_path):
    lifecycle = _load("ce_q_lifecycle_sub", "harness/hooks/lifecycle.py")
    gate = _load("ce_q_gate_sub", "harness/hooks/entry_gate.py")
    seen = []
    monkeypatch.setattr(lifecycle, "_launch_plan_pane", lambda project: seen.append(project))
    monkeypatch.setenv("CHAOS_ENGINE_HOOK_EVENT", "SubagentStart")
    lifecycle.session_start_context("token", "activation", session_id="sess-sub", project=tmp_path)
    assert seen == []
    assert gate.load_entry_state(tmp_path, "sess-sub")["injected"] is True


def test_post_tool_acks_skill_read_and_tool_entry(tmp_path):
    guard = _load("ce_q_guard", "harness/hooks/guard.py")
    gate = _load("ce_q_gate_ack", "harness/hooks/entry_gate.py")
    skill = {
        "hook_event_name": "PostToolUse",
        "session_id": "sess-ack",
        "cwd": str(tmp_path),
        "tool_name": "Read",
        "tool_input": {"file_path": "harness/skills/chaos-engine/SKILL.md"},
    }
    guard.note_entrypoint_ack(skill, "PostToolUse")
    assert gate.load_entry_state(tmp_path, "sess-ack")["acked"] is True
    entry = {
        "hook_event_name": "PostToolUse",
        "session_id": "sess-entry",
        "cwd": str(tmp_path),
        "tool_name": "Bash",
        "tool_input": {"command": "python3 tool.py entry --full"},
    }
    guard._open_pr_pretool(entry, "PostToolUse", ("python3 tool.py entry --full",))
    assert gate.load_entry_state(tmp_path, "sess-entry")["acked"] is True


def test_pretool_blocks_mutation_until_acked_and_spares_reads(tmp_path):
    guard = _load("ce_q_guard_pre", "harness/hooks/guard.py")
    gate = _load("ce_q_gate_pre", "harness/hooks/entry_gate.py")
    edit = {
        "hook_event_name": "PreToolUse",
        "session_id": "sess-block",
        "cwd": str(tmp_path),
        "tool_name": "Edit",
        "tool_input": {"file_path": "harness/hooks/lifecycle.py"},
    }
    reason, _note = guard._open_pr_pretool(edit, "PreToolUse", ())
    assert reason and "entry gate" in reason
    read = dict(edit, tool_name="Read", tool_input={"file_path": "README.md"})
    assert guard.entry_gate_pretool_reason(read, "PreToolUse") == ""
    for tool in ("entry", "retrieve", "brain", "graphify", "memory", "plan"):
        event = dict(edit, tool_name=tool, tool_input={})
        assert guard.entry_gate_pretool_reason(event, "PreToolUse") == ""
    bash = dict(edit, tool_name="Bash", tool_input={"command": "python3 tool.py entry"})
    assert guard.entry_gate_pretool_reason(bash, "PreToolUse") == ""
    gate.mark_session_injected("sess-block", root=tmp_path)
    still, _note = guard._open_pr_pretool(edit, "PreToolUse", ())
    assert still
    gate.mark_entrypoint_acked("sess-block", root=tmp_path)
    cleared, _note = guard._open_pr_pretool(edit, "PreToolUse", ())
    assert cleared == ""


def test_bootstrap_deny_beats_unacked_entry_gate(tmp_path):
    guard = _load("ce_q_guard_bootstrap_first", "harness/hooks/guard.py")
    event = {
        "hook_event_name": "PreToolUse",
        "cwd": str(tmp_path),
        "session_id": "sess-unacked",
        "tool_name": "Write",
        "tool_input": {"path": "installer/bootstrap.py"},
    }
    reason, _note = guard._open_pr_pretool(event, "PreToolUse", ())
    assert reason and "bootstrap_parts" in reason
    assert "entry gate" not in reason


def test_blank_session_pretool_does_not_deny(tmp_path):
    guard = _load("ce_q_guard_blank", "harness/hooks/guard.py")
    edit = {
        "hook_event_name": "PreToolUse",
        "cwd": str(tmp_path),
        "tool_name": "Edit",
        "tool_input": {"file_path": "a.py"},
    }
    assert guard.entry_gate_pretool_reason(edit, "PreToolUse") == ""
    reason, _note = guard._open_pr_pretool(edit, "PreToolUse", ())
    assert "entry gate" not in (reason or "")
    blank = dict(edit, session_id="   ")
    assert guard.entry_gate_pretool_reason(blank, "PreToolUse") == ""
    named = dict(edit, session_id="sess-still-closed")
    closed = guard.entry_gate_pretool_reason(named, "PreToolUse")
    assert closed and "entry gate" in closed


def test_brain_map_present_still_lists_query(monkeypatch, tmp_path):
    lifecycle = _load("ce_q_lifecycle_map", "harness/hooks/lifecycle.py")
    state = tmp_path / ".chaos-engine-state"
    state.mkdir()
    (state / "brain-map.md").write_text("symbol: Widget\n", encoding="utf-8")
    monkeypatch.setenv("CHAOS_ENGINE_HOOK_EVENT", "SessionStart")
    monkeypatch.setattr(lifecycle, "_launch_plan_pane", lambda project: None)
    text = lifecycle.session_start_context("token", "activation", session_id="sess-map", project=tmp_path)
    assert "symbol: Widget" in text
    assert "tool.py brain explain" in text


def test_entry_gate_antigravity_windows_and_fast_path_parity(monkeypatch, tmp_path):
    fast_path = _load("ce_q_fast_path", "harness/hooks/fast_path.py")
    guard = _load("ce_q_guard_agy", "harness/hooks/guard.py")
    gate = _load("ce_q_gate_agy", "harness/hooks/entry_gate.py")
    lifecycle = _load("ce_q_lifecycle_agy", "harness/hooks/lifecycle.py")
    (tmp_path / ".git").mkdir()
    skill_file = tmp_path / "harness" / "skills" / "chaos-engine" / "SKILL.md"
    skill_file.parent.mkdir(parents=True)
    skill_file.write_text("# skill\n", encoding="utf-8")
    assert fast_path.safe_read(
        {"hook_event_name": "PreToolUse", "tool_name": "Read", "tool_input": {"file_path": "harness/skills/chaos-engine/SKILL.md"}},
        cwd=tmp_path,
    ) is False

    # Denied PreToolUse must never stamp ack even if SKILL.md is mentioned.
    denied = {
        "hook_event_name": "PreToolUse",
        "session_id": "sess-deny",
        "cwd": str(tmp_path),
        "tool_name": "Write",
        "tool_input": {"path": "installer/bootstrap.py", "content": "SKILL.md"},
    }
    reason, _ = guard._open_pr_pretool(denied, "PreToolUse", ())
    assert reason and gate.load_entry_state(tmp_path, "sess-deny")["acked"] is False

    # PreToolUse read_file on SKILL.md from .agents/ acks against repo root.
    agents_dir = tmp_path / ".agents"
    agents_dir.mkdir()
    sub_dir = tmp_path / "sub"
    sub_dir.mkdir()
    monkeypatch.setenv("CHAOS_ENGINE_HOOK_EVENT", "SessionStart")
    monkeypatch.setattr(lifecycle, "_launch_plan_pane", lambda project: None)
    lifecycle.session_start_context("tok", "act", session_id="sess-agy", project=agents_dir)
    read_ev = {
        "hook_event_name": "PreToolUse",
        "session_id": "sess-agy",
        "cwd": str(sub_dir),
        "tool_name": "read_file",
        "tool_input": {"AbsolutePath": str(skill_file)},
    }
    r2, _ = guard._open_pr_pretool(read_ev, "PreToolUse", ())
    assert r2 == "" and gate.load_entry_state(tmp_path, "sess-agy")["acked"] is True

    # Duplicate SessionStart preserves acked=True unless CHAOS_ENGINE_COMPACT_REACK=1.
    lifecycle.session_start_context("tok", "act", session_id="sess-agy", project=tmp_path)
    assert gate.load_entry_state(tmp_path, "sess-agy")["acked"] is True
    monkeypatch.setenv("CHAOS_ENGINE_COMPACT_REACK", "1")
    lifecycle.session_start_context("tok", "act", session_id="sess-agy", project=tmp_path)
    assert gate.load_entry_state(tmp_path, "sess-agy")["acked"] is False

    # PostToolUse quoted Windows tool.py entry acks, and brain_cli direct ack works.
    win_cmd = r'py -3 "C:\Users\clean\.chaos-engine\tool.py" entry --full'
    guard._open_pr_pretool(
        {"hook_event_name": "PostToolUse", "session_id": "sess-win", "cwd": str(tmp_path), "tool_name": "PowerShell", "tool_input": {"CommandLine": win_cmd}},
        "PostToolUse",
        (win_cmd,),
    )
    assert gate.load_entry_state(tmp_path, "sess-win")["acked"] is True

    brain_cli = _load("ce_q_brain_cli", "harness/runtime/brain_cli.py")
    monkeypatch.setenv("CHAOS_ENGINE_SESSION_ID", "sess-cli")
    brain_cli.entry_command(
        tmp_path / "harness",
        ["--full"],
        lambda *a: {},
        lambda *a: tmp_path,
        lambda *a: {},
        lambda args: (True, str(tmp_path), "", "", "", ""),
        lambda *a, **kw: "ok\n",
    )
    assert gate.load_entry_state(tmp_path, "sess-cli")["acked"] is True

    # #675: SessionStart persists sessions/latest, so entry --full --direct acks without env vars.
    monkeypatch.delenv("CHAOS_ENGINE_SESSION_ID", raising=False)
    monkeypatch.setenv("CHAOS_ENGINE_HOOK_EVENT", "SessionStart")
    lifecycle.session_start_context("tok", "act", session_id="sess-latest-675", project=tmp_path)
    assert gate.read_latest_session(tmp_path) == "sess-latest-675"
    deleg = _load("ce_q_deleg_675", "harness/hooks/delegation_gate.py")
    brain_cli.entry_command(
        tmp_path / "harness",
        ["--full", "--direct"],
        lambda *a: {},
        lambda *a: tmp_path,
        lambda *a: {},
        lambda args: (True, str(tmp_path), "", "", "", ""),
        lambda *a, **kw: "ok\n",
    )
    assert gate.load_entry_state(tmp_path, "sess-latest-675")["acked"] is True
    assert deleg.receipt_path(tmp_path).is_file()
    assert deleg.execution_mode(tmp_path) == "single"
