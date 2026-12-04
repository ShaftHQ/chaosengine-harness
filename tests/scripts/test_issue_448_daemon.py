"""Issue 448: opt-in hook daemon, idle cutoff, and the safe Read fast path."""

from __future__ import annotations

import os
import statistics
import subprocess
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from runtime.repo_layout import hooks_root  # noqa: E402

from hooks.fast_path import safe_read  # noqa: E402
from hooks.hook_daemon import Worker, ask, idle_expired, serve  # noqa: E402


def test_idle_cutoff_uses_the_clock() -> None:
    now = [0.0]
    worker = Worker(lambda: now[0])
    assert worker.poll() is True
    now[0] = 299.999
    assert idle_expired(0.0, now[0]) is False
    assert worker.poll() is True
    now[0] = 300.0
    assert idle_expired(0.0, now[0]) is True
    assert worker.poll() is False
    assert worker.alive is False


def test_missing_worker_falls_back_to_cold_start(tmp_path: Path) -> None:
    env = os.environ.copy()
    env["CE_HOOK_DAEMON"] = "1"
    env["CE_HOOK_DAEMON_SOCK"] = str(tmp_path / "absent.sock")
    payload = '{"hook_event_name":"PreToolUse","tool_name":"Read","tool_input":{"file_path":"missing.txt"}}'
    completed = subprocess.run(
        [sys.executable, str(hooks_root(ROOT) / "kernel.py")],
        input=payload,
        capture_output=True,
        text=True,
        cwd=tmp_path,
        env=env,
        check=False,
    )
    assert completed.returncode == 0, completed.stderr


def test_worker_round_trip_median_is_under_3ms(tmp_path: Path) -> None:
    path = tmp_path / "hook.sock"
    thread = threading.Thread(target=serve, args=(path,), daemon=True)
    thread.start()
    deadline = time.monotonic() + 2
    while not path.exists() and time.monotonic() < deadline:
        time.sleep(0.01)
    assert path.exists()
    assert ask(path, "warmup") == "warmup"
    samples = []
    for index in range(20):
        started = time.perf_counter()
        answer = ask(path, f"ping-{index}")
        samples.append((time.perf_counter() - started) * 1000)
        assert answer == f"ping-{index}"
    assert statistics.median(samples) < 3


def test_safe_read_skips_the_heavy_stacks(tmp_path: Path) -> None:
    target = tmp_path / "notes.txt"
    target.write_text("hello\n", encoding="utf-8")
    payload = (
        '{"hook_event_name":"PreToolUse","tool_name":"Read",'
        '"tool_input":{"file_path":"notes.txt"}}'
    )
    assert safe_read(
        {"hook_event_name": "PreToolUse", "tool_name": "Read", "tool_input": {"file_path": "notes.txt"}},
        tmp_path,
    )
    assert not safe_read(
        {"hook_event_name": "PreToolUse", "tool_name": "Read", "tool_input": {"file_path": ".env"}},
        tmp_path,
    )
    completed = subprocess.run(
        [sys.executable, "-X", "importtime", str(hooks_root(ROOT) / "kernel.py")],
        input=payload,
        capture_output=True,
        text=True,
        cwd=tmp_path,
        env=os.environ.copy(),
        check=False,
    )
    assert completed.returncode == 0, completed.stderr
    trace = completed.stderr
    for banned in ("runtime/stores.py", "runtime/hosts.py", "hooks/guard_parts", "retrieve_justification"):
        assert banned not in trace, banned
