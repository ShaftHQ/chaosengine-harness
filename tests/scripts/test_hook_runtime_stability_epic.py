"""Tests for #668: Stop-loop dedupe, project-root state isolation, and Windows UTF-8."""

from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HARNESS = ROOT / "harness"
if str(HARNESS) not in sys.path:
    sys.path.insert(0, str(HARNESS))

from runtime.repo_layout import hooks_root, installer_entry, tool_entry  # noqa: E402

HOOK = hooks_root(ROOT) / "guard.py"
TOOL = tool_entry(ROOT)


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


GATE = _load("ce_delegation_gate_668", hooks_root(ROOT) / "delegation_gate.py")


class HookRuntimeStability668Tests(unittest.TestCase):
    def _env(self, tmp: Path) -> dict[str, str]:
        env = {
            k: v
            for k, v in os.environ.items()
            if not k.startswith("CHAOS_ENGINE_")
        }
        env.update(
            {
                "TMPDIR": str(tmp),
                "TEMP": str(tmp),
                "TMP": str(tmp),
                "HOME": str(tmp / "home"),
                "XDG_STATE_HOME": str(tmp / "xdg-state"),
                "CHAOS_ENGINE_TASKS_DIR": str(tmp / "tasks"),
                "CHAOS_ENGINE_STORE_REFRESH": "0",
                "PYTHONDONTWRITEBYTECODE": "1",
            }
        )
        return env

    def _run_hook(self, cwd: Path, event: dict, env: dict[str, str]) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(HOOK)],
            input=json.dumps(event),
            capture_output=True,
            text=True,
            check=False,
            cwd=str(cwd),
            env=env,
        )

    def test_stop_dedupe_and_stop_hook_active_breaker(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            tmp = Path(raw)
            project = tmp / "repo"
            (project / ".chaos-engine").mkdir(parents=True)
            (project / ".chaos-engine-state" / "jobs" / "bg-1").mkdir(parents=True)
            (project / ".chaos-engine-state" / "jobs" / "bg-1" / "lease.json").write_text(
                json.dumps(
                    {
                        "state": "running",
                        "pid": os.getpid(),
                        "command": "server",
                        "heartbeat_at": time.time(),
                        "stale_s": 3600,
                    }
                ),
                encoding="utf-8",
            )
            env = self._env(tmp)
            event = {"hook_event_name": "Stop", "session_id": "stop-dedupe-1", "cwd": str(project)}
            first = self._run_hook(project, event, env)
            self.assertEqual(0, first.returncode, first.stderr)
            self.assertIn("Background tasks still running", first.stdout)

            # Second Stop with identical state -> {} (zero repeat)
            second = self._run_hook(project, event, env)
            self.assertEqual(0, second.returncode, second.stderr)
            self.assertEqual("{}", second.stdout.strip())

            # stop_hook_active=True even with changed state -> {} (loop breaker)
            (project / ".chaos-engine-state" / "jobs" / "bg-2").mkdir(parents=True)
            (project / ".chaos-engine-state" / "jobs" / "bg-2" / "lease.json").write_text(
                json.dumps(
                    {
                        "state": "running",
                        "pid": os.getpid(),
                        "command": "worker",
                        "heartbeat_at": time.time(),
                        "stale_s": 3600,
                    }
                ),
                encoding="utf-8",
            )
            retry = self._run_hook(
                project,
                {**event, "stop_hook_active": True},
                env,
            )
            self.assertEqual(0, retry.returncode, retry.stderr)
            self.assertEqual("{}", retry.stdout.strip())

    def test_script_product_paths_ignores_tool_py_and_session_scopes_direct_edits(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            project = Path(raw) / "repo"
            ce_dir = project / ".chaos-engine"
            ce_dir.mkdir(parents=True)
            fake_tool = ce_dir / "tool.py"
            fake_tool.write_text(
                '"""Tool"""\nwith open("foo/bar.py", "w") as f:\n    f.write("x")\n',
                encoding="utf-8",
            )
            (project / ".chaos-engine-state").mkdir(parents=True)

            # Invoking .chaos-engine/tool.py must NOT log quoted path literals inside tool.py
            GATE.writer_block(
                "Bash",
                {"command": "python3 .chaos-engine/tool.py entry --full"},
                ("python3 .chaos-engine/tool.py entry --full",),
                project,
                session_id="sess-a",
            )
            self.assertFalse((project / ".chaos-engine-state" / "direct-edits.jsonl").exists())

            # _script_product_paths excludes .chaos-engine/** and .chaos-engine-state/**
            found = GATE._script_product_paths(
                'open(".chaos-engine/tool.py", "w"); open(".chaos-engine-state/x.txt", "w"); open("src/app.py", "w")',
                project,
            )
            self.assertEqual([(project / "src" / "app.py").resolve().as_posix()], found)

            # Session-scoped stop_summary + TTL filtering
            GATE._log_direct(project, ["src/a.py"], session_id="sess-a")
            GATE._log_direct(project, ["src/b.py"], session_id="sess-b")
            # Inject an expired row for sess-a
            with (project / ".chaos-engine-state" / "direct-edits.jsonl").open("a", encoding="utf-8") as fh:
                fh.write(
                    json.dumps(
                        {
                            "rung": "direct",
                            "line": "rung=direct src/old.py",
                            "recorded_at": time.time() - (GATE.TTL_SECONDS + 100),
                            "session_id": "sess-a",
                        }
                    )
                    + "\n"
                )
            summary_a = GATE.stop_summary(project, session_id="sess-a")
            self.assertIn("direct edits: 1", summary_a)
            self.assertIn("src/a.py", summary_a)
            self.assertNotIn("src/b.py", summary_a)
            self.assertNotIn("src/old.py", summary_a)

    def test_nested_chaos_engine_cwd_writes_state_to_project_root_and_drift_names_path(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            tmp = Path(raw)
            project = tmp / "repo"
            ce_dir = project / ".chaos-engine"
            ce_dir.mkdir(parents=True)
            (project / ".chaos-engine-state").mkdir(parents=True)
            env = self._env(tmp)
            entry_gate = _load("ce_entry_gate_668", hooks_root(ROOT) / "entry_gate.py")
            entry_gate.mark_entrypoint_acked("nested-cwd-sess", root=project)

            # Hook invoked with cwd = <repo>/.chaos-engine
            res = self._run_hook(
                ce_dir,
                {
                    "hook_event_name": "PreToolUse",
                    "tool_name": "Bash",
                    "tool_input": {"command": "rm -rf /tmp/nonexistent-deny-test"},
                    "session_id": "nested-cwd-sess",
                    "tool_use_id": "call-nested-1",
                    "cwd": str(ce_dir),
                },
                env,
            )
            self.assertFalse((ce_dir / ".chaos-engine-state").exists())
            self.assertTrue((project / ".chaos-engine-state").is_dir())
            self.assertEqual(0, res.returncode)

            # Verify install ownership drift names the offending relative path
            install_mod = _load("ce_install_668_drift", installer_entry(ROOT, "install.py"))
            (ce_dir / "manifest.json").write_text(
                json.dumps(
                    {
                        "schemaVersion": install_mod.SCHEMA_VERSION,
                        "source": {"kind": "local", "commit": "a" * 40},
                        "distribution": {"id": "portable", "policySha256": "0" * 64},
                        "hostToken": "0" * 64,
                        "files": {},
                    }
                )
                + "\n",
                encoding="utf-8",
            )
            (ce_dir / ".chaos-engine-state").mkdir(parents=True)
            (ce_dir / ".chaos-engine-state" / "rogue.txt").write_text("x\n", encoding="utf-8")
            with self.assertRaises(ValueError) as ctx:
                install_mod.verify_install(ce_dir)
            self.assertIn(".chaos-engine-state/rogue.txt", str(ctx.exception))

    def test_cp1252_stdout_does_not_crash_tool_entry_or_plan_show(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            tmp = Path(raw)
            env = {
                **self._env(tmp),
                "PYTHONIOENCODING": "cp1252",
            }
            entry_proc = subprocess.run(
                [sys.executable, str(TOOL), "entry", "--full"],
                cwd=str(ROOT),
                env=env,
                capture_output=True,
                check=False,
            )
            self.assertEqual(0, entry_proc.returncode, entry_proc.stderr.decode("utf-8", errors="replace"))

            plan_proc = subprocess.run(
                [
                    sys.executable,
                    str(TOOL),
                    "plan",
                    "new",
                    "cp1252-test",
                    "--from-md",
                    "/dev/stdin",
                ],
                input="- [ ] Verify → Unicode ✓ box ╭─\n",
                cwd=str(ROOT),
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(0, plan_proc.returncode, plan_proc.stderr)
            show_proc = subprocess.run(
                [sys.executable, str(TOOL), "plan", "show", "cp1252-test", "--format", "term"],
                cwd=str(ROOT),
                env=env,
                capture_output=True,
                check=False,
            )
            self.assertEqual(0, show_proc.returncode, show_proc.stderr.decode("utf-8", errors="replace"))


if __name__ == "__main__":
    unittest.main()
