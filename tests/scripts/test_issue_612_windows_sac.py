"""Issue #612: PowerShell 7 PSModulePath false SAC block and unsigned uv launchers."""

from __future__ import annotations

import importlib.util
import os
import subprocess
import sys
import tempfile
import unittest
import unittest.mock as mock
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from runtime.repo_layout import runtime_root  # noqa: E402

CONTROLLER = runtime_root(ROOT) / "dependencies.py"


def load_controller():
    spec = importlib.util.spec_from_file_location("ce_issue_612_dependencies", CONTROLLER)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"could not load {CONTROLLER}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class AuthenticodeProbeTest(unittest.TestCase):
    def setUp(self):
        self.module = load_controller()

    def test_powershell_strips_psmodulepath(self):
        module = self.module
        seen = {}

        def run(argv, **kwargs):
            seen["argv"] = argv
            seen["env"] = kwargs.get("env")
            return subprocess.CompletedProcess(argv, 0, stdout="Valid\n", stderr="")

        with mock.patch.object(module.shutil, "which", side_effect=lambda name: "powershell.exe" if name == "powershell" else None), \
                mock.patch.object(module.subprocess, "run", side_effect=run), \
                mock.patch.dict(os.environ, {"PSModulePath": r"C:\Program Files\PowerShell\7\Modules"}):
            status = module._authenticode_signature_status(r"C:\Python314\python.exe")
        self.assertEqual("Valid", status)
        self.assertEqual("powershell.exe", seen["argv"][0])
        self.assertIsNotNone(seen["env"])
        self.assertFalse(any(key.casefold() == "psmodulepath" for key in seen["env"]))

    def test_pwsh_preferred_then_powershell_fallback(self):
        module = self.module
        calls = []

        def which(name):
            if name == "pwsh":
                return "pwsh.exe"
            if name in {"powershell", "powershell.exe"}:
                return "powershell.exe"
            return None

        def run(argv, **kwargs):
            calls.append((argv[0], kwargs.get("env")))
            if argv[0] == "pwsh.exe":
                return subprocess.CompletedProcess(argv, 1, stdout="", stderr="boom")
            return subprocess.CompletedProcess(argv, 0, stdout="Valid\n", stderr="")

        with mock.patch.object(module.shutil, "which", side_effect=which), \
                mock.patch.object(module.subprocess, "run", side_effect=run), \
                mock.patch.dict(os.environ, {"PSModulePath": r"C:\ps7"}):
            status, error = module._probe_authenticode_signature(r"C:\Python314\python.exe")
        self.assertEqual("Valid", status)
        self.assertIsNone(error)
        self.assertEqual(["pwsh.exe", "powershell.exe"], [item[0] for item in calls])
        self.assertIsNone(calls[0][1])
        self.assertFalse(any(key.casefold() == "psmodulepath" for key in calls[1][1]))

    def test_probe_failure_is_not_unsigned_python(self):
        module = self.module

        def run(argv, **kwargs):
            return subprocess.CompletedProcess(
                argv, 1, stdout="", stderr="Microsoft.PowerShell.Security could not be loaded"
            )

        with mock.patch.object(module.os, "name", "nt"), \
                mock.patch.object(module.shutil, "which", side_effect=lambda name: "pwsh.exe" if name == "pwsh" else None), \
                mock.patch.object(module.subprocess, "run", side_effect=run), \
                mock.patch.object(module, "_probe_python_candidate", return_value=(r"C:\Python314\python.exe", "3.14.10")), \
                mock.patch.object(module, "_signed_python_candidates", return_value=[r"C:\Python314\python.exe"]):
            found = module.find_signed_system_python("3.14")
            self.assertIsNone(found)
            self.assertIn("Microsoft.PowerShell.Security", module._SIGNED_PYTHON_PROBE_ERROR or "")
            with mock.patch.object(module, "windows_app_control_enforced", return_value=True), \
                    mock.patch.object(module, "_find_system_python_path", return_value=None):
                with self.assertRaises(module.DependencyVerificationError) as raised:
                    module._resolve_account_python({"runtimes": {}}, system="windows")
        self.assertNotEqual("CE-OS-APP-CONTROL-BLOCKED", raised.exception.code)
        text = str(raised.exception)
        self.assertIn("signature check failed to run", text)
        self.assertNotIn("no signed system CPython", text)

    def test_probe_error_does_not_adopt_system_python_fallback(self):
        module = self.module
        fallback = r"C:\Windows\py.exe"

        def run(argv, **kwargs):
            return subprocess.CompletedProcess(
                argv, 1, stdout="", stderr="Microsoft.PowerShell.Security could not be loaded"
            )

        with mock.patch.object(module.os, "name", "nt"), \
                mock.patch.object(module.shutil, "which", side_effect=lambda name: "pwsh.exe" if name == "pwsh" else None), \
                mock.patch.object(module.subprocess, "run", side_effect=run), \
                mock.patch.object(module, "_probe_python_candidate", return_value=(r"C:\Python314\python.exe", "3.14.10")), \
                mock.patch.object(module, "_signed_python_candidates", return_value=[r"C:\Python314\python.exe"]):
            self.assertIsNone(module.find_signed_system_python("3.14"))
            with mock.patch.object(module, "windows_app_control_enforced", return_value=True), \
                    mock.patch.object(module, "_find_system_python_path", return_value=fallback):
                with self.assertRaises(module.DependencyVerificationError) as raised:
                    module._resolve_account_python({"runtimes": {}}, system="windows")
        self.assertEqual("signature-probe-failed", raised.exception.components["python"]["classification"])
        self.assertNotEqual(fallback, raised.exception.components["python"].get("executable"))
        self.assertNotEqual(module._ADOPTED_SYSTEM_PYTHON, (fallback, "probe-failed", "system"))


class SignedSeriesAndLauncherTest(unittest.TestCase):
    def setUp(self):
        self.module = load_controller()

    def test_broader_signed_series_when_pin_missing(self):
        # assert-justified: #707 removes 3.11-3.13 fallback and requires signed Python 3.14+
        module = self.module

        def candidates(series):
            return [rf"C:\Python{series.replace('.', '')}\python.exe"]

        def probe_312(argv):
            return (argv[0], "3.12.8") if "312" in argv[0] else (None, None)

        def probe_314(argv):
            return (argv[0], "3.14.2") if "314" in argv[0] else (None, None)

        with mock.patch.object(module.os, "name", "nt"), \
                mock.patch.object(module, "_signed_python_candidates", side_effect=candidates), \
                mock.patch.object(module, "_probe_authenticode_signature", return_value=("Valid", None)):
            with mock.patch.object(module, "_probe_python_candidate", side_effect=probe_312):
                self.assertIsNone(module.find_signed_system_python("3.14"))
            with mock.patch.object(module, "_probe_python_candidate", side_effect=probe_314):
                found = module.find_signed_system_python("3.14")
        self.assertEqual(r"C:\Python314\python.exe", found)

    def test_unsigned_launcher_falls_back_to_python_module(self):
        module = self.module
        with tempfile.TemporaryDirectory() as temporary:
            scripts = Path(temporary) / "graphifyy" / "Scripts"
            scripts.mkdir(parents=True)
            launcher = scripts / "graphify.exe"
            python = scripts / "python.exe"
            launcher.write_bytes(b"")
            python.write_bytes(b"")
            calls = []

            def run(argv, **kwargs):
                calls.append(list(argv))
                if argv[0] == str(launcher):
                    error = OSError("blocked")
                    error.winerror = 4551
                    raise error
                return subprocess.CompletedProcess(argv, 0, stdout="graphify 0.1\n", stderr="")

            contract = {"probe": ["graphify", "--version"]}
            probed = module.probe_account_dependency(
                "graphify", str(launcher), contract, runner=run
            )
        self.assertTrue(probed["healthy"])
        self.assertEqual([str(python), "-m", "graphify"], probed["launcherFallback"])
        self.assertTrue(any("-m" in call for call in calls))

    def test_optional_store_block_is_advisory(self):
        module = self.module
        local = {
            "graphify": {
                "healthy": False,
                "classification": "code-integrity-blocked",
                "detail": "exit-4551",
                "sacFallbackExhausted": True,
            }
        }
        remaining = module.release_optional_store_blocks(local, ["graphify", "python"])
        self.assertEqual(["python"], remaining)
        self.assertEqual("degraded", local["graphify"]["status"])
        self.assertEqual("advisory", local["graphify"]["taskImpact"])
        self.assertIn("--without-graphify", local["graphify"]["fixNext"])
        self.assertIn("-WithoutGraphify", local["graphify"]["fixNext"])


if __name__ == "__main__":
    unittest.main()
