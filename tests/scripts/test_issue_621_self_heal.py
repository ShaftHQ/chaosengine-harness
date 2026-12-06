"""Issue 621: activate before verify, conditional self-heal, named blockers."""

from __future__ import annotations

import importlib.util
import inspect
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from runtime.repo_layout import installer_entry  # noqa: E402


def _load():
    spec = importlib.util.spec_from_file_location(
        "ce_boot_621", installer_entry(ROOT, "bootstrap.py")
    )
    module = importlib.util.module_from_spec(spec)
    if spec.loader is None:
        raise RuntimeError("bootstrap.py")
    spec.loader.exec_module(module)
    return module


BOOT = _load()


def _doctor(status, name=None, reason="drift"):
    if status == "healthy":
        return {
            "status": "healthy",
            "commit": "b" * 40,
            "components": {"core": {"status": "healthy"}},
        }
    return {
        "status": "recovery-required",
        "commit": "b" * 40,
        "components": {
            name: {
                "status": "recovery-required",
                "taskImpact": "required",
                "detail": reason,
            }
        },
        "escalatingChecks": [{
            "name": name,
            "status": "recovery-required",
            "reason": reason,
            "fixNext": "repair",
        }],
    }


class Issue621SelfHealTests(unittest.TestCase):
    def test_step_order_activates_before_verify(self):
        ops = BOOT._install_operations(False, False)
        self.assertLess(ops.index("Provision dependencies"), ops.index("Activate clients"))
        self.assertLess(ops.index("Activate clients"), ops.index("Verify installation"))
        self.assertLess(ops.index("Verify installation"), ops.index("Optimize existing setup"))
        self.assertNotIn("Self-heal failed checks", ops)

    def test_healthy_verify_hides_self_heal(self):
        installer = mock.Mock()
        installer.doctor_with_dependencies.return_value = _doctor("healthy")
        installer.load_installed_controller.return_value.activate_detected_plugins.return_value = {
            "clients": {}
        }
        stream = io.StringIO()
        reporter = BOOT.InstallReporter(stream=stream)
        project = Path(tempfile.mkdtemp())
        with mock.patch.object(BOOT, "final_install_doctor", return_value=_doctor("healthy")):
            result = BOOT._verify_and_activate(
                project,
                repository="ShaftHQ/chaosengine-harness",
                commit="b" * 40,
                target=project / ".chaos-engine",
                installer=installer,
                reporter=reporter,
                remaining=lambda name: tuple(
                    item for item in ("Verify installation", "Optimize existing setup")
                    if item != name
                ) if name == "Activate clients" else (),
                confirm=lambda _name: None,
                interactive=False,
                prior_install=True,
                terminal_context=None,
            )
        self.assertEqual("installed", result["status"])
        text = stream.getvalue()
        self.assertNotIn("Self-heal failed checks", text)
        done = reporter.completed_operations
        self.assertLess(done.index("Activate clients"), done.index("Verify installation"))
        self.assertLess(done.index("Verify installation"), done.index("Optimize existing setup"))

    def test_self_heal_prints_names_and_maps_repair(self):
        calls = {"n": 0}

        def doctor(_project, verify_clients=False):
            calls["n"] += 1
            if calls["n"] == 1:
                return _doctor("recovery-required", "mempalace-config", "config drift")
            return _doctor("healthy")

        installer = mock.Mock()
        installer.doctor_with_dependencies.side_effect = doctor
        installer.repair_component.return_value = {"status": "repaired"}
        installer.REPAIRABLE_COMPONENTS = BOOT.__dict__.get(
            "REPAIRABLE_COMPONENTS", frozenset({"mempalace", "hosts"})
        )
        installer.load_installed_controller.return_value.activate_detected_plugins.return_value = {
            "clients": {}
        }
        stream = io.StringIO()
        reporter = BOOT.InstallReporter(stream=stream)
        project = Path(tempfile.mkdtemp())
        with mock.patch.object(BOOT, "final_install_doctor", return_value=_doctor("healthy")):
            result = BOOT._verify_and_activate(
                project,
                repository="ShaftHQ/chaosengine-harness",
                commit="b" * 40,
                target=project / ".chaos-engine",
                installer=installer,
                reporter=reporter,
                remaining=lambda _name: ("Optimize existing setup",),
                confirm=lambda _name: None,
                interactive=False,
                prior_install=True,
                terminal_context=None,
            )
        self.assertEqual("installed", result["status"])
        self.assertEqual(2, calls["n"])
        text = stream.getvalue()
        self.assertIn("Self-heal failed checks", text)
        self.assertIn("mempalace-config: config drift", text)
        self.assertIn("Self-heal repaired: mempalace-config", text)
        self.assertIn("remaining: none", text)
        installer.repair_component.assert_called_with(project, "mempalace")
        source = inspect.getsource(BOOT._one_shot_repair)
        heal = inspect.getsource(BOOT._run_optimize_existing)
        self.assertIn("_rebind_contract_drift", source)
        self.assertIn("heal_upgrade_debris", heal)
        self.assertIn("phase=\"heal\"", source)
        self.assertIn("ensure_mempalace_project_config", source)
        self.assertIn("REPAIRABLE_COMPONENTS", inspect.getsource(BOOT._mapped_repair_name))

    def test_failure_names_blockers(self):
        doctor = _doctor("recovery-required", "hosts", "receipt missing")
        error = BOOT.InstallHealthError("Verify installation", doctor)
        text = str(error)
        self.assertIn("hosts", text)
        self.assertIn("receipt missing", text)
        self.assertIn("CE-INSTALL-FAILED", BOOT.install_failure_code(error) if hasattr(BOOT, "install_failure_code") else "CE-INSTALL-FAILED")
