"""Issue 607: Codex must see a fresh marketplace path or fail soft."""

from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import os
import tempfile
import unittest
import unittest.mock as mock
from pathlib import Path

from runtime.repo_layout import runtime_root

ROOT = Path(__file__).resolve().parents[2]
HOSTS = runtime_root(ROOT) / "hosts.py"
PLUGIN_NAMES = ("chaos-engine", "caveman", "ponytail", "icm-architect")
RESOLVE_ERROR = (
    "failed to resolve local marketplace source path: "
    "The system cannot find the file specified. (os error 2)"
)


def load_hosts():
    spec = importlib.util.spec_from_file_location("ce_hosts_issue_607", HOSTS)
    if spec is None or spec.loader is None:
        raise RuntimeError("hosts.py could not be loaded")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def seed_plugins(project: Path) -> None:
    for name in PLUGIN_NAMES:
        manifest = project / "plugins" / name / ".codex-plugin" / "plugin.json"
        manifest.parent.mkdir(parents=True)
        manifest.write_text(
            json.dumps({"name": name, "version": "1.2.3"}) + "\n",
            encoding="utf-8",
        )


def installed_project(module, root_dir: Path) -> Path:
    project = root_dir / "consumer"
    skill = project / ".chaos-engine/skills/chaos-engine/SKILL.md"
    skill.parent.mkdir(parents=True)
    skill.write_text("# ChaosEngine\n", encoding="utf-8")
    seed_plugins(project)
    module.install(project, core_commit="1" * 40)
    install_py = project / ".chaos-engine" / "install.py"
    install_py.write_bytes(b"print('keep')\n")
    return project


class CodexFreshMarketplaceTests(unittest.TestCase):
    def test_child_enoent_soft_fails_and_logs_absolute_path(self):
        module = load_hosts()
        with tempfile.TemporaryDirectory() as temporary:
            root_dir = Path(temporary)
            data = root_dir / "data"
            project = installed_project(module, root_dir)
            install_py = project / ".chaos-engine" / "install.py"
            payload = install_py.read_bytes()
            adds: list[str] = []

            def runner(command, **_options):
                joined = " ".join(command[1:])
                if "marketplace add" in joined:
                    adds.append(command[4] if len(command) > 4 else "")
                    return mock.Mock(returncode=1, stdout="", stderr=RESOLVE_ERROR)
                if "marketplace list" in joined:
                    return mock.Mock(
                        returncode=0,
                        stdout=json.dumps({"marketplaces": []}),
                        stderr="",
                    )
                if "plugin list" in joined:
                    return mock.Mock(
                        returncode=0,
                        stdout=json.dumps({"installed": [], "available": []}),
                        stderr="",
                    )
                raise AssertionError(command)

            stderr = io.StringIO()
            with mock.patch.dict(
                os.environ,
                {"XDG_DATA_HOME": str(data), "LOCALAPPDATA": str(data)},
            ):
                with mock.patch.object(module, "codex_child_sees_path", return_value=True):
                    with contextlib.redirect_stderr(stderr):
                        receipt = module.activate_detected_plugins(
                            project,
                            runner=runner,
                            which=lambda name: name if name == "codex" else None,
                        )
            logged = stderr.getvalue()
            path = receipt["codexMarketplacePath"]
            self.assertEqual(adds, [path, path])
            self.assertIn(f"ChaosEngine Codex marketplace path: {path}", logged)
            self.assertIn("CE-INSTALL-CODEX-MARKETPLACE", receipt["codexMarketplaceError"])
            self.assertIn(path, receipt["codexMarketplaceError"])
            self.assertTrue(Path(path).is_dir())
            self.assertEqual(payload, install_py.read_bytes())
            self.assertEqual([], receipt["createdMarketplaces"])

    def test_invisible_child_skips_add_and_keeps_core(self):
        module = load_hosts()
        with tempfile.TemporaryDirectory() as temporary:
            root_dir = Path(temporary)
            data = root_dir / "data"
            project = installed_project(module, root_dir)
            install_py = project / ".chaos-engine" / "install.py"
            payload = install_py.read_bytes()
            adds = []

            def runner(command, **_options):
                joined = " ".join(command[1:])
                if "marketplace add" in joined:
                    adds.append(command)
                    return mock.Mock(returncode=0, stdout="{}", stderr="")
                if "marketplace list" in joined:
                    return mock.Mock(
                        returncode=0,
                        stdout=json.dumps({"marketplaces": []}),
                        stderr="",
                    )
                if "plugin list" in joined:
                    return mock.Mock(
                        returncode=0,
                        stdout=json.dumps({"installed": [], "available": []}),
                        stderr="",
                    )
                raise AssertionError(command)

            with mock.patch.dict(
                os.environ,
                {"XDG_DATA_HOME": str(data), "LOCALAPPDATA": str(data)},
            ):
                with mock.patch.object(module, "codex_child_sees_path", return_value=False):
                    receipt = module.activate_detected_plugins(
                        project,
                        runner=runner,
                        which=lambda name: name if name == "codex" else None,
                    )
            self.assertEqual(adds, [])
            self.assertIn("child cannot resolve", receipt["codexMarketplaceError"])
            self.assertTrue(Path(receipt["codexMarketplacePath"]).is_absolute())
            self.assertEqual(payload, install_py.read_bytes())

    def test_already_added_marketplace_is_not_an_error(self):
        module = load_hosts()
        with tempfile.TemporaryDirectory() as temporary:
            root_dir = Path(temporary)
            data = root_dir / "data"
            project = installed_project(module, root_dir)
            state = {"path": "", "name": ""}

            def runner(command, **_options):
                joined = " ".join(command[1:])
                if "marketplace add" in joined:
                    state["path"] = command[4]
                    state["name"] = Path(command[4]).name
                    return mock.Mock(
                        returncode=1,
                        stdout=json.dumps({"alreadyAdded": True}),
                        stderr="",
                    )
                if "marketplace list" in joined:
                    rows = (
                        [{"name": state["name"], "root": state["path"]}]
                        if state["path"]
                        else []
                    )
                    return mock.Mock(
                        returncode=0,
                        stdout=json.dumps({"marketplaces": rows}),
                        stderr="",
                    )
                if "plugin list" in joined:
                    records = []
                    if state["path"]:
                        for plugin in PLUGIN_NAMES:
                            manifest = json.loads(
                                (project / "plugins" / plugin / ".codex-plugin" / "plugin.json").read_text(
                                    encoding="utf-8"
                                )
                            )
                            records.append(
                                {
                                    "pluginId": f"{plugin}@{state['name']}",
                                    "version": manifest["version"],
                                    "installed": True,
                                    "enabled": True,
                                    "source": {"path": str(Path(state["path"]) / f"plugins/{plugin}")},
                                }
                            )
                    return mock.Mock(
                        returncode=0,
                        stdout=json.dumps({"installed": records, "available": []}),
                        stderr="",
                    )
                if "plugin add" in joined:
                    return mock.Mock(returncode=0, stdout="{}", stderr="")
                raise AssertionError(command)

            with mock.patch.dict(
                os.environ,
                {"XDG_DATA_HOME": str(data), "LOCALAPPDATA": str(data)},
            ):
                with mock.patch.object(module, "codex_child_sees_path", return_value=True):
                    receipt = module.activate_detected_plugins(
                        project,
                        runner=runner,
                        which=lambda name: name if name == "codex" else None,
                    )
            self.assertTrue(state["path"])
            self.assertNotIn("codexMarketplaceError", receipt)
            self.assertEqual(["codex"], receipt["createdMarketplaces"])
            self.assertEqual("healthy", receipt["clients"]["codex"]["status"])
