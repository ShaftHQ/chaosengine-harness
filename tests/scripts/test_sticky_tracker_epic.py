"""Sticky tracker: sentinel ownership, pane backends, pane_mode, TUI."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from runtime.repo_layout import runtime_root  # noqa: E402

sys.path.insert(0, str(runtime_root(ROOT)))

import install_options  # noqa: E402
import plan_cli  # noqa: E402
import plan_pane  # noqa: E402
import plan_render  # noqa: E402


def _env(**extra: str) -> dict[str, str]:
    base = {"TERM": "xterm", "CHAOS_ENGINE_STICKY_CHECKLIST": "1", "CHAOS_ENGINE_PLAN_AUTO_PANE": "1", }
    base.update(extra)
    return base


def _plan() -> dict:
    return {"explanation": "Ship pane", "steps": [{"id": "a", "title": "open", "status": "done"}, {"id": "b", "title": "watch", "status": "in_progress", "activeText": "watching"}, ], }


def test_watch_latest_owns_sentinel_then_clears(tmp_path, monkeypatch):
    seen: dict = {}

    def on_wait():
        seen.update(plan_pane.read_sentinel(tmp_path))

    monkeypatch.setattr(plan_cli.plan_model, "load", lambda _task: None)
    code = plan_cli.watch_task("", latest=True, sentinel_key="alpha", project=tmp_path, max_loops=1, sleep=lambda _seconds: None, on_wait=on_wait, out=sys.stdout, )
    assert code == 0
    assert seen["key"] == "alpha"
    assert seen["pid"] == os.getpid()
    assert not plan_pane.sentinel_path(tmp_path).exists()


def test_clear_skips_foreign_pid(tmp_path):
    path = plan_pane.sentinel_path(tmp_path)
    plan_pane._atomic(path, {"key": "k", "pid": 1, "project": str(tmp_path)})
    assert plan_pane.clear_watch_sentinel(tmp_path) is False
    assert json.loads(path.read_text(encoding="utf-8"))["pid"] == 1


def test_native_and_desktop_backends(tmp_path, monkeypatch):
    calls: list[list[str]] = []

    def which(name: str):
        return f"/usr/bin/{name}"

    monkeypatch.setattr(plan_pane.shutil, "which", which)
    monkeypatch.setattr(plan_pane.subprocess, "run", lambda argv, **_k: calls.append(list(argv)) or None)
    monkeypatch.setattr(plan_pane, "_popen", lambda argv, **_k: calls.append(list(argv)) or "launched")

    cases = (({"TMUX": "1", "TMUX_PANE": "%1"}, "tmux"), ({"ZELLIJ": "1", "ZELLIJ_SESSION_NAME": "main"}, "zellij"), ({"KITTY_WINDOW_ID": "9"}, "kitty"), ({"WEZTERM_PANE": "1"}, "wezterm"), )
    for extra, binary in cases:
        calls.clear()
        root = tmp_path / binary
        result = plan_pane.maybe_launch_watch_pane(root, env=_env(**extra))
        assert result == "launched"
        assert calls[0][0] == binary

    calls.clear()
    monkeypatch.setattr(plan_pane, "_windows", lambda: True)
    result = plan_pane.maybe_launch_watch_pane(tmp_path / "wt", env=_env(WT_SESSION="1"))
    assert result == "launched"
    assert calls[0][0] == "wt"

    calls.clear()
    monkeypatch.setattr(plan_pane, "_windows", lambda: False)
    assert plan_pane.maybe_launch_watch_pane(tmp_path / "desk", env=_env(DISPLAY=":1")) == "no-multiplexer"
    assert plan_pane.maybe_launch_watch_pane(tmp_path / "dwin", env=_env(DISPLAY=":1", CHAOS_ENGINE_PLAN_PANE_MODE="window")) == "launched"
    assert calls[0][0] == "gnome-terminal"


def test_pane_mode_split_window_off_and_ide(tmp_path, monkeypatch):
    popped: list[list[str]] = []
    monkeypatch.setattr(plan_pane.shutil, "which", lambda name: "/usr/bin/gnome-terminal" if name == "gnome-terminal" else None)
    monkeypatch.setattr(plan_pane, "_popen", lambda argv, **_k: popped.append(list(argv)) or "launched")
    monkeypatch.setattr(plan_pane.subprocess, "run", lambda argv, **_k: None)

    split = plan_pane.maybe_launch_watch_pane(tmp_path / "split", env=_env(DISPLAY=":1", CHAOS_ENGINE_PLAN_PANE_MODE="split-only"), )
    assert split == "no-multiplexer"
    assert popped == []

    window = plan_pane.maybe_launch_watch_pane(tmp_path / "win", env=_env(TMUX="1", TMUX_PANE="%1", DISPLAY=":1", CHAOS_ENGINE_PLAN_PANE_MODE="window"), )
    assert window == "launched"
    assert popped[0][0] == "gnome-terminal"

    off = plan_pane.maybe_launch_watch_pane(tmp_path / "off", env=_env(CHAOS_ENGINE_PLAN_PANE_MODE="off"), )
    assert off == "disabled"

    ide = plan_pane.maybe_launch_watch_pane(tmp_path / "ide", env=_env(DISPLAY=":1", TERM_PROGRAM="vscode"), )
    assert ide == "no-multiplexer"

    headless = plan_pane.maybe_launch_watch_pane(tmp_path / "head", env=_env())
    assert headless == "no-multiplexer"


def test_launch_lock_blocks_second_spawn(tmp_path, monkeypatch):
    monkeypatch.setattr(plan_pane.shutil, "which", lambda name: "/usr/bin/tmux" if name == "tmux" else None)
    monkeypatch.setattr(plan_pane.subprocess, "run", lambda argv, **_k: None)
    env = _env(TMUX="1", TMUX_PANE="%1")
    assert plan_pane.maybe_launch_watch_pane(tmp_path, env=env) == "launched"
    assert plan_pane.maybe_launch_watch_pane(tmp_path, env=env) == "already-running"


def test_render_tui_box_progress_elapsed_ascii_clamp():
    plan = _plan()
    uni = plan_render.render_tui(plan, plan_render.fixed_caps(unicode=True, width=40), elapsed_seconds=65)
    assert uni.splitlines()[0].startswith("┌")
    assert "█" in uni
    assert "01:05" in uni
    assert "◉" in uni
    assert all(len(line) <= 40 for line in uni.splitlines())
    ascii_frame = plan_render.render_tui(plan, plan_render.fixed_caps(unicode=False, width=24), elapsed_seconds=0)
    assert ascii_frame.splitlines()[0].startswith("+")
    assert "[>]" in ascii_frame
    assert "#" in ascii_frame
    assert all(len(line) <= 24 for line in ascii_frame.splitlines())


def test_pane_mode_catalog_and_cli(tmp_path, monkeypatch):
    row = install_options.BY_KEY["plan.pane_mode"]
    assert row.default == "auto"
    assert row.choices == ("auto", "bottom", "split-only", "window", "off")
    assert install_options.BY_KEY["plan.pane_position"].choices == ("bottom", "top", "right", "left")
    assert install_options.BY_KEY["plan.pane_rows"].default == 10 and install_options.BY_KEY["plan.pane_size"].default == 0
    assert row.env == ("CHAOS_ENGINE_PLAN_PANE_MODE",)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("CI", "1")
    assert plan_cli.main(["pane", "status"]) == 0
    assert plan_cli.main(["pane", "open"]) == 0
    assert plan_cli.main(["pane", "close"]) == 0


def test_render_tui_rich_ansi_and_no_color(monkeypatch):
    import io
    import os
    import re

    class _TtyStream(io.StringIO):
        encoding = "utf-8"

        def isatty(self) -> bool:
            return True

    monkeypatch.setenv("COLORTERM", "truecolor")
    monkeypatch.setenv("TERM", "xterm-256color")
    monkeypatch.setenv("LC_ALL", "C.UTF-8")
    monkeypatch.delenv("NO_COLOR", raising=False)
    monkeypatch.delenv("CI", raising=False)
    monkeypatch.setattr(plan_render.ce_ui.shutil, "get_terminal_size", lambda fallback=(80, 24): os.terminal_size((68, 24)))
    caps_color = plan_render.caps_for(_TtyStream())
    assert caps_color.color != ""
    assert caps_color.width == 68

    monkeypatch.setenv("NO_COLOR", "1")
    caps_plain = plan_render.caps_for(_TtyStream())
    assert caps_plain.color == ""

    plan = {
        "task": "demo-task",
        "explanation": "Short summary",
        "steps": [
            {"id": "s1", "title": "Completed setup step", "status": "done"},
            {"id": "s2", "title": "Implement extremely verbose step title that definitely overflows narrow pane boxes cleanly", "status": "in_progress", "activeText": "Running unit suite now", },
            {"id": "s3", "title": "Failing step", "status": "failed", "note": "boom assertion failed"},
        ],
    }
    rich = plan_render.render_tui(plan, caps_color, elapsed_seconds=75)
    rich_lines = rich.splitlines()
    stripped = [re.sub(r"\x1b\[[0-9;]*m", "", line) for line in rich_lines]
    assert stripped[0].startswith("╭") and stripped[0].endswith("╮")
    assert "ChaosEngine Plan · demo-task" in stripped[0]
    assert stripped[-1].startswith("╰") and stripped[-1].endswith("╯")
    assert "\x1b[" in rich
    assert "33%" in rich and "Active: 1" in rich and "Failed: 1" in rich and "01:15" in rich
    assert "[1]" in rich and "[2]" in rich and "[3]" in rich
    assert "↳ Running unit suite now (01:15)" in "\n".join(stripped)
    assert "↳ boom assertion failed" in "\n".join(stripped)
    assert "Reopen: ce-plan" in "\n".join(stripped)
    assert "Ctrl+C to close" in "\n".join(stripped)
    assert all(len(line) <= 68 for line in stripped)
    # #695 v2 wraps verbose step titles cleanly across multiple lines without ellipsis truncation
    assert "cleanly" in "\n".join(stripped)

    plain = plan_render.render_tui(plan, caps_plain, elapsed_seconds=75)
    plain_lines = plain.splitlines()
    assert "\x1b[" not in plain
    assert plain_lines[0].startswith("┌")
    assert "cleanly" in plain
    assert all(len(line) <= 68 for line in plain_lines)


def test_pane_geometry_68x24_and_native_widths(tmp_path, monkeypatch):
    popped: list[list[str]] = []
    ran: list[list[str]] = []
    monkeypatch.setattr(plan_pane.subprocess, "Popen", lambda argv, **_k: popped.append(list(argv)))
    monkeypatch.setattr(plan_pane.subprocess, "run", lambda argv, **_k: ran.append(list(argv)))

    monkeypatch.setattr(plan_pane.shutil, "which", lambda name: f"/usr/bin/{name}" if name == "gnome-terminal" else None)
    assert plan_pane.maybe_launch_watch_pane(tmp_path / "win", env=_env(DISPLAY=":1", CHAOS_ENGINE_PLAN_PANE_MODE="window")) == "launched"
    assert any(arg.startswith("--geometry=96x") for arg in popped[0])
    assert "--hide-menubar" in popped[0]

    monkeypatch.setattr(plan_pane.shutil, "which", lambda name: f"/usr/bin/{name}" if name == "tmux" else None)
    assert plan_pane.maybe_launch_watch_pane(tmp_path / "tmux", env=_env(TMUX="1", TMUX_PANE="%1")) == "launched"
    assert ran[0][2:5] == ["-v", "-l", "10"]

    popped.clear()
    monkeypatch.setattr(plan_pane, "_windows", lambda: True)
    monkeypatch.setattr(plan_pane.shutil, "which", lambda name: f"C:/bin/{name}.exe" if name == "wt" else None)
    assert plan_pane.maybe_launch_watch_pane(tmp_path / "wt", env=_env(WT_SESSION="1")) == "launched"
    assert "-H" in popped[0] and popped[0][popped[0].index("-s") + 1] == "0.28"


def test_watch_task_uses_caps_for_on_tty_and_fast_mtime_sleep(tmp_path, monkeypatch):
    import io

    plan_model = plan_cli.plan_model
    monkeypatch.setenv("CHAOS_ENGINE_TASKS_DIR", str(tmp_path))
    plan_model.save(
        {
            "schema": plan_model.SCHEMA,
            "task": "tty-job",
            "goal": "G",
            "explanation": "E",
            "revision": 1,
            "approval": {"required": False, "state": "approved", "revision": 1, "by": "", "at": "", "ref": "", "comments": []},
            "steps": [{"id": "s1", "title": "First", "status": "in_progress"}],
            "walkthrough": None,
        }
    )
    called = {"caps_for": False}
    real_caps_for = plan_render.caps_for

    def spy_caps_for(stream=None):
        called["caps_for"] = True
        return real_caps_for(stream)

    monkeypatch.setattr(plan_render, "caps_for", spy_caps_for)
    buf = io.StringIO()
    code = plan_cli.watch_task("tty-job", is_tty=True, poll_s=1.0, sleep=lambda _d: None, out=buf, max_loops=0)
    assert code == 0
    assert called["caps_for"] is True
    rendered = buf.getvalue()
    assert "\033[?2026h" in rendered and "\033[?2026l" in rendered

    slept: list[float] = []
    calls = {"n": 0}

    def fake_sleep(delay: float) -> None:
        slept.append(delay)
        calls["n"] += 1
        if calls["n"] == 1:
            plan_model.on_checkpoint("tty-job", "s1", status="done", now=5)

    monkeypatch.setattr(plan_cli.time, "sleep", fake_sleep)
    plan_cli._sleep_watch(2.0, current="tty-job", latest=False, is_tty=True, sleep=plan_cli.time.sleep)
    assert slept == [0.5]


def test_four_edge_splits_resize_move_and_shell_init(tmp_path, monkeypatch):
    ran: list[list[str]] = []
    monkeypatch.setattr(plan_pane.shutil, "which", lambda n: f"/usr/bin/{n}" if n in {"tmux", "zellij", "kitty", "wezterm"} else None)
    monkeypatch.setattr(plan_pane.subprocess, "run", lambda argv, **_k: ran.append(list(argv)))
    for i, (ed, exp) in enumerate((("bottom", ["-v", "-l", "10"]), ("top", ["-v", "-b", "-l", "10"]), ("right", ["-h", "-l", "40"]), ("left", ["-h", "-b", "-l", "40"]))):
        ran.clear()
        assert plan_pane.maybe_launch_watch_pane(tmp_path / f"t{i}", env=_env(TMUX="1", TMUX_PANE="%1", CHAOS_ENGINE_PLAN_PANE_POSITION=ed)) == "launched"
        assert ran[0][2 : 2 + len(exp)] == exp
    env = _env(TMUX="1", TMUX_PANE="%7")
    plan_pane._atomic(plan_pane.sentinel_path(tmp_path), {"key": "tmux:%7", "pid": os.getpid(), "position": "bottom", "size": 10, "pane_id": "%9"})
    assert plan_pane.resize_watch_pane(tmp_path, "+4", env=env) == "resized:14" and ran[-1] == ["tmux", "resize-pane", "-t", "%9", "-U", "4"]
    assert plan_pane.move_watch_pane(tmp_path, "cycle", env=env) == "moved:right"
    for h in ("agy", "claude", "codex", "grok", "gemini", "opencode"):
        assert f"{h}()" in plan_pane.shell_init_script("zsh") and f"function {h}" in plan_pane.shell_init_script("pwsh")
