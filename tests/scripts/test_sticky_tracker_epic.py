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
    base = {
        "TERM": "xterm",
        "CHAOS_ENGINE_STICKY_CHECKLIST": "1",
        "CHAOS_ENGINE_PLAN_AUTO_PANE": "1",
    }
    base.update(extra)
    return base


def _plan() -> dict:
    return {
        "explanation": "Ship pane",
        "steps": [
            {"id": "a", "title": "open", "status": "done"},
            {"id": "b", "title": "watch", "status": "in_progress", "activeText": "watching"},
        ],
    }


def test_watch_latest_owns_sentinel_then_clears(tmp_path, monkeypatch):
    seen: dict = {}

    def on_wait():
        seen.update(plan_pane.read_sentinel(tmp_path))

    monkeypatch.setattr(plan_cli.plan_model, "load", lambda _task: None)
    code = plan_cli.watch_task(
        "",
        latest=True,
        sentinel_key="alpha",
        project=tmp_path,
        max_loops=1,
        sleep=lambda _seconds: None,
        on_wait=on_wait,
        out=sys.stdout,
    )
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

    cases = (
        ({"TMUX": "1", "TMUX_PANE": "%1"}, "tmux"),
        ({"ZELLIJ": "1", "ZELLIJ_SESSION_NAME": "main"}, "zellij"),
        ({"KITTY_WINDOW_ID": "9"}, "kitty"),
        ({"WEZTERM_PANE": "1"}, "wezterm"),
    )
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
    result = plan_pane.maybe_launch_watch_pane(tmp_path / "desk", env=_env(DISPLAY=":1"))
    assert result == "launched"
    assert calls[0][0] == "gnome-terminal"


def test_pane_mode_split_window_off_and_ide(tmp_path, monkeypatch):
    popped: list[list[str]] = []
    monkeypatch.setattr(plan_pane.shutil, "which", lambda name: "/usr/bin/gnome-terminal" if name == "gnome-terminal" else None)
    monkeypatch.setattr(plan_pane, "_popen", lambda argv, **_k: popped.append(list(argv)) or "launched")
    monkeypatch.setattr(plan_pane.subprocess, "run", lambda argv, **_k: None)

    split = plan_pane.maybe_launch_watch_pane(
        tmp_path / "split",
        env=_env(DISPLAY=":1", CHAOS_ENGINE_PLAN_PANE_MODE="split-only"),
    )
    assert split == "no-multiplexer"
    assert popped == []

    window = plan_pane.maybe_launch_watch_pane(
        tmp_path / "win",
        env=_env(TMUX="1", TMUX_PANE="%1", DISPLAY=":1", CHAOS_ENGINE_PLAN_PANE_MODE="window"),
    )
    assert window == "launched"
    assert popped[0][0] == "gnome-terminal"

    off = plan_pane.maybe_launch_watch_pane(
        tmp_path / "off",
        env=_env(CHAOS_ENGINE_PLAN_PANE_MODE="off"),
    )
    assert off == "disabled"

    ide = plan_pane.maybe_launch_watch_pane(
        tmp_path / "ide",
        env=_env(DISPLAY=":1", TERM_PROGRAM="vscode"),
    )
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
    assert row.choices == ("auto", "split-only", "window", "off")
    assert row.env == ("CHAOS_ENGINE_PLAN_PANE_MODE",)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("CI", "1")
    assert plan_cli.main(["pane", "status"]) == 0
    assert plan_cli.main(["pane", "open"]) == 0
    assert plan_cli.main(["pane", "close"]) == 0
