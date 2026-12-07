"""Project-scope upgrade recreates deleted host skill directories."""

from __future__ import annotations

import importlib.util
import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from runtime.repo_layout import installer_entry, manifest_path  # noqa: E402

COMMIT = "1" * 40
SKILL_DIRS = (
    ".claude/skills/chaos-engine",
    ".agents/skills/chaos-engine",
    ".grok/skills/chaos-engine",
)


def _load_install():
    spec = importlib.util.spec_from_file_location(
        "ce_install_skill_repair", installer_entry(ROOT, "install.py")
    )
    module = importlib.util.module_from_spec(spec)
    if spec.loader is None:
        raise RuntimeError("install.py has no loader")
    spec.loader.exec_module(module)
    return module


INSTALL = _load_install()


def _account_controller(specification: dict):
    def install_account(project, _specification, **_kwargs):
        receipt = {
            "schemaVersion": 2,
            "scope": "user",
            "components": {},
            "commands": {
                "memory-mcp": sys.executable,
                "mempalace-mcp": sys.executable,
                "node": sys.executable,
                "python3": sys.executable,
            },
        }
        project.joinpath(".chaos-engine-dependencies.json").write_text(
            json.dumps(receipt), encoding="utf-8"
        )
        return receipt

    return SimpleNamespace(
        load_specification=lambda _path: specification,
        install_account_dependencies=install_account,
    )


class ProjectScopeSkillRepairTest(unittest.TestCase):
    def test_reinstall_restores_deleted_host_skills_without_scope_leakage(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            project = root / "checkout"
            project.mkdir()
            home = root / "home"
            data = root / "data"
            home.mkdir()
            specification = json.loads(
                manifest_path(ROOT, "dependencies.json").read_text(encoding="utf-8")
            )
            real_load = INSTALL.load_installed_controller

            def _load_installed_controller(installed_root, name):
                controller = real_load(installed_root, name)
                if name == "hosts":
                    def _refuse_plugin_activation(*_args, **_kwargs):
                        raise AssertionError(
                            "install_with_dependencies called activate_detected_plugins under pytest"
                        )

                    controller.activate_detected_plugins = _refuse_plugin_activation
                return controller

            def install():
                with mock.patch.object(
                    INSTALL, "load_dependency_controller", return_value=_account_controller(specification)
                ), mock.patch.object(INSTALL.shutil, "which", return_value=None), mock.patch.object(
                    INSTALL, "load_installed_controller", side_effect=_load_installed_controller
                ):
                    INSTALL.install_with_dependencies(
                        project, ROOT, COMMIT, with_maven_tools=False
                    )

            isolated = {
                "CHAOS_ENGINE_USER_HOME": str(home),
                "CHAOS_ENGINE_USER_DIR": str(data),
                "CHAOS_ENGINE_CONFIG_HOME": str(root / "config"),
                "CHAOS_ENGINE_STATE_DIR": str(root / "state"),
                "CHAOS_ENGINE_CACHE_DIR": str(root / "cache"),
                "GROK_HOME": str(home / ".grok"),
            }
            with mock.patch.dict(os.environ, isolated):
                install()
                present = [project / relative for relative in SKILL_DIRS if (project / relative).is_dir()]
                self.assertGreaterEqual(len(present), 2, [path.name for path in present])
                for path in present:
                    shutil.rmtree(path)
                    self.assertFalse(path.exists())
                install()
                hosts = INSTALL.load_installed_controller(project / ".chaos-engine", "hosts")
                verified = hosts.verify(project, core_commit=COMMIT)
                self.assertEqual("healthy", verified["status"])
                self.assertEqual([], verified.get("mismatches") or [])
                for path in present:
                    self.assertTrue((path / "SKILL.md").is_file(), path)
                claims = [
                    path for path in project.rglob("*") if "chaos-engine-write-claim" in path.name
                ]
                self.assertEqual([], claims)
                for base in (home, data):
                    if not base.exists():
                        continue
                    leaked = [
                        path
                        for path in base.rglob("SKILL.md")
                        if path.parent.name == "chaos-engine" and path.parent.parent.name == "skills"
                    ]
                    self.assertEqual([], leaked)
                user_named = [
                    path for path in project.rglob("*") if path.is_dir() and path.name == "chaos-engine-user"
                ]
                self.assertEqual([], user_named)
