"""Issue 549: Linux hook budgets, Windows/macOS p95 cap, session counter."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "ci" / "hook_latency.py"


def _load():
    spec = importlib.util.spec_from_file_location("hook_latency_549", SCRIPT)
    if spec is None or spec.loader is None:
        raise RuntimeError("could not load hook_latency.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


latency = _load()


def _head_sample() -> dict[str, dict[str, float]]:
    head = {"p50": 1.0, "p95": 1.0}
    sample = {name: dict(head) for name in latency.LINUX_BUDGETS}
    sample["pre_bash"] = {"p50": 138.6, "p95": 169.0}
    return sample


def test_old_bash_p50_exits_nonzero_and_head_sample_passes():
    assert latency.OLD_LOADER_BASH_P50_MS == 232.8
    old = _head_sample()
    old["pre_bash"] = {"p50": 232.8, "p95": 169.0}
    failed = latency.linux_failures(old)
    assert any(item.startswith("pre_bash p50 232.8") for item in failed)
    assert latency.compare_exit(old, "linux", None) == 1
    assert latency.compare_exit(_head_sample(), "linux", None) == 0
    assert latency.self_check() == 0


def test_recorded_windows_or_macos_p95_over_20_percent_exits_nonzero():
    recorded = {"pre_bash": {"p50": 100.0, "p95": 100.0}}
    baselines = {"windows": recorded, "macos": dict(recorded)}
    over = {"pre_bash": {"p50": 110.0, "p95": 120.1}}
    assert latency.compare_exit(over, "windows", baselines) == 1
    assert latency.compare_exit(over, "macos", baselines) == 1
    inside = {"pre_bash": {"p50": 110.0, "p95": 120.0}}
    assert latency.compare_exit(inside, "windows", baselines) == 0
    assert latency.compare_exit(over, "windows", {"windows": None}) == 0
    assert latency.compare_exit(over, "macos", {}) == 0


def test_other_os_failures_follow_the_recorded_file(tmp_path: Path, monkeypatch):
    path = tmp_path / "hook_latency_baselines.json"
    path.write_text(json.dumps({"macos": {"stop": {"p95": 50.0}}}) + "\n", encoding="utf-8", )
    monkeypatch.setattr(latency, "BASELINES", path)
    monkeypatch.setattr(latency, "_os_key", lambda: "macos")
    assert latency.other_os_failures({"stop": {"p95": 60.1}})
    assert latency.other_os_failures({"stop": {"p95": 60.0}}) == []
    monkeypatch.setattr(latency, "_os_key", lambda: "windows")
    assert latency.other_os_failures({"stop": {"p95": 999.0}}) == []


def test_first_success_records_baseline_without_failing(tmp_path: Path, monkeypatch):
    path = tmp_path / "hook_latency_baselines.json"
    path.write_text(json.dumps({"note": "keep", "linux": None}) + "\n", encoding="utf-8")
    monkeypatch.setattr(latency, "BASELINES", path)
    report = {"pre_bash": {"p50": 80.0, "p95": 90.0}}
    assert latency.compare_exit(report, "windows", {"note": "keep", "linux": None}) == 0
    assert latency.record_first_baseline(report, "windows") is True
    saved = json.loads(path.read_text(encoding="utf-8"))
    assert saved["note"] == "keep"
    assert saved["linux"] is None
    assert saved["windows"]["pre_bash"] == {"p50": 80.0, "p95": 90.0}
    assert latency.record_first_baseline({"pre_bash": {"p50": 1.0, "p95": 1.0}}, "windows") is False
    assert json.loads(path.read_text(encoding="utf-8"))["windows"]["pre_bash"]["p95"] == 90.0
    assert latency.record_first_baseline(report, "linux") is False


def test_hook_timing_record_increments_persists_and_reads_back(tmp_path: Path):
    from runtime.hook_timing import read, record

    assert record(tmp_path, "PreToolUse", 3.5) == 1
    assert record(tmp_path, "PreToolUse", 1.5) == 2
    report = read(tmp_path)
    assert report["invocations"] == 2
    assert report["milliseconds"] == 5.0
    assert report["by_event"]["PreToolUse"]["invocations"] == 2
    assert read(tmp_path) == report
    text = (tmp_path / ".chaos-engine-state" / "hook-time.jsonl").read_text(encoding="utf-8")
    assert text.count("\n") == 2


def test_bench_env_isolates_home_xdg_and_foreign_host_vars(tmp_path: Path, monkeypatch):
    project = tmp_path / "bench"
    project.mkdir()
    monkeypatch.setenv("HOME", str(tmp_path / "real-home"))
    monkeypatch.setenv("USERPROFILE", str(tmp_path / "real-home"))
    monkeypatch.setenv("XDG_STATE_HOME", str(tmp_path / "real-state"))
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "real-data"))
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "real-localappdata"))
    monkeypatch.setenv("APPDATA", str(tmp_path / "real-appdata"))
    monkeypatch.setenv("CHAOS_ENGINE_STATE_DIR", str(tmp_path / "real-ce-state"))
    monkeypatch.setenv("CE_HOOK_DAEMON", "1")
    monkeypatch.setenv("CODEX_THREAD_ID", "thread-999")
    monkeypatch.setenv("GROK_HOOK_EVENT", "Stop")
    monkeypatch.setenv("CLAUDE_PROJECT_DIR", str(tmp_path / "other"))

    env = latency._bench_env(project)
    bench_home = str(project / ".ce-bench-home")
    assert env["HOME"] == bench_home
    assert env["USERPROFILE"] == bench_home
    assert env["XDG_STATE_HOME"] == str(project / ".ce-bench-home" / ".local" / "state")
    assert env["XDG_DATA_HOME"] == str(project / ".ce-bench-home" / ".local" / "share")
    assert env["LOCALAPPDATA"] == str(project / ".ce-bench-home" / "AppData" / "Local")
    assert env["APPDATA"] == str(project / ".ce-bench-home" / "AppData" / "Roaming")
    for key in ("CHAOS_ENGINE_STATE_DIR", "CE_HOOK_DAEMON", "CODEX_THREAD_ID", "GROK_HOOK_EVENT", "CLAUDE_PROJECT_DIR"):
        assert key not in env


def test_bench_stop_ignores_host_tasks_and_plans(tmp_path: Path, monkeypatch):
    import shutil
    import subprocess

    ambient_state = tmp_path / "host-state" / "chaos-engine" / "tasks" / "slow-task"
    ambient_state.mkdir(parents=True)
    (ambient_state / "slow.plan.json").write_text('{"id": "slow", "steps": [{"id": "s1", "status": "in_progress"}]}', encoding="utf-8")
    (ambient_state / "slow.jsonl").write_text('{"status": "doing", "title": "host backlog"}\n', encoding="utf-8")
    monkeypatch.setenv("XDG_STATE_HOME", str(tmp_path / "host-state"))
    monkeypatch.setenv("HOME", str(tmp_path / "host-home"))

    bench = latency._bench_project()
    try:
        project = Path(bench.name)
        env = latency._bench_env(project)
        payload = latency._payloads("README.md", project)["stop"][1]
        proc = subprocess.run(
            [latency.sys.executable, str(latency.LAUNCH), "claude", "Stop"],
            input=payload,
            capture_output=True,
            text=True,
            cwd=project,
            env=env,
            check=False,
        )
        assert proc.returncode == 0
        assert "slow-task" not in (proc.stdout + proc.stderr)
    finally:
        pyc = Path(env["PYTHONPYCACHEPREFIX"])
        if pyc.exists() and pyc.parent != Path(bench.name):
            shutil.rmtree(pyc, ignore_errors=True)
        bench.cleanup()
