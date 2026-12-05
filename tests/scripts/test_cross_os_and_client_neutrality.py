"""Windows and POSIX interpreter spellings from the host path helper."""

from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
from runtime.repo_layout import runtime_root  # noqa: E402


def _load():
    path = runtime_root(ROOT) / "hosts.py"
    spec = importlib.util.spec_from_file_location("ce_hosts_cross_os", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class CrossOsPathTests(unittest.TestCase):
    def test_windows_server_uses_py_launcher_and_posix_uses_python3(self) -> None:
        hosts = _load()
        script = [".chaos-engine/tool.py", "mempalace-mcp"]
        posix = hosts.portable_python_server(script, platform_name="posix")
        windows = hosts.portable_python_server(script, platform_name="nt")
        self.assertEqual(("python3", []), hosts.interpreter("posix"))
        self.assertEqual(("py", ["-3"]), hosts.interpreter("nt"))
        self.assertEqual("python3", posix["command"])
        self.assertEqual(script, posix["args"])
        self.assertEqual("py", posix["commandWindows"])
        self.assertEqual(["-3", *script], posix["argsWindows"])
        self.assertEqual("py", windows["command"])
        self.assertEqual(["-3", *script], windows["args"])
        self.assertNotIn("-3", posix["args"])
        self.assertNotEqual(posix["command"], windows["command"])


if __name__ == "__main__":
    unittest.main()
