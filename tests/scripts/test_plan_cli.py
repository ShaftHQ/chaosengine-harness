"""Plan CLI, approval gate, and pre-done evidence."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from runtime.repo_layout import runtime_root, tool_entry  # noqa: E402
sys.path.insert(0, str(runtime_root(ROOT)))

import plan_cli  # noqa: E402
import plan_gate  # noqa: E402
import plan_model  # noqa: E402
import plan_render  # noqa: E402
import pre_done_review  # noqa: E402
import tool  # noqa: E402


def _write(path: Path, text: str) -> None:
    path.write_text(text, encoding="utf-8")


def test_tool_registers_plan_and_state():
    assert tool.SCRIPT_TOOLS["plan"] == "plan_cli.py"
    assert tool.SCRIPT_TOOLS["state"] == "state_bundle.py"
    help_text = tool.tool_help_text()
    for line in ("tool.py plan new", "tool.py plan show", "tool.py plan approve", "tool.py plan step", "tool.py plan walkthrough", ):
        assert line in help_text


def test_no_network_and_no_sticky_comment():
    for name in ("plan_model.py", "plan_render.py", "plan_cli.py", "plan_gate.py"):
        text = (runtime_root(ROOT) / name).read_text(encoding="utf-8")
        assert "urllib" not in text
        assert "requests" not in text
        assert "gh api" not in text
        assert "<!-- ce-plan:" not in text
        assert "Mohab" not in text


def test_host_probe_is_skipped():
    probe = json.loads((ROOT / "tests" / "fixtures" / "plan" / "host-ui-probe.json").read_text(encoding="utf-8"))
    assert probe["captured"] is False
    assert probe["hosts"]
    assert {row["status"] for row in probe["hosts"]} == {"skipped"}


def test_checklist_import_and_exit_codes(tmp_path, monkeypatch):
    monkeypatch.setenv("CHAOS_ENGINE_TASKS_DIR", str(tmp_path))
    markdown = tmp_path / "in.md"
    _write(markdown, "Fix login\n\n- [ ] Reproduce\n- [x] Patch\n")
    assert plan_cli.main([]) == 2
    assert plan_cli.main(["new", "login", "--from-md", str(markdown)]) == 0
    assert plan_cli.main(["new", "login", "--from-md", str(markdown)]) == 1
    plan = plan_model.load("login")
    assert plan is not None
    assert plan["explanation"] == "Fix login"
    assert [step["status"] for step in plan["steps"]] == ["pending", "done"]
    assert plan_cli.main(["gate", "login"]) == 0
    assert plan_cli.main(["show", "missing"]) == 6
    assert plan_cli.main(["gate", "missing"]) == 6
    before = plan_model.plan_path("login").read_bytes()
    assert plan_cli.main(["step", "login", "missing", "--status", "done"]) == 1
    assert plan_cli.main(["edit", "login", "--remove", "missing"]) == 1
    assert plan_model.plan_path("login").read_bytes() == before


def test_revision_approval_and_comments(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("CHAOS_ENGINE_TASKS_DIR", str(tmp_path))
    markdown = tmp_path / "in.md"
    _write(markdown, "- [ ] One\n- [ ] Two\n- [ ] Three\n")
    assert plan_cli.main(["new", "fix", "--from-md", str(markdown), "--goal", "Ship"]) == 0
    assert plan_cli.main(["gate", "fix"]) == 4
    monkeypatch.delenv("CHAOS_ENGINE_ENFORCE_PLAN_APPROVAL", raising=False)
    assert plan_gate.plan_approval_block("fix") is None
    assert plan_cli.main(["approve", "fix", "--ref", "chat", "--comment", "s2:use the same 404 body"]) == 0
    plan = plan_model.load("fix")
    assert plan["approval"]["state"] == "approved"
    assert plan["approval"]["comments"] == [{"step": "s2", "text": "use the same 404 body"}]
    assert "comment s2: use the same 404 body" in plan_render.resume_block(plan)
    revision = plan["revision"]
    assert plan_cli.main(["step", "fix", "s1", "--status", "in_progress"]) == 0
    assert plan_model.load("fix")["revision"] == revision
    assert plan_cli.main(["gate", "fix"]) == 0
    assert plan_cli.main(["edit", "fix", "--add", "Extra"]) == 0
    updated = plan_model.load("fix")
    assert updated["revision"] == revision + 1
    assert updated["approval"]["state"] == "awaiting"
    assert plan_cli.main(["gate", "fix"]) == 4
    assert plan_cli.main(["stop", "fix"]) == 0
    assert plan_cli.main(["gate", "fix"]) == 5
    capsys.readouterr()


def test_owner_code_and_approval_block(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("CHAOS_ENGINE_TASKS_DIR", str(tmp_path))
    monkeypatch.setenv("CHAOS_ENGINE_ENFORCE_PLAN_APPROVAL", "1")
    markdown = tmp_path / "in.md"
    _write(markdown, "- [ ] One\n- [ ] Two\n- [ ] Three\n")
    assert plan_cli.main(["new", "fix", "--from-md", str(markdown)]) == 0
    denial = plan_gate.plan_approval_block("fix")
    assert denial is not None
    assert "plan approve" in denial
    assert plan_cli.main(["approve", "fix"]) == 1
    assert plan_cli.main(["approve", "fix", "--code", "NOPE"]) == 1
    assert plan_model.load("fix")["approval"]["state"] == "awaiting"
    assert plan_cli.main(["approve", "fix", "--request-code"]) == 0
    code = capsys.readouterr().out.split()[1]
    assert plan_cli.main(["approve", "fix", "--code", code]) == 0
    assert plan_gate.plan_approval_block("fix") is None
    assert plan_cli.main(["approve", "fix", "--code", code]) == 1
    expired = plan_gate.request_approval_code("fix", int(plan_model.load("fix")["revision"]), now=1_000, ttl=10)
    status, message = plan_gate.approve("fix", code=expired, now=5_000, environ=os.environ)
    assert status == 1
    assert "expired" in message


def test_done_without_evidence_fails_pre_done(tmp_path, monkeypatch):
    monkeypatch.setenv("CHAOS_ENGINE_TASKS_DIR", str(tmp_path))
    source = tmp_path / "plan.json"
    source.write_text(json.dumps({"steps": [{"id": "s1", "title": "Check", "status": "pending", "verify": [{"kind": "test", "spec": "pytest"}], }]}), encoding="utf-8", )
    assert plan_cli.main(["new", "bare", "--from", str(source)]) == 0
    assert plan_cli.main(["step", "bare", "s1", "--status", "done"]) == 1
    assert plan_model.load("bare")["steps"][0]["status"] == "pending"
    forced = plan_model.load("bare")
    forced["steps"][0]["status"] = "done"
    forced["steps"][0]["note"] = ""
    forced["steps"][0]["evidence"] = []
    plan_model.save(forced)
    found = pre_done_review.mechanical_problems({"proof_required": False, "task": "bare"})
    assert any("done with verify and no evidence" in item for item in found)
    assert plan_cli.main(["step", "bare", "s1", "--status", "done", "--note", "no-evidence: fixture"]) == 0
    cleared = pre_done_review.mechanical_problems({"proof_required": False, "task": "bare"})
    assert not any("no evidence" in item for item in cleared)
    assert pre_done_review.mechanical_problems({"proof_required": False}) == []


def test_second_run_same_done_total_and_evidence(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("CHAOS_ENGINE_TASKS_DIR", str(tmp_path / "tasks"))
    monkeypatch.delenv("LINES", raising=False)
    monkeypatch.delenv("COLUMNS", raising=False)
    monkeypatch.chdir(tmp_path)
    log = tmp_path / "log.txt"
    _write(log, "ok\nexit: 0\n")
    markdown = tmp_path / "in.md"
    _write(markdown, "Fix login\n\n- [ ] Reproduce\n- [ ] Patch\n- [ ] Prove\n")
    assert plan_cli.main(["new", "fix", "--from-md", str(markdown), "--goal", "Fix login"]) == 0
    assert plan_cli.main(["approve", "fix", "--ref", "chat"]) == 0
    evidence = f"test:{log}"
    assert plan_cli.main(["step", "fix", "s1", "--status", "done", "--evidence", evidence]) == 0
    first_walk = tmp_path / "walk-1.md"
    second_walk = tmp_path / "walk-2.md"
    assert plan_cli.main(["walkthrough", "fix", "--out", str(first_walk)]) == 0

    def snapshot():
        assert plan_cli.main(["show", "fix", "--format", "json"]) == 0
        plan = json.loads(capsys.readouterr().out)
        done, total = plan_model.progress(plan)
        return done, total, [step.get("evidence") for step in plan["steps"]]

    first = snapshot()
    assert plan_cli.main(["step", "fix", "s1", "--status", "done", "--evidence", evidence]) == 0
    assert plan_cli.main(["walkthrough", "fix", "--out", str(second_walk)]) == 0
    second = snapshot()
    assert first == second
    assert first[0] == 1 and first[1] == 3
    assert first_walk.read_bytes() == second_walk.read_bytes()
    assert "exit 0" in first_walk.read_text(encoding="utf-8")


def test_pr_section_and_public_contract(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("CHAOS_ENGINE_TASKS_DIR", str(tmp_path))
    markdown = tmp_path / "in.md"
    _write(markdown, "- [ ] Only\n")
    assert plan_cli.main(["new", "one", "--from-md", str(markdown), "--triage", "public-contract"]) == 0
    assert plan_cli.main(["gate", "one"]) == 4
    capsys.readouterr()
    assert plan_cli.main(["show", "one", "--format", "md", "--pr-section"]) == 0
    assert capsys.readouterr().out.startswith("## Plan\n")


def test_watch_reports_one_change(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("CHAOS_ENGINE_TASKS_DIR", str(tmp_path))
    markdown = tmp_path / "in.md"
    _write(markdown, "- [ ] One\n")
    assert plan_cli.main(["new", "job", "--from-md", str(markdown)]) == 0
    sleeps: list[float] = []

    def on_wait() -> None:
        if not sleeps:
            plan_model.on_checkpoint("job", "s1", status="done", now=3)

    code = plan_cli.watch_task("job", is_tty=False, poll_s=1.0, sleep=lambda delay: sleeps.append(delay), on_wait=on_wait, max_loops=4, )
    assert code == 0
    assert sleeps and sleeps[0] <= 2
    output = capsys.readouterr().out
    assert "0/1 done" in output
    assert "s1 done 1/1 done" in output


def test_tool_py_plan_new_dispatches(tmp_path, monkeypatch):
    monkeypatch.setenv("CHAOS_ENGINE_TASKS_DIR", str(tmp_path))
    markdown = tmp_path / "in.md"
    _write(markdown, "- [ ] One\n- [x] Two\n")
    env = os.environ.copy()
    env["CHAOS_ENGINE_TASKS_DIR"] = str(tmp_path)
    completed = subprocess.run([sys.executable, str(tool_entry(ROOT)), "plan", "new", "via-tool", "--from-md", str(markdown)], cwd=tmp_path, env=env, capture_output=True, text=True, check=False, )
    assert completed.returncode == 0, completed.stderr
    assert plan_model.load("via-tool")["explanation"] == ""
    assert [step["status"] for step in plan_model.load("via-tool")["steps"]] == ["pending", "done"]
    help_run = subprocess.run([sys.executable, str(tool_entry(ROOT)), "plan", "--help"], cwd=tmp_path, env=env, capture_output=True, text=True, check=False, )
    assert help_run.returncode == 0
    assert "tool.py plan approve" in help_run.stdout


def test_watch_alt_screen_and_reopen_ce_plan_recovery(tmp_path, monkeypatch):
    import io
    from runtime import plan_pane

    monkeypatch.setenv("CHAOS_ENGINE_TASKS_DIR", str(tmp_path / "tasks"))
    markdown = tmp_path / "in.md"
    _write(markdown, "- [ ] Active work item\n")
    assert plan_cli.main(["new", "alt-test", "--from-md", str(markdown)]) == 0
    buf = io.StringIO()
    monkeypatch.setattr(plan_cli.shutil, "get_terminal_size", lambda fallback=(80, 24): os.terminal_size((96, 18)))
    rc = plan_cli.watch_task("alt-test", is_tty=True, caps=plan_cli.plan_render.fixed_caps(unicode=True, width=96, tty=True, color=""), out=buf, sleep=lambda _d: None, max_loops=1, project=tmp_path, )
    assert rc == 0
    out = buf.getvalue()
    assert out.startswith("\033[?1049h\033[?25l")
    assert out.endswith("\033[?25h\033[?1049l")
    assert "\033[2J" not in out
    assert "\033[?2026h\033[H" in out

    # Explicit reopen clears dead sentinel and bypasses _is_ide() suppression.
    sentinel = plan_pane.sentinel_path(tmp_path)
    sentinel.parent.mkdir(parents=True, exist_ok=True)
    sentinel.write_text(json.dumps({"key": "desktop::test", "pid": 999999, "heartbeatAt": 1.0}), encoding="utf-8")
    popped: list[list[str]] = []
    monkeypatch.setattr(plan_pane.subprocess, "Popen", lambda argv, **_k: popped.append(list(argv)))
    monkeypatch.setattr(plan_pane.shutil, "which", lambda n: "/usr/bin/xfce4-terminal" if n == "xfce4-terminal" else None)
    monkeypatch.setattr(plan_pane.proc_utils, "pid_alive", lambda _pid: False)
    res = plan_pane.reopen_watch_pane(tmp_path, env={"DISPLAY": ":0", "VSCODE_PID": "1234", "CHAOS_ENGINE_PLAN_PANE_MODE": "window"}, )
    assert res == "launched"
    assert popped and "--hide-scrollbar" in popped[0] and "--hide-menubar" in popped[0]

    # ce-plan shims install cleanly for POSIX and Windows.
    posix_shims = plan_pane.install_ce_plan_shim(tmp_path / "bin-posix", is_windows=False)
    assert (tmp_path / "bin-posix" / "ce-plan") in posix_shims
    win_shims = plan_pane.install_ce_plan_shim(tmp_path / "bin-win", is_windows=True)
    assert (tmp_path / "bin-win" / "ce-plan.cmd") in win_shims
    assert (tmp_path / "bin-win" / "ce-plan.ps1") in win_shims


def test_watch_scroll_and_live_pty_and_tmux_dock(tmp_path, monkeypatch, capsys):
    import fcntl, io, pty, select, shutil, struct, termios, threading, time
    from runtime import plan_pane

    monkeypatch.setenv("CHAOS_ENGINE_TASKS_DIR", str(tmp_path / "tasks"))
    monkeypatch.delenv("LINES", raising=False)
    monkeypatch.delenv("COLUMNS", raising=False)
    monkeypatch.chdir(tmp_path)
    md = tmp_path / "s.md"
    _write(md, "\n".join(f"- [{'x' if i < 4 else ' '}] Step {i}" for i in range(1, 15)) + "\n")
    assert plan_cli.main(["new", "dj", "--from-md", str(md)]) == 0 and plan_cli.main(["approve", "dj", "--ref", "ok"]) == 0
    assert plan_cli.main(["step", "dj", "s4", "--status", "in_progress"]) == 0
    ev, buf = iter(["\x1b[<65;10;4M", "j", "g", "q"]), io.StringIO()
    monkeypatch.setattr(plan_cli.shutil, "get_terminal_size", lambda fallback=(80, 24): os.terminal_size((92, 11)))
    assert plan_cli.watch_task("dj", is_tty=True, caps=plan_render.fixed_caps(unicode=True, width=92, tty=True, color=""), out=buf, sleep=lambda _d: None, max_loops=6, project=tmp_path, input_provider=lambda: next(ev, "")) == 0
    out = buf.getvalue()
    assert out.startswith("\033[?1049h\033[?25l") and out.endswith("\033[?25h\033[?1049l") and "rows " in out and "[1]" in out
    assert plan_cli.main(["open", "--shell-init", "bash"]) == 0 and "_ce_should_wrap_plan()" in capsys.readouterr().out

    hm, hs = pty.openpty()
    fcntl.ioctl(hs, termios.TIOCSWINSZ, struct.pack("HHHH", 28, 100, 0, 0))
    cp = tmp_path / "p.py"
    _write(cp, "import shutil,sys\nfor i in range(25):print(f'L{i}',flush=True)\nc=shutil.get_terminal_size();print(f'S0={c.lines}x{c.columns}',flush=True)\ns=sys.stdin.readline().strip();c=shutil.get_terminal_size();print(f'S1={c.lines}x{c.columns}:{s}',flush=True)\n")
    cap, rcs = bytearray(), []
    th = threading.Thread(target=lambda: rcs.append(plan_pane.run_frozen_pane_dock(tmp_path, [sys.executable, str(cp)], position="bottom", size=9, tty_in_fd=hs, tty_out_fd=hs)), daemon=True)
    th.start()
    try:
        dl, acted = time.time() + 8.0, False
        while th.is_alive() and time.time() < dl:
            if select.select([hm], [], [], 0.05)[0]:
                cap.extend(os.read(hm, 16384))
            if not acted and b"ChaosEngine Plan (BOTTOM)" in cap and b"S0=18x100" in cap:
                assert plan_cli.main(["pane", "resize", "+3"]) == 0 and plan_cli.main(["pane", "move", "right", "--size", "36"]) == 0
                wait_mv = time.time() + 2.0
                while time.time() < wait_mv and not (
                    plan_pane.read_mux_ctl(tmp_path).get("main_cols") == 63 and b"ChaosEngine Plan (RIGHT)" in cap
                ):
                    if select.select([hm], [], [], 0.02)[0]:
                        cap.extend(os.read(hm, 16384))
                os.write(hm, b"\x1b[<64;5;3Mgo\n")
                acted = True
        th.join(timeout=3.0)
        while select.select([hm], [], [], 0.02)[0]:
            b = os.read(hm, 16384)
            if not b:
                break
            cap.extend(b)
    finally:
        os.close(hm)
        os.close(hs)
    dec = cap.decode("utf-8", "replace")
    assert rcs == [0] and "ChaosEngine Plan (BOTTOM)" in dec and "S0=18x100" in dec and "S1=28x63:go" in dec

    if shutil.which("tmux"):
        sn = f"ce_{os.getpid()}"
        try:
            subprocess.run(["tmux", "new-session", "-d", "-s", sn, "-x", "110", "-y", "30", "sleep 20"], check=True, timeout=5)
            p0 = subprocess.check_output(["tmux", "list-panes", "-t", sn, "-F", "#{pane_id}"], text=True).strip()
            sk = subprocess.check_output(["tmux", "display-message", "-t", sn, "-p", "#{socket_path},#{pid},0"], text=True).strip()
            te = {"TERM": "xterm-256color", "TMUX": sk, "TMUX_PANE": p0}
            for ed, fn in (("bottom", lambda a, b: int(b[0]) > int(a[0])), ("top", lambda a, b: int(a[0]) < int(b[0])), ("right", lambda a, b: int(b[1]) > int(a[1])), ("left", lambda a, b: int(a[1]) < int(b[1]))):
                assert plan_pane._spawn_native(["sh", "-c", "sleep 10"], te, position=ed, size=10 if ed in {"bottom", "top"} else 38) == "launched"
                rs = [r.split() for r in subprocess.check_output(["tmux", "list-panes", "-t", sn, "-F", "#{pane_top} #{pane_left} #{pane_id}"], text=True).strip().splitlines()]
                assert len(rs) == 2 and fn(rs[0], rs[1])
                subprocess.run(["tmux", "kill-pane", "-t", next(r[2] for r in rs if r[2] != p0)], check=True, timeout=3)
        finally:
            subprocess.run(["tmux", "kill-session", "-t", sn], check=False, timeout=3)


def test_step_plan_key_csi_size_validation_and_dead_subparsers_773(tmp_path, monkeypatch, capsys):
    from runtime import plan_pane

    # Empty rem guard and horizontal arrow / general CSI consumption without blur.
    assert plan_pane.step_plan_key("", 3, True, 10) == (0, 3, True, 0, "")
    for seq in ("\x1b[C", "\x1b[D", "\x1b[1;5C", "\x1b[200~"):
        assert plan_pane.step_plan_key(seq + "j", 3, True, 10) == (len(seq), 3, True, 0, "")
    assert plan_pane.step_plan_key("\x1b", 3, True, 10) == (1, 3, True, 0, "blur")

    # --size / --rows <= 0 exit 2; reopen_watch_pane passes int size with relative=False.
    monkeypatch.chdir(tmp_path)
    for bad_args in (["open", "--size", "0"], ["open", "--size", "-2"], ["pane", "open", "--rows", "0"]):
        assert plan_cli.main(bad_args) == 2
        capsys.readouterr()
    called: list[tuple[object, object]] = []
    monkeypatch.setattr(plan_pane, "_pid_alive", lambda _pid: True)
    monkeypatch.setattr(plan_pane, "read_mux_ctl", lambda _root: {"pid": 123, "collapsed": False})
    monkeypatch.setattr(plan_pane, "resize_watch_pane", lambda _root, spec, **_kw: called.append((spec, _kw.get("relative"))) or "resized:12")
    assert plan_pane.reopen_watch_pane(tmp_path, size=12) == "updated"
    assert called == [(12, False)] and isinstance(called[0][0], int)

    # Dead _cmd_open/_cmd_pane and duplicate subparsers removed from plan_cli.
    assert not hasattr(plan_cli, "_cmd_open")
    assert not hasattr(plan_cli, "_cmd_pane")
    sub = next(a for a in plan_cli._parser()._actions if hasattr(a, "choices") and isinstance(a.choices, dict))
    for dead in ("open", "reopen", "pane"):
        assert dead not in sub.choices
