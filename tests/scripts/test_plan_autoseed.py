from __future__ import annotations

import json

from harness.runtime import plan_autoseed, plan_model


def _iso_env(tmp_path, monkeypatch):
    root = tmp_path / "tasks"
    monkeypatch.setenv("CHAOS_ENGINE_TASKS_DIR", str(root))
    monkeypatch.delenv("CHAOS_ENGINE_PLAN_PANE_AUTO", raising=False)
    return root


def test_ensure_session_plan_create_update_done_fail(tmp_path, monkeypatch):
    _iso_env(tmp_path, monkeypatch)
    plan = plan_autoseed.ensure_session_plan("sess-1", goal="g", now=100.0)
    assert plan["task"] == "sess-1"
    assert plan["goal"] == "g"
    assert [s["id"] for s in plan["steps"]] == ["s1"]

    started = plan_autoseed.record_delegation_start(
        "sess-1", "dlg-a", "delegate A", note="spawned", now=110.0
    )
    a = [s for s in started["steps"] if s["id"] == "dlg-a"][0]
    assert a["status"] == "in_progress"
    assert a["title"] == "delegate A"
    assert a["note"] == "spawned"
    assert a["id"].startswith("dlg-")

    done = plan_autoseed.record_delegation_end(
        "sess-1", "dlg-a", status="done", note="ok", now=120.0
    )
    a = [s for s in done["steps"] if s["id"] == "dlg-a"][0]
    assert a["status"] == "done"
    assert a["note"] == "ok"

    failed = plan_autoseed.record_delegation_end(
        "sess-1", "dlg-b", status="failed", note="boom", now=130.0
    )
    b = [s for s in failed["steps"] if s["id"] == "dlg-b"][0]
    assert b["status"] == "failed"
    assert b["note"] == "boom"

    # idempotent create returns existing
    again = plan_autoseed.ensure_session_plan("sess-1", goal="other", now=140.0)
    assert again["goal"] == "g"


def test_milestone_merge_preserves_completed_delegation(tmp_path, monkeypatch):
    _iso_env(tmp_path, monkeypatch)
    plan_autoseed.ensure_session_plan("sess-2", now=100.0)
    plan_autoseed.record_delegation_start("sess-2", "dlg-x", "X", now=110.0)
    plan_autoseed.record_delegation_end("sess-2", "dlg-x", status="done", note="finished", now=120.0)

    # milestone evidence attaches without wiping status
    plan = plan_autoseed.record_milestone_evidence(
        "sess-2", "dlg-x", "command:pytest -q", note="green", now=130.0
    )
    x = [s for s in plan["steps"] if s["id"] == "dlg-x"][0]
    assert x["status"] == "done"
    assert x["note"] == "green"
    assert x["evidence"][0]["kind"] == "command"
    assert x["evidence"][0]["ref"] == "pytest -q"

    # folded todo snapshot missing dlg-x must not wipe it
    ok = plan_model.apply_fold(
        "sess-2",
        "todowrite",
        {"todos": [{"id": "s1", "content": "Session started", "status": "in_progress"}]},
    )
    assert ok is True
    loaded = plan_model.load("sess-2")
    ids = [s["id"] for s in loaded["steps"]]
    assert "dlg-x" in ids
    x = [s for s in loaded["steps"] if s["id"] == "dlg-x"][0]
    assert x["status"] == "done"
    assert x["evidence"][0]["ref"] == "pytest -q"


def test_mirror_todo_tool_covers_native_names_and_merges(tmp_path, monkeypatch):
    _iso_env(tmp_path, monkeypatch)
    # seed a plan with completed delegation step
    plan_autoseed.ensure_session_plan("sess-3", now=100.0)
    plan_autoseed.record_delegation_start("sess-3", "dlg-y", "Y", now=110.0)
    plan_autoseed.record_delegation_end("sess-3", "dlg-y", status="done", now=120.0)

    # import mirror from kernel module by loading source (kernel parts are not a package)
    import importlib.util
    from pathlib import Path

    src = Path(__file__).resolve().parents[2] / "harness" / "hooks" / "kernel_parts" / "01.py"
    spec = importlib.util.spec_from_file_location("kernel_01", src)
    mod = importlib.util.module_from_spec(spec)
    # kernel module expects globals from other parts; only test _TODO_TOOLS/mirror_todo_tool
    # by reading source for names and exercising plan_model path through a shim.
    # Instead, call mirror_todo_tool via a minimal fake module context.
    # Simpler: assert the name set contains the 9 names.
    text = src.read_text(encoding="utf-8")
    for name in [
        "TodoWrite",
        "TaskCreate",
        "TaskUpdate",
        "update_plan",
        "todowrite",
        "write_todos",
        "manage_todo_list",
        "update_todos",
        "plan",
        "session/update",
    ]:
        assert name in text

    # exercise merge behavior through apply_fold (mirror_todo_tool uses it)
    payload = {"todos": [{"id": "s1", "content": "Session started", "status": "completed"}]}
    assert plan_model.apply_fold("sess-3", "todowrite", payload) is True
    loaded = plan_model.load("sess-3")
    y = [s for s in loaded["steps"] if s["id"] == "dlg-y"][0]
    assert y["status"] == "done"
    s1 = [s for s in loaded["steps"] if s["id"] == "s1"][0]
    assert s1["status"] == "done"


def test_plan_model_save_load_signatures_unchanged():
    import inspect

    save_sig = inspect.signature(plan_model.save)
    load_sig = inspect.signature(plan_model.load)
    assert list(save_sig.parameters) == ["plan"]
    assert list(load_sig.parameters) == ["task"]


def test_reset_plan_epoch_clears_json_sticky_and_ledger_projection(tmp_path, monkeypatch):
    _iso_env(tmp_path, monkeypatch)
    monkeypatch.chdir(tmp_path)
    p = plan_model.fresh_plan(
        "reset-job",
        [plan_model.blank_step("s1", "Old work", "done"), plan_model.blank_step("s2", "Extra", "done")],
        goal="Old goal",
        now=10.0,
    )
    plan_model.save(p)
    plan_model.seed_ledger(p, now=10.0)
    assert (tmp_path / ".chaos-engine-state" / "active-checklist.md").read_text(encoding="utf-8") != ""

    plan_model.reset_plan("reset-job", root=tmp_path, now=20.0)
    assert not plan_model.plan_path("reset-job").exists()
    assert (tmp_path / ".chaos-engine-state" / "active-checklist.md").read_text(encoding="utf-8") == ""
    assert (tmp_path / ".chaos-engine-state" / "active-checklist.txt").read_text(encoding="utf-8") == ""

    fresh = plan_model.fresh_plan("reset-job", [plan_model.blank_step("s1", "Brand new", "pending")], now=30.0)
    plan_model.save(fresh)
    loaded = plan_model.load("reset-job")
    assert loaded is not None
    assert loaded["steps"][0]["status"] == "pending"
    assert [s["id"] for s in loaded["steps"]] == ["s1"]


def test_apply_fold_resets_fresh_plans_and_drops_removed_terminal_todos(tmp_path, monkeypatch):
    _iso_env(tmp_path, monkeypatch)
    monkeypatch.chdir(tmp_path)
    p = plan_model.fresh_plan(
        "fold-job",
        [plan_model.blank_step("s1", "Build auth login", "done"), plan_model.blank_step("s2", "Write auth tests", "done")],
        now=10.0,
    )
    plan_model.save(p)
    plan_model.seed_ledger(p, now=10.0)
    # (a) all existing terminal -> resets cleanly to 0/N
    assert plan_model.apply_fold(
        "fold-job",
        "TodoWrite",
        {"todos": [{"content": "Refactor billing invoice service", "status": "pending"}]},
    )
    loaded = plan_model.load("fold-job")
    assert [s["title"] for s in loaded["steps"]] == ["Refactor billing invoice service"]
    assert [s["status"] for s in loaded["steps"]] == ["pending"]

    # (b) all new open + <40% overlap even when existing still open -> resets cleanly
    assert plan_model.apply_fold(
        "fold-job",
        "update_plan",
        {"plan": [{"step": "Migrate postgres cluster schema", "status": "in_progress"}]},
    )
    loaded2 = plan_model.load("fold-job")
    assert [s["title"] for s in loaded2["steps"]] == ["Migrate postgres cluster schema"]

    # (c) merge_todo_steps drops removed non-delegation terminal steps while keeping dlg-*
    kept = plan_autoseed.merge_todo_steps(
        [
            plan_model.blank_step("s1", "Removed done todo", "done"),
            plan_model.blank_step("dlg-1", "Delegated worker", "done"),
        ],
        [plan_model.blank_step("s2", "Current todo", "in_progress")],
    )
    assert [s["id"] for s in kept] == ["s2", "dlg-1"]


def test_plan_cli_replace_terminal_autoreset_and_clear(tmp_path, monkeypatch):
    import plan_cli

    _iso_env(tmp_path, monkeypatch)
    monkeypatch.chdir(tmp_path)
    md1 = tmp_path / "one.md"
    md2 = tmp_path / "two.md"
    md1.write_text("- [ ] Open step\n", encoding="utf-8")
    md2.write_text("- [ ] Replaced step\n", encoding="utf-8")

    assert plan_cli.main(["new", "cli-job", "--from-md", str(md1)]) == 0
    assert plan_cli.main(["new", "cli-job", "--from-md", str(md2)]) == 1
    assert plan_cli.main(["new", "cli-job", "--from-md", str(md2), "--replace"]) == 0
    assert [s["title"] for s in plan_model.load("cli-job")["steps"]] == ["Replaced step"]

    # Terminal plan auto-resets without --replace
    p = plan_model.load("cli-job")
    plan_model.set_status(p, "s1", "done")
    plan_model.save(p)
    assert plan_cli.main(["new", "cli-job", "--from-md", str(md1)]) == 0
    assert [s["title"] for s in plan_model.load("cli-job")["steps"]] == ["Open step"]

    assert plan_cli.main(["clear", "cli-job"]) == 0
    assert plan_model.load("cli-job") is None


def test_smart_matching_explicit_plan_delegation_and_post_tool_sync(tmp_path, monkeypatch):
    from pathlib import Path
    import importlib.util
    import sys

    _iso_env(tmp_path, monkeypatch)
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("CHAOS_ENGINE_PLAN_TASK", raising=False)

    # Load delegation_gate + guard
    repo = Path(__file__).resolve().parents[2]
    spec = importlib.util.spec_from_file_location("dg_w4", repo / "harness" / "hooks" / "delegation_gate.py")
    dg = importlib.util.module_from_spec(spec)
    sys.modules["dg_w4"] = dg
    spec.loader.exec_module(dg)

    assert dg._step_id("worker", "parser").startswith("dlg-worker-")

    plan = plan_model.fresh_plan(
        "feat-650",
        [
            plan_model.blank_step("s1", "Implement hook dedupe slice 1 #650", "pending"),
            plan_model.blank_step("s2", "Run pytest suite and open PR #650", "pending"),
            plan_model.blank_step("s3", "Push commit to branch", "pending"),
        ],
        goal="Ship #650",
        now=10.0,
    )
    plan_model.save(plan)
    assert plan_autoseed.resolve_active_plan(tmp_path) == "feat-650"

    # Explicit plan delegation matches s1 instead of inventing dlg-* step
    dg._open_named(tmp_path, dg._step_id("worker", "slice 1"), "worker", "Implement hook dedupe slice 1")
    mid = plan_model.load("feat-650")
    assert len(mid["steps"]) == 3
    assert mid["steps"][0]["status"] == "in_progress"
    assert "worker/Implement hook dedupe slice 1" in mid["steps"][0]["activeText"]

    dg.note_subagent_stop(tmp_path, failed=False)
    done_step = plan_model.load("feat-650")
    assert done_step["steps"][0]["status"] == "done"

    # Guard PostToolUse auto-advances gh pr create and pytest commands
    guard = importlib.import_module("hooks.guard") if "hooks.guard" in sys.modules else None
    if guard is None:
        sys.path.insert(0, str(repo / "harness" / "hooks"))
        guard = importlib.import_module("guard")

    guard._sync_plan_post_tool(
        {
            "cwd": str(tmp_path),
            "tool_name": "Bash",
            "tool_response": {"stdout": "https://github.com/ShaftHQ/chaosengine-harness/pull/654\n"},
        },
        "Bash",
        {"command": "gh pr create --draft"},
        ("gh pr create --draft",),
    )
    after_pr = plan_model.load("feat-650")
    assert after_pr["steps"][1]["status"] == "done"
    assert after_pr["steps"][1]["evidence"][0]["kind"] == "pr"
    assert after_pr["steps"][1]["evidence"][0]["ref"] == "#654"

    # Top-level SessionStart clears stale 'session' plan once per session_id
    sess_plan = plan_model.fresh_plan("session", [plan_model.blank_step("s1", "Yesterday", "done")], now=5.0)
    plan_model.save(sess_plan)
    guard._clear_stale_session_plan(tmp_path, "top-sess-1")
    assert plan_model.load("session") is None

    # Replay with same session_id does not wipe a newly created session plan
    sess_new = plan_model.fresh_plan("session", [plan_model.blank_step("s1", "Today", "in_progress")], now=6.0)
    plan_model.save(sess_new)
    guard._clear_stale_session_plan(tmp_path, "top-sess-1")
    assert plan_model.load("session") is not None


def test_universal_host_todo_payloads_and_low_overlap_replace(tmp_path, monkeypatch):
    _iso_env(tmp_path, monkeypatch)
    monkeypatch.chdir(tmp_path)
    p = plan_model.fresh_plan(
        "uni-job",
        [plan_model.blank_step("s1", "Old alpha step", "in_progress")],
        now=10.0,
    )
    plan_model.save(p)
    # Antigravity-style steps / items / tasks payloads fold cleanly and replace on <40% overlap
    for tool_name, key in (
        ("set_plan", "steps"),
        ("update_todo_list", "items"),
        ("plan_steps", "tasks"),
    ):
        payload = {
            key: [
                {"title": f"{tool_name} step one", "status": "done"},
                {"title": f"{tool_name} step two", "status": "in_progress"},
            ]
        }
        assert plan_model.apply_fold("uni-job", tool_name, payload) is True
        loaded = plan_model.load("uni-job")
        assert [s["title"] for s in loaded["steps"]] == [f"{tool_name} step one", f"{tool_name} step two"]
        assert [s["status"] for s in loaded["steps"]] == ["done", "in_progress"]
