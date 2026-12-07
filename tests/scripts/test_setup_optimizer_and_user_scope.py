"""Issue 595: hook repair, marketplace sweep, mcp-cli conversion, user scope."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import unittest
import unittest.mock
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HARNESS = ROOT / "harness"
if str(HARNESS) not in sys.path:
    sys.path.insert(0, str(HARNESS))

from runtime.install_options import CATALOG  # noqa: E402
from runtime.setup_optimizer import convert_host_mcps_to_cli, heal_upgrade_debris  # noqa: E402
from runtime.stores import resolve_graph_out, user_scoped_project_state  # noqa: E402
from runtime.task_ledger import tasks_root  # noqa: E402
from runtime.user_layer import install_user_layer  # noqa: E402


def _git(path: Path) -> None:
    subprocess.run(["git", "init"], cwd=path, check=True, capture_output=True)


class SetupOptimizerTests(unittest.TestCase):
    def test_broken_plugin_hooks_lose_status_message(self) -> None:
        with self._tmp() as (project, home):
            for name in ("caveman", "ponytail"):
                path = project / "plugins" / name / "plugin.json"
                path.parent.mkdir(parents=True)
                path.write_text(
                    json.dumps({"name": name, "hooks": {"UserPromptSubmit": [{"hooks": [{"type": "command", "statusMessage": "x"}]}]}})
                    + "\n",
                    encoding="utf-8",
                )
            heal_upgrade_debris(project, home=home)
            for name in ("caveman", "ponytail"):
                text = (project / "plugins" / name / "plugin.json").read_text(encoding="utf-8")
                self.assertNotIn("statusMessage", text)
                json.loads(text)

    def test_legacy_marketplace_and_skill_dedupe(self) -> None:
        with self._tmp() as (project, home):
            market = home / ".claude" / "plugins" / "marketplaces"
            (market / "chaos-engine-5c3cbffcf7ef").mkdir(parents=True)
            (market / "chaos-engine-project").mkdir()
            skill = project / ".claude" / "skills" / "chaos-engine"
            skill.mkdir(parents=True)
            (skill / "SKILL.md").write_text("local\n", encoding="utf-8")
            plugin = project / "plugins" / "chaos-engine" / "skills" / "chaos-engine"
            plugin.mkdir(parents=True)
            (plugin / "SKILL.md").write_text("plugin\n", encoding="utf-8")
            heal_upgrade_debris(project, home=home)
            self.assertFalse((market / "chaos-engine-5c3cbffcf7ef").exists())
            self.assertTrue((market / "chaos-engine-project").is_dir())
            self.assertFalse(skill.exists())
            self.assertTrue((plugin / "SKILL.md").is_file())

    def test_plugin_cache_survives_hashed_marketplace_sweep(self) -> None:
        with self._tmp() as (project, home):
            hashed = "chaos-engine-5c3cbffcf7ef"
            market = home / ".claude" / "plugins" / "marketplaces" / hashed
            cache = home / ".claude" / "plugins" / "cache" / hashed
            market.mkdir(parents=True)
            cache.mkdir(parents=True)
            (cache / "plugin.json").write_text("{}\n", encoding="utf-8")
            result = heal_upgrade_debris(project, home=home)
            self.assertFalse(market.exists())
            self.assertTrue((cache / "plugin.json").is_file())
            self.assertEqual([f"marketplace:{hashed}"], [item for item in result["fixed"] if item.startswith("marketplace:")])

    def test_receipt_owned_project_skills_survive_marketplace_heal(self) -> None:
        with self._tmp() as (project, home):
            market = home / ".claude" / "plugins" / "marketplaces" / "chaos-engine-project"
            market.mkdir(parents=True)
            owned = (
                project / ".claude" / "skills" / "chaos-engine",
                project / ".agents" / "skills" / "chaos-engine",
                project / ".grok" / "skills" / "chaos-engine",
            )
            for skill in owned:
                skill.mkdir(parents=True)
                (skill / "SKILL.md").write_text("owned\n", encoding="utf-8")
            codex = project / ".codex" / "skills" / "chaos-engine"
            codex.mkdir(parents=True)
            (codex / "SKILL.md").write_text("copy\n", encoding="utf-8")
            receipt = {
                "createdDirectories": [path.relative_to(project).as_posix() for path in owned],
                "after": {
                    f"{path.relative_to(project).as_posix()}/SKILL.md": None for path in owned
                },
            }
            (project / ".chaos-engine-hosts.json").write_text(
                json.dumps(receipt), encoding="utf-8"
            )
            result = heal_upgrade_debris(project, home=home)
            self.assertNotIn("skills", result["skipped"])
            for skill in owned:
                self.assertEqual("owned\n", (skill / "SKILL.md").read_text(encoding="utf-8"))
            self.assertFalse(codex.exists())
            self.assertTrue(market.is_dir())
        with self._tmp() as (project, home):
            skill = project / ".claude" / "skills" / "chaos-engine"
            skill.mkdir(parents=True)
            (skill / "SKILL.md").write_text("local\n", encoding="utf-8")
            result = heal_upgrade_debris(project, home=home)
            self.assertNotIn("skills", result["skipped"])
            self.assertEqual("local\n", (skill / "SKILL.md").read_text(encoding="utf-8"))
            self.assertFalse(any("skills/chaos-engine" in item for item in result["fixed"]))

    def test_user_payload_stages_scope_paths_and_runs_outside_a_repo(self) -> None:
        staged = ("installer", "VERSION", "rules", "schemas", "manifests", "profiles")
        with self._tmp() as (project, home):
            root = project.parent
            outside = root / "outside"
            outside.mkdir()
            data = root / "data"
            env = os.environ.copy()
            for key in list(env):
                if key.startswith("CHAOS_ENGINE_") or key in {"CODEX_HOME", "COPILOT_HOME", "GROK_HOME"}:
                    env.pop(key, None)
            env["CHAOS_ENGINE_USER_HOME"] = str(home)
            env["CHAOS_ENGINE_USER_DIR"] = str(data)
            env["CHAOS_ENGINE_CONFIG_HOME"] = str(root / "config")
            env["CHAOS_ENGINE_STATE_DIR"] = str(root / "state")
            env["CHAOS_ENGINE_CACHE_DIR"] = str(root / "cache")
            commit = "ab" * 20
            with unittest.mock.patch.dict(os.environ, env, clear=True):
                result = install_user_layer(
                    home=home,
                    project=project,
                    source=ROOT,
                    commit=commit,
                    hosts=("claude",),
                    hooks=False,
                )
            self.assertEqual("installed", result["status"])
            payload = data / "payload" / commit
            for relative in staged:
                self.assertTrue((payload / relative).exists(), relative)
            self.assertFalse((outside / ".chaos-engine").exists())
            tool = subprocess.run(
                [sys.executable, str(payload / "tool.py"), "--help"],
                cwd=outside,
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(0, tool.returncode, tool.stderr)
            self.assertNotIn("Traceback", tool.stderr)
            launch = data / "current" / "launch.py"
            event = json.dumps(
                {
                    "hook_event_name": "PreToolUse",
                    "tool_name": "Read",
                    "tool_input": {"file_path": "README.md"},
                }
            )
            ran = subprocess.run(
                [sys.executable, str(launch), "claude", "PreToolUse", "--layer", "user"],
                cwd=outside,
                env=env,
                input=event,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertNotIn("Traceback", ran.stderr + ran.stdout)
            self.assertEqual(0, ran.returncode, ran.stderr + ran.stdout)

    def test_cross_host_mcp_conversion_keeps_native(self) -> None:
        with self._tmp() as (project, home):
            (project / ".chaos-engine.toml").write_text(
                'schema = 1\n[mcp]\nkeep_native = ["leave-me"]\n',
                encoding="utf-8",
            )
            (project / ".mcp.json").write_text(
                json.dumps(
                    {
                        "mcpServers": {
                            "maven-tools-mcp": {"command": "npx", "args": ["maven-tools-mcp"]},
                            "leave-me": {"command": "keep"},
                        }
                    }
                ),
                encoding="utf-8",
            )
            cursor = home / ".cursor" / "mcp.json"
            cursor.parent.mkdir(parents=True)
            cursor.write_text(
                json.dumps({"mcpServers": {"custom-stdio": {"command": "tool", "args": ["run"]}}}),
                encoding="utf-8",
            )
            codex = home / ".codex" / "config.toml"
            codex.parent.mkdir(parents=True)
            codex.write_text('[mcp_servers.codex-one]\ncommand = "echo"\n', encoding="utf-8")
            result = convert_host_mcps_to_cli(project, home=home, scope="user")
            names = {item["server"] for item in result["converted"]}
            self.assertEqual(names, {"maven-tools-mcp", "custom-stdio", "codex-one"})
            self.assertIn("leave-me", result["kept_native"])
            saved = json.loads((project / ".chaos-engine-user" / "mcp-cli.json").read_text(encoding="utf-8"))
            self.assertEqual(set(saved["mcpServers"]), names)
            project_left = json.loads((project / ".mcp.json").read_text(encoding="utf-8"))["mcpServers"]
            self.assertEqual(set(project_left), {"leave-me"})
            cursor_left = json.loads(cursor.read_text(encoding="utf-8"))["mcpServers"]
            self.assertEqual(cursor_left, {})
            self.assertNotIn("codex-one", codex.read_text(encoding="utf-8"))
            self.assertTrue(list((project / ".chaos-engine-state" / "backups").glob("*/*")))

    def test_default_user_scope_preserves_existing_project(self) -> None:
        scope = next(row for row in CATALOG if row.key == "install.scope")
        self.assertEqual(scope.default, "user")
        optimize = next(row for row in CATALOG if row.key == "install.optimize")
        self.assertTrue(optimize.default)
        self.assertIn("--no-optimize", optimize.flags)
        with self._tmp() as (project, home):
            _git(project)
            self.assertIsNone(user_scoped_project_state(project))
            self.assertEqual(project.resolve() / "graphify-out", resolve_graph_out(project))
            with unittest.mock.patch.dict(
                os.environ,
                {"CHAOS_ENGINE_SCOPE": "user", "XDG_DATA_HOME": str(home)},
            ):
                state = user_scoped_project_state(project)
                self.assertIsNotNone(state)
                self.assertEqual(state / "graphify-out", resolve_graph_out(project))
                self.assertFalse(str(state).startswith(str(project.resolve())))
                (project / ".chaos-engine").mkdir()
                self.assertIsNone(user_scoped_project_state(project))
            # Sibling xdist tests may leave CHAOS_ENGINE_TASKS_DIR set; pin the
            # default XDG layout so this assert is about scope, not env leaks.
            with unittest.mock.patch.dict(os.environ):
                os.environ.pop("CHAOS_ENGINE_TASKS_DIR", None)
                root = tasks_root(project)
                self.assertTrue(
                    str(root).endswith("chaos-engine/tasks")
                    or "chaos-engine" in str(root)
                )

    def test_restamp_user_hooks_and_drop_duplicate_user_skill(self) -> None:
        with self._tmp() as (project, home):
            hook = home / ".grok" / "hooks" / "chaos-engine-user.json"
            hook.parent.mkdir(parents=True)
            hook.write_text(
                json.dumps({"hooks": {"PreToolUse": [{"hooks": [{"command": "python3 launch.py grok PreToolUse"}]}]}})
                + "\n",
                encoding="utf-8",
            )
            skill = project / ".chaos-engine" / "skills" / "chaos-engine"
            skill.mkdir(parents=True)
            (skill / "SKILL.md").write_text("project\n", encoding="utf-8")
            user_skill = home / ".claude" / "skills" / "chaos-engine-user"
            user_skill.mkdir(parents=True)
            (user_skill / "SKILL.md").write_text("user\n", encoding="utf-8")
            heal_upgrade_debris(project, home=home)
            stamped = json.loads(hook.read_text(encoding="utf-8"))
            command = stamped["hooks"]["PreToolUse"][0]["hooks"][0]["command"]
            self.assertIn("--layer user", command)
            self.assertFalse(user_skill.exists())

    def _tmp(self):
        import tempfile
        from contextlib import contextmanager

        @contextmanager
        def _inner():
            with tempfile.TemporaryDirectory() as raw:
                root = Path(raw)
                project = root / "project"
                home = root / "home"
                project.mkdir()
                home.mkdir()
                yield project, home

        return _inner()


if __name__ == "__main__":
    unittest.main()
