"""Issue 461: untracked host file removals must be marked as removals in dry-run.

The upgrade dry-run plan must match what the upgrade will do to
.cursor/hooks.json and .opencode/plugins/chaos-engine/index.js.
A removal is marked only when the real uninstall would unlink that file.
.agents/hooks.json is not a removal when an installed receipt would write it back.
"""

from __future__ import annotations

import importlib.util
import json
import os
import tempfile
import unittest
import unittest.mock as mock
from contextlib import contextmanager
from pathlib import Path

from tests.scripts import test_chaos_engine_bootstrap as bootstrap_tests
from runtime.repo_layout import ensure_import_path, installer_entry, runtime_root  # noqa: E402


COMMIT = "3" * 40
SOURCE_SKILL = b"new core skill\n"
INSTALLED_SKILL = b"old core skill\n"
SOURCE_README = b"new readme\n"
INSTALLED_README = b"old readme\n"
ADDED = b"new only\n"
REMOVED = b"old only\n"
RETIRED_BYTES = b"retired shim"


def _sha(content: bytes) -> str:
    import hashlib
    return hashlib.sha256(content).hexdigest()


@contextmanager
def _dry_run_env():
    keys = (
        "CHAOS_ENGINE_DRY_RUN",
        "CHAOS_ENGINE_QUIET",
        "CHAOS_ENGINE_OFFLINE",
        "CHAOS_ENGINE_KEEP_EDITS",
        "CHAOS_ENGINE_FORCE",
        "CHAOS_ENGINE_CONSUMER",
        "CHAOS_ENGINE_HOST",
        "CLAUDE_CODE_ENTRYPOINT",
        "CLAUDE_PLUGIN_ROOT",
        "CODEX_HOME",
        "GROK_HOOK_EVENT",
        "CURSOR_AGENT",
        "CURSOR_CONVERSATION_ID",
    )
    saved = {key: os.environ.get(key) for key in keys}
    for key in keys:
        os.environ.pop(key, None)
    os.environ["CHAOS_ENGINE_DRY_RUN"] = "1"
    os.environ["CHAOS_ENGINE_QUIET"] = "1"
    try:
        yield
    finally:
        for key, value in saved.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value


def _source_payload() -> dict[str, bytes]:
    return {
        "skills/chaos-engine/SKILL.md": SOURCE_SKILL,
        "README.md": SOURCE_README,
        "add-me.txt": ADDED,
    }


def _hosts_module():
    from types import SimpleNamespace
    return SimpleNamespace(
        read_receipt=lambda project: ({"after": {}}, b""),
        retired_receipt_paths=lambda previous_after: (),
    )


def _written_hook_surfaces() -> dict[str, str]:
    """Hook surfaces the upgrade writes: receipt paths plus receipt shims."""
    from runtime.hook_surfaces import HOOK_SURFACE_PATHS
    from runtime.hosts import managed_paths

    shim_paths = {
        ".cursor/hooks.json",
        ".opencode/plugins/chaos-engine/index.js",
        ".agents/hooks.json",
    }
    written_paths = set(managed_paths()) | shim_paths
    return {
        host: relative
        for host, relative in HOOK_SURFACE_PATHS.items()
        if relative in written_paths
    }


def _shim_gated_hosts() -> frozenset[str]:
    return frozenset({"cursor", "opencode", "antigravity"})


def _manifest_project(temporary: str) -> Path:
    project = Path(temporary) / "project"
    project.mkdir()
    core = project / ".chaos-engine"
    core.mkdir()
    (core / "manifest.json").write_text(
        json.dumps({"files": {"README.md": _sha(INSTALLED_README)}}),
        encoding="utf-8",
    )
    return project


def _install_dry_run(case: unittest.TestCase, project: Path, *, hosts: str | None = None):
    module = bootstrap_tests.load()
    with _dry_run_env():
        with mock.patch.object(module, "_dry_run_hosts_module", return_value=_hosts_module()), mock.patch.object(
            bootstrap_tests, "source_payload", return_value=_source_payload()
        ), mock.patch.object(module, "_prepare_shaft_addons", return_value=None):
            opener, _calls = bootstrap_tests.ChaosEngineBootstrapTest.opener(case, [(COMMIT, "")])
            kwargs: dict[str, object] = {
                "repository": "ShaftHQ/SHAFT_ENGINE",
                "branch": "main",
                "skip_tools": True,
                "opener": opener,
            }
            if hosts is not None:
                kwargs["hosts"] = hosts
            return module.install_latest(project, **kwargs)


def _install_dry_run_live_hosts(case: unittest.TestCase, project: Path, *, hosts: str | None = None):
    """Dry-run that reads the project host receipt instead of a stub."""
    module = bootstrap_tests.load()
    with _dry_run_env():
        with mock.patch.object(
            bootstrap_tests, "source_payload", return_value=_source_payload()
        ), mock.patch.object(module, "_prepare_shaft_addons", return_value=None):
            opener, _calls = bootstrap_tests.ChaosEngineBootstrapTest.opener(case, [(COMMIT, "")])
            kwargs: dict[str, object] = {
                "repository": "ShaftHQ/SHAFT_ENGINE",
                "branch": "main",
                "skip_tools": True,
                "opener": opener,
            }
            if hosts is not None:
                kwargs["hosts"] = hosts
            return module.install_latest(project, **kwargs)


def _uninstall_unlinks(project: Path, host: str, relative: str) -> bool:
    """True when the real host uninstall would unlink this file. The project stays put."""
    import runtime.hook_surfaces as surfaces

    uninstall = getattr(surfaces, f"uninstall_{host}", None)
    if not callable(uninstall):
        return False
    target = project / relative
    if not target.is_file() or target.is_symlink():
        return False
    with tempfile.TemporaryDirectory() as temporary:
        copy_root = Path(temporary)
        copy = copy_root / relative
        copy.parent.mkdir(parents=True, exist_ok=True)
        copy.write_bytes(target.read_bytes())
        try:
            uninstall(copy_root)
        except (OSError, ValueError, TypeError):
            return False
        return not copy.exists()


class TestIssue461UpgradeDryRun(unittest.TestCase):
    def test_owned_cursor_hosts_removal_plan(self):
        """Case 1: hosts="claude", .cursor/hooks.json is owned -> plan has remove with untracked: true."""
        module = bootstrap_tests.load()

        with tempfile.TemporaryDirectory() as temporary:
            project = Path(temporary) / "project"
            project.mkdir()

            # Create owned .cursor/hooks.json (uninstall_cursor would unlink it)
            cursor_hook = ".cursor/hooks.json"
            (project / cursor_hook).parent.mkdir(parents=True, exist_ok=True)
            owned_bytes = (
                json.dumps({"hooks": {"SessionStart": [{"command": "hooks/launch.py"}]}}) + "\n"
            )
            (project / cursor_hook).write_text(owned_bytes, encoding="utf-8")

            # Create installed project with manifest
            core = project / ".chaos-engine"
            core.mkdir()
            manifest = {"files": {
                "skills/chaos-engine/SKILL.md": _sha(INSTALLED_SKILL),
                "README.md": _sha(INSTALLED_README),
            }}
            (core / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")

            with _dry_run_env():
                opener, _calls = bootstrap_tests.ChaosEngineBootstrapTest.opener(
                    self, [(COMMIT, "")]
                )
                with mock.patch.object(
                    module, "_dry_run_hosts_module", return_value=_hosts_module()
                ), mock.patch.object(
                    bootstrap_tests, "source_payload", return_value=_source_payload()
                ), mock.patch.object(
                    module, "_prepare_shaft_addons", return_value=None
                ):
                    result = module.install_latest(
                        project,
                        repository="ShaftHQ/SHAFT_ENGINE",
                        branch="main",
                        skip_tools=True,
                        opener=opener,
                        hosts="claude",
                    )

            self.assertEqual("dry-run", result["status"])

            plan_paths = {str(row["path"]): row for row in result["plan"]}

            self.assertIn(cursor_hook, plan_paths,
                          f"Plan should contain removal for {cursor_hook}")

            cursor_row = plan_paths[cursor_hook]
            self.assertEqual("remove", cursor_row["action"])
            self.assertTrue(cursor_row.get("untracked", False),
                            f"{cursor_hook} removal should have 'untracked': True")

            self.assertEqual(owned_bytes, (project / cursor_hook).read_text(encoding="utf-8"))

    def test_foreign_cursor_hosts_no_removal_plan(self):
        """Case 2: hosts="claude", .cursor/hooks.json has foreign command -> no remove row."""
        module = bootstrap_tests.load()

        with tempfile.TemporaryDirectory() as temporary:
            project = Path(temporary) / "project"
            project.mkdir()

            # Create .cursor/hooks.json with foreign command (uninstall_cursor returns false)
            cursor_hook = ".cursor/hooks.json"
            (project / cursor_hook).parent.mkdir(parents=True, exist_ok=True)
            (project / cursor_hook).write_text(
                json.dumps({"hooks": {"SessionStart": [{"command": "some/foreign/command"}]}}) + "\n",
                encoding="utf-8",
            )

            # Create installed project with manifest
            core = project / ".chaos-engine"
            core.mkdir()
            manifest = {"files": {
                "skills/chaos-engine/SKILL.md": _sha(INSTALLED_SKILL),
                "README.md": _sha(INSTALLED_README),
            }}
            (core / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")

            with _dry_run_env():
                opener, _calls = bootstrap_tests.ChaosEngineBootstrapTest.opener(
                    self, [(COMMIT, "")]
                )
                with mock.patch.object(
                    module, "_dry_run_hosts_module", return_value=_hosts_module()
                ), mock.patch.object(
                    bootstrap_tests, "source_payload", return_value=_source_payload()
                ), mock.patch.object(
                    module, "_prepare_shaft_addons", return_value=None
                ):
                    result = module.install_latest(
                        project,
                        repository="ShaftHQ/SHAFT_ENGINE",
                        branch="main",
                        skip_tools=True,
                        opener=opener,
                        hosts="claude",
                    )

            self.assertEqual("dry-run", result["status"])

            plan_paths = {str(row["path"]): row for row in result["plan"]}

            # No removal row for foreign cursor hooks file
            self.assertNotIn(cursor_hook, plan_paths,
                             f"Plan should NOT have removal for foreign {cursor_hook}")

            # File should still exist after dry-run
            self.assertTrue((project / cursor_hook).exists(),
                            f"{cursor_hook} should still exist after dry-run")

    def test_cursor_hosts_add_update_not_remove(self):
        """Case 3: hosts="cursor", plan row is add/update, not remove."""
        module = bootstrap_tests.load()

        with tempfile.TemporaryDirectory() as temporary:
            project = Path(temporary) / "project"
            project.mkdir()

            # Create .cursor/hooks.json
            cursor_hook = ".cursor/hooks.json"
            (project / cursor_hook).parent.mkdir(parents=True, exist_ok=True)
            before = json.dumps({"hooks": {"SessionStart": [{"command": "some/foreign/command"}]}}) + "\n"
            (project / cursor_hook).write_text(before, encoding="utf-8")

            # Create installed project with manifest
            core = project / ".chaos-engine"
            core.mkdir()
            manifest = {"files": {
                "skills/chaos-engine/SKILL.md": _sha(INSTALLED_SKILL),
                "README.md": _sha(INSTALLED_README),
            }}
            (core / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")

            with _dry_run_env():
                opener, _calls = bootstrap_tests.ChaosEngineBootstrapTest.opener(
                    self, [(COMMIT, "")]
                )
                with mock.patch.object(
                    module, "_dry_run_hosts_module", return_value=_hosts_module()
                ), mock.patch.object(
                    bootstrap_tests, "source_payload", return_value=_source_payload()
                ), mock.patch.object(
                    module, "_prepare_shaft_addons", return_value=None
                ):
                    result = module.install_latest(
                        project,
                        repository="ShaftHQ/SHAFT_ENGINE",
                        branch="main",
                        skip_tools=True,
                        opener=opener,
                        hosts="cursor",
                    )

            self.assertEqual("dry-run", result["status"])

            plan_paths = {str(row["path"]): row for row in result["plan"]}

            self.assertIn(cursor_hook, plan_paths)
            self.assertIn(plan_paths[cursor_hook]["action"], {"add", "update"})
            self.assertNotEqual("remove", plan_paths[cursor_hook]["action"])
            self.assertEqual(before, (project / cursor_hook).read_text(encoding="utf-8"))

    def test_opencode_marker_and_selection(self):
        """Case 4: .opencode marker presence and opencode selection determine remove/add-update."""
        module = bootstrap_tests.load()

        with tempfile.TemporaryDirectory() as temporary:
            project = Path(temporary) / "project"
            project.mkdir()

            # ---- Sub-test A: marker-prefixed file, opencode not selected ----
            # A marker-prefixed file is remove with untracked: true when opencode is not selected
            opencode_plugin = ".opencode/plugins/chaos-engine/index.js"
            opencode_dir = project / ".opencode" / "plugins" / "chaos-engine"
            opencode_dir.mkdir(parents=True, exist_ok=True)
            (opencode_dir / "index.js").write_text(
                '// ChaosEngine guard bridge\n// some plugin config\n', encoding="utf-8"
            )

            # Create installed project with manifest
            core = project / ".chaos-engine"
            core.mkdir()
            manifest = {"files": {
                "skills/chaos-engine/SKILL.md": _sha(INSTALLED_SKILL),
                "README.md": _sha(INSTALLED_README),
            }}
            (core / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")

            with _dry_run_env():
                opener, _calls = bootstrap_tests.ChaosEngineBootstrapTest.opener(
                    self, [(COMMIT, "")]
                )
                with mock.patch.object(
                    module, "_dry_run_hosts_module", return_value=_hosts_module()
                ), mock.patch.object(
                    bootstrap_tests, "source_payload", return_value=_source_payload()
                ), mock.patch.object(
                    module, "_prepare_shaft_addons", return_value=None
                ):
                    result = module.install_latest(
                        project,
                        repository="ShaftHQ/SHAFT_ENGINE",
                        branch="main",
                        skip_tools=True,
                        opener=opener,
                        hosts="claude",
                    )

            self.assertEqual("dry-run", result["status"])

            plan_paths = {str(row["path"]): row for row in result["plan"]}

            self.assertIn(opencode_plugin, plan_paths,
                          f"Plan should contain removal for {opencode_plugin}")

            opencode_row = plan_paths[opencode_plugin]
            self.assertEqual("remove", opencode_row["action"])
            self.assertTrue(opencode_row.get("untracked", False),
                            f"{opencode_plugin} removal should have 'untracked': True")

            # File should still exist after dry-run (bytes unchanged)
            self.assertTrue(
                (project / ".opencode" / "plugins" / "chaos-engine" / "index.js").exists(),
                f"{opencode_plugin} should still exist after dry-run"
            )

            # ---- Sub-test B: file without markers, opencode not selected ----
            # A file that does not start with those markers is not a remove
            (opencode_dir / "index.js").write_text(
                '// opencode plugin\n', encoding="utf-8"
            )

            with _dry_run_env():
                opener, _calls = bootstrap_tests.ChaosEngineBootstrapTest.opener(
                    self, [(COMMIT, "")]
                )
                with mock.patch.object(
                    module, "_dry_run_hosts_module", return_value=_hosts_module()
                ), mock.patch.object(
                    bootstrap_tests, "source_payload", return_value=_source_payload()
                ), mock.patch.object(
                    module, "_prepare_shaft_addons", return_value=None
                ):
                    result = module.install_latest(
                        project,
                        repository="ShaftHQ/SHAFT_ENGINE",
                        branch="main",
                        skip_tools=True,
                        opener=opener,
                        hosts="claude",
                    )

            self.assertEqual("dry-run", result["status"])

            plan_paths = {str(row["path"]): row for row in result["plan"]}

            # File without markers should NOT be a removal
            self.assertNotIn(opencode_plugin, plan_paths,
                             f"Plan should NOT have removal for non-marker {opencode_plugin}")

            # File should still exist after dry-run
            self.assertTrue(
                (project / ".opencode" / "plugins" / "chaos-engine" / "index.js").exists(),
                f"{opencode_plugin} should still exist after dry-run"
            )

            # ---- Sub-test C: marker-prefixed file, opencode selected ----
            # When opencode is selected, row is add/update and file is unchanged
            (opencode_dir / "index.js").write_text(
                '// ChaosEngine guard bridge\n// some plugin config\n', encoding="utf-8"
            )

            with _dry_run_env():
                opener, _calls = bootstrap_tests.ChaosEngineBootstrapTest.opener(
                    self, [(COMMIT, "")]
                )
                with mock.patch.object(
                    module, "_dry_run_hosts_module", return_value=_hosts_module()
                ), mock.patch.object(
                    bootstrap_tests, "source_payload", return_value=_source_payload()
                ), mock.patch.object(
                    module, "_prepare_shaft_addons", return_value=None
                ):
                    result = module.install_latest(
                        project,
                        repository="ShaftHQ/SHAFT_ENGINE",
                        branch="main",
                        skip_tools=True,
                        opener=opener,
                        hosts="opencode",
                    )

            self.assertEqual("dry-run", result["status"])

            plan_paths = {str(row["path"]): row for row in result["plan"]}

            self.assertIn(opencode_plugin, plan_paths)
            self.assertIn(plan_paths[opencode_plugin]["action"], {"add", "update"})
            self.assertNotEqual("remove", plan_paths[opencode_plugin]["action"])
            self.assertTrue(
                (project / ".opencode" / "plugins" / "chaos-engine" / "index.js").read_text(encoding="utf-8").startswith(
                    "// ChaosEngine guard bridge"
                )
            )

    def test_legacy_opencode_receipt_is_a_removal_when_owned(self):
        """uninstall_opencode also unlinks the legacy receipt plugin."""
        module = bootstrap_tests.load()
        legacy = ".opencode/plugins/chaos-engine-receipt.js"
        with tempfile.TemporaryDirectory() as temporary:
            project = Path(temporary) / "project"
            project.mkdir()
            target = project / legacy
            target.parent.mkdir(parents=True)
            original = "// ChaosEngine research-receipt shim\nowned\n"
            target.write_text(original, encoding="utf-8")
            core = project / ".chaos-engine"
            core.mkdir()
            (core / "manifest.json").write_text(
                json.dumps({"files": {"README.md": _sha(INSTALLED_README)}}),
                encoding="utf-8",
            )
            with _dry_run_env():
                opener, _calls = bootstrap_tests.ChaosEngineBootstrapTest.opener(self, [(COMMIT, "")])
                with mock.patch.object(module, "_dry_run_hosts_module", return_value=_hosts_module()), mock.patch.object(
                    bootstrap_tests, "source_payload", return_value=_source_payload()
                ), mock.patch.object(module, "_prepare_shaft_addons", return_value=None):
                    result = module.install_latest(
                        project,
                        repository="ShaftHQ/SHAFT_ENGINE",
                        branch="main",
                        skip_tools=True,
                        opener=opener,
                        hosts="claude",
                    )
            plan_paths = {str(row["path"]): row for row in result["plan"]}
            self.assertEqual("remove", plan_paths[legacy]["action"])
            self.assertTrue(plan_paths[legacy].get("untracked"))
            self.assertEqual(original, target.read_text(encoding="utf-8"))

    def test_curl_bootstrap_loads_hook_surfaces_from_the_installed_tree(self):
        """A bootstrap with no runtime sibling still plans an owned removal."""
        root = Path(__file__).resolve().parents[2]
        with tempfile.TemporaryDirectory() as temporary:
            temp = Path(temporary)
            alone = temp / "alone"
            alone.mkdir()
            bootstrap_path = alone / "bootstrap.py"
            ensure_import_path(root)
            bootstrap_path.write_bytes(installer_entry(root, "bootstrap.py").read_bytes())
            self.assertFalse((alone / "runtime").exists())
            project = temp / "project"
            project.mkdir()
            installed = project / ".chaos-engine" / "runtime" / "hook_surfaces.py"
            installed.parent.mkdir(parents=True)
            installed.write_bytes((runtime_root(root) / "hook_surfaces.py").read_bytes())
            cursor = project / ".cursor" / "hooks.json"
            cursor.parent.mkdir()
            original = json.dumps({"hooks": {"SessionStart": [{"command": "hooks/launch.py"}]}}) + "\n"
            cursor.write_text(original, encoding="utf-8")
            (project / ".chaos-engine" / "manifest.json").write_text(
                json.dumps({"files": {"README.md": _sha(INSTALLED_README)}}),
                encoding="utf-8",
            )
            spec = importlib.util.spec_from_file_location("ce_bootstrap_alone_461", bootstrap_path)
            self.assertIsNotNone(spec)
            self.assertIsNotNone(spec.loader)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            self.assertNotIn("runtime/hook_surfaces.py", _source_payload())
            with _dry_run_env(), mock.patch.object(
                bootstrap_tests, "source_payload", return_value=_source_payload()
            ):
                opener, _calls = bootstrap_tests.ChaosEngineBootstrapTest.opener(self, [(COMMIT, "")])
                with mock.patch.object(module, "_dry_run_hosts_module", return_value=_hosts_module()), mock.patch.object(
                    module, "_prepare_shaft_addons", return_value=None
                ):
                    result = module.install_latest(
                        project,
                        repository="ShaftHQ/SHAFT_ENGINE",
                        branch="main",
                        skip_tools=True,
                        opener=opener,
                        hosts="claude",
                    )
            plan_paths = {str(row["path"]): row for row in result["plan"]}
            self.assertEqual("remove", plan_paths[".cursor/hooks.json"]["action"])
            self.assertTrue(plan_paths[".cursor/hooks.json"].get("untracked"))
            self.assertEqual(original, cursor.read_text(encoding="utf-8"))

    def test_no_host_flag_plans_shim_writes_not_removals(self):
        """A dry-run with no host flag follows wire_receipt_shims, which writes every shim."""
        module = bootstrap_tests.load()
        with tempfile.TemporaryDirectory() as temporary:
            project = Path(temporary) / "project"
            project.mkdir()
            cursor = project / ".cursor" / "hooks.json"
            cursor.parent.mkdir()
            original = json.dumps({"hooks": {"SessionStart": [{"command": "hooks/launch.py"}]}}) + "\n"
            cursor.write_text(original, encoding="utf-8")
            core = project / ".chaos-engine"
            core.mkdir()
            (core / "manifest.json").write_text(
                json.dumps({"files": {"README.md": _sha(INSTALLED_README)}}),
                encoding="utf-8",
            )
            with _dry_run_env():
                opener, _calls = bootstrap_tests.ChaosEngineBootstrapTest.opener(self, [(COMMIT, "")])
                with mock.patch.object(module, "_dry_run_hosts_module", return_value=_hosts_module()), mock.patch.object(
                    bootstrap_tests, "source_payload", return_value=_source_payload()
                ), mock.patch.object(module, "_prepare_shaft_addons", return_value=None):
                    result = module.install_latest(
                        project,
                        repository="ShaftHQ/SHAFT_ENGINE",
                        branch="main",
                        skip_tools=True,
                        opener=opener,
                    )
            plan_paths = {str(row["path"]): row for row in result["plan"]}
            self.assertIn(plan_paths[".cursor/hooks.json"]["action"], {"add", "update"})
            self.assertNotEqual("remove", plan_paths[".cursor/hooks.json"]["action"])
            self.assertEqual(original, cursor.read_text(encoding="utf-8"))

    def test_written_hook_surfaces_are_in_the_dry_run_plan(self):
        """No host flag lists every HOOK_SURFACE path the upgrade writes, as a shim write."""
        written = _written_hook_surfaces()
        self.assertTrue(written)
        with tempfile.TemporaryDirectory() as temporary:
            project = _manifest_project(temporary)
            result = _install_dry_run(self, project)
        self.assertEqual("dry-run", result["status"])
        plan_paths = {str(row["path"]): row for row in result["plan"]}
        missing = [path for path in written.values() if path not in plan_paths]
        self.assertFalse(
            missing,
            f"upgrade-written hook surfaces missing from dry-run: {missing}",
        )
        for host, path in written.items():
            self.assertIn(plan_paths[path]["action"], {"add", "update"}, host)
            self.assertNotEqual("remove", plan_paths[path]["action"], host)

    def test_receipt_hook_surfaces_stay_planned_when_not_selected(self):
        """A host flag does not drop a receipt hook file the upgrade still writes."""
        from runtime.hosts import managed_paths

        written = _written_hook_surfaces()
        managed = set(managed_paths())
        required = {
            host: path
            for host, path in written.items()
            if path in managed and host not in _shim_gated_hosts()
        }
        self.assertGreaterEqual(
            set(required), {"claude", "codex", "copilot", "gemini", "grok"}
        )
        with tempfile.TemporaryDirectory() as temporary:
            project = _manifest_project(temporary)
            originals: dict[str, bytes] = {}
            for path in required.values():
                target = project / path
                target.parent.mkdir(parents=True, exist_ok=True)
                originals[path] = b'{"foreign": true}\n'
                target.write_bytes(originals[path])
            result = _install_dry_run(self, project, hosts="cursor")
            self.assertEqual("dry-run", result["status"])
            plan_paths = {str(row["path"]): row for row in result["plan"]}
            for host, path in required.items():
                self.assertIn(path, plan_paths, host)
                self.assertEqual("update", plan_paths[path]["action"], host)
                self.assertFalse(plan_paths[path].get("untracked", False), host)
                self.assertEqual(originals[path], (project / path).read_bytes(), host)

    def test_removal_only_when_uninstall_unlinks_an_owned_file(self):
        """Untracked remove only if uninstall unlinks. A kept or foreign file is not a removal."""
        written = _written_hook_surfaces()
        with tempfile.TemporaryDirectory() as temporary:
            project = _manifest_project(temporary)
            originals: dict[str, bytes] = {}
            foreign = b'{"hooks": {"SessionStart": [{"command": "some/foreign/command"}]}}\n'
            for path in written.values():
                target = project / path
                target.parent.mkdir(parents=True, exist_ok=True)
                originals[path] = foreign
                target.write_bytes(foreign)
            cursor = ".cursor/hooks.json"
            originals[cursor] = (
                json.dumps({"hooks": {"SessionStart": [{"command": "hooks/launch.py"}]}}) + "\n"
            ).encode()
            (project / cursor).write_bytes(originals[cursor])
            result = _install_dry_run(self, project, hosts="claude")
            self.assertEqual("dry-run", result["status"])
            plan_paths = {str(row["path"]): row for row in result["plan"]}
            for host, path in written.items():
                row = plan_paths.get(path)
                if _uninstall_unlinks(project, host, path):
                    self.assertIsNotNone(row, host)
                    self.assertEqual("remove", row["action"], host)
                    self.assertTrue(row.get("untracked") is True, host)
                elif row is not None:
                    self.assertNotEqual("remove", row["action"], host)
                self.assertEqual(originals[path], (project / path).read_bytes(), host)
            self.assertNotIn(".opencode/plugins/chaos-engine/index.js", plan_paths)
            self.assertNotIn(
                ".agents/hooks.json",
                {path for path, row in plan_paths.items() if row.get("action") == "remove"},
            )

    def test_agents_hooks_restored_by_receipt_are_not_removed(self):
        """hosts=claude keeps .agents/hooks.json when the installed receipt would write it back.

        The same owned file with no receipt is still a remove. Cursor stays a remove.
        """
        from runtime.hosts import RECEIPT_NAME
        from runtime.hosts import install as install_hosts

        agents = ".agents/hooks.json"
        cursor = ".cursor/hooks.json"
        with tempfile.TemporaryDirectory() as temporary:
            project = Path(temporary) / "project"
            skill = project / ".chaos-engine" / "skills" / "chaos-engine"
            skill.mkdir(parents=True)
            (skill / "SKILL.md").write_text("# C\n", encoding="utf-8")
            install_hosts(project, core_commit="1" * 40)
            hooks = project / agents
            original = hooks.read_bytes()
            self.assertIn(b"hooks/launch.py", original)
            self.assertTrue(_uninstall_unlinks(project, "antigravity", agents))
            cursor_path = project / cursor
            cursor_path.parent.mkdir(parents=True, exist_ok=True)
            cursor_bytes = (
                json.dumps({"hooks": {"SessionStart": [{"command": "hooks/launch.py"}]}}) + "\n"
            ).encode()
            cursor_path.write_bytes(cursor_bytes)
            self.assertTrue(_uninstall_unlinks(project, "cursor", cursor))

            result = _install_dry_run_live_hosts(self, project, hosts="claude")
            self.assertEqual("dry-run", result["status"])
            removed = {
                str(row["path"]) for row in result["plan"] if row.get("action") == "remove"
            }
            self.assertNotIn(agents, removed)
            self.assertIn(cursor, removed)
            cursor_row = {str(row["path"]): row for row in result["plan"]}[cursor]
            self.assertEqual("remove", cursor_row["action"])
            self.assertTrue(cursor_row.get("untracked") is True)
            self.assertEqual(original, hooks.read_bytes())
            self.assertEqual(cursor_bytes, cursor_path.read_bytes())

            (project / RECEIPT_NAME).unlink()
            twin = _install_dry_run_live_hosts(self, project, hosts="claude")
            self.assertEqual("dry-run", twin["status"])
            twin_paths = {str(row["path"]): row for row in twin["plan"]}
            self.assertEqual("remove", twin_paths[agents]["action"])
            self.assertTrue(twin_paths[agents].get("untracked") is True)
            self.assertEqual("remove", twin_paths[cursor]["action"])
            self.assertEqual(original, hooks.read_bytes())
            self.assertEqual(cursor_bytes, cursor_path.read_bytes())
