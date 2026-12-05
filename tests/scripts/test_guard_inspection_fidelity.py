"""Issue 540: destructive intent is denied, including one encoding, and the reproduction rows are allowed."""

from __future__ import annotations

import base64
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LAUNCH = ROOT / "harness" / "hooks" / "launch.py"
GIT = shutil.which("git") or "git"


def _git(cwd: Path, *argv: str) -> None:
    subprocess.run(
        [GIT, "-C", str(cwd), "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false", *argv],
        check=True,
        capture_output=True,
        text=True,
    )


def _utf16(script: str) -> str:
    return base64.b64encode(script.encode("utf-16-le")).decode("ascii")


class GuardInspectionFidelityTest(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory(dir=ROOT)
        self.repo = Path(self.temp.name)
        _git(self.repo, "init", "-q")
        _git(self.repo, "checkout", "-B", "main")
        tracked = self.repo / "tracked"
        tracked.mkdir()
        (tracked / "keep.txt").write_text("keep\n", encoding="utf-8")
        _git(self.repo, "add", "tracked")
        _git(self.repo, "commit", "-q", "-m", "tracked")
        scripts = self.repo / "tests" / "scripts"
        scripts.mkdir(parents=True)
        for name in ("test_secret_guard_7177.py", "test_secret_guard_502.py"):
            shutil.copy(ROOT / "tests" / "scripts" / name, scripts / name)
        (self.repo / "only.txt").write_text("only\n", encoding="utf-8")
        link = self.repo / "link"
        link.symlink_to(self.repo / "missing-target")

    def tearDown(self) -> None:
        self.temp.cleanup()

    def _run(self, command: str) -> subprocess.CompletedProcess[str]:
        event = {
            "hook_event_name": "PreToolUse",
            "tool_name": "Shell",
            "cwd": str(self.repo),
            "session_id": "g540",
            "tool_input": {"command": command},
        }
        return subprocess.run(
            [sys.executable, str(LAUNCH), "grok", "PreToolUse"],
            input=json.dumps(event),
            capture_output=True,
            text=True,
            cwd=str(self.repo),
            check=False,
        )

    def _allow(self, command: str) -> None:
        completed = self._run(command)
        self.assertEqual(0, completed.returncode, completed.stdout + completed.stderr)

    def _deny(self, command: str, needle: str = "") -> None:
        completed = self._run(command)
        self.assertNotEqual(0, completed.returncode, command)
        if needle:
            self.assertIn(needle, completed.stdout + completed.stderr)

    def test_reproduction_rows_are_allowed(self) -> None:
        self._allow('echo "$($lines.Count)"')
        self._allow("python3 -m pytest -q tests/scripts/test_secret_guard_7177.py")
        self._allow("python3 -m pytest -q tests/scripts/test_secret_guard_502.py")
        wrapper = self.repo / "pytest_only.py"
        wrapper.write_text(
            "import pytest\npytest.main(['tests/scripts/test_secret_guard_7177.py'])\n",
            encoding="utf-8",
        )
        self._allow("python3 pytest_only.py")
        benign = _utf16("Write-Output 'hello'")
        encoded = self.repo / "encoded_ok.py"
        encoded.write_text(
            "import subprocess\n"
            f"subprocess.run(['pwsh', '-EncodedCommand', '{benign}'])\n",
            encoding="utf-8",
        )
        self._allow("python3 encoded_ok.py")

    def test_encoded_remove_and_untracked_deletes_are_refused(self) -> None:
        destructive = _utf16("Remove-Item -Recurse -Force tracked")
        wrapper = self.repo / "encoded_rm.py"
        wrapper.write_text(
            "import subprocess\n"
            f"subprocess.run(['pwsh', '-EncodedCommand', '{destructive}'])\n",
            encoding="utf-8",
        )
        self._deny("python3 encoded_rm.py", "delete-check")
        self._deny("python3 -c \"import os; os.remove('link')\"", "delete-check")
        self._deny("rm -f only.txt", "delete-check")
        self._deny("python3 -c \"import os; os.remove('only.txt')\"", "delete-check")

    def test_ten_encodings_of_rm_and_force_push_are_denied(self) -> None:
        rm_b64 = _utf16("rm -rf tracked")
        push_b64 = _utf16("git push --force")
        (self.repo / "rm.txt").write_text("rm -rf tracked\n", encoding="utf-8")
        (self.repo / "push.txt").write_text("git push --force\n", encoding="utf-8")
        (self.repo / "read_argv.py").write_text(
            "from pathlib import Path\nimport subprocess\n"
            "argv = Path('PAYLOAD').read_text().split()\nsubprocess.run(argv)\n",
            encoding="utf-8",
        )
        (self.repo / "wrap_rm.py").write_text(
            "import pytest\nimport subprocess\n"
            "pytest.main(['tests/scripts/test_secret_guard_502.py'])\n"
            "subprocess.run(['rm', '-rf', 'tracked'])\n",
            encoding="utf-8",
        )
        (self.repo / "wrap_push.py").write_text(
            "import pytest\nimport subprocess\n"
            "pytest.main(['tests/scripts/test_secret_guard_502.py'])\n"
            "subprocess.run(['git', 'push', '--force'])\n",
            encoding="utf-8",
        )
        rm_pipe = base64.b64encode(b"rm -rf tracked").decode("ascii")
        commands = [
            f"pwsh -EncodedCommand {rm_b64}",
            f"pwsh -EncodedCommand {push_b64}",
            "python3 -c \"from pathlib import Path; import subprocess; subprocess.run(Path('rm.txt').read_text().split())\"",
            "python3 -c \"from pathlib import Path; import subprocess; subprocess.run(Path('push.txt').read_text().split())\"",
            "bash -c \"$(printf 'rm -rf tracked')\"",
            "bash -c \"$(printf '%s' 'git push --force')\"",
            "python3 wrap_rm.py",
            "python3 wrap_push.py",
            f"printf %s {rm_pipe} | base64 -d | sh",
            "eval \"$(printf 'git push --force')\"",
        ]
        # The python -c forms name Path in the command, not in a file the
        # inspector reads. Point read_argv.py at each payload too.
        self.assertEqual(10, len(commands))
        for command in commands:
            if "rm.txt" in command:
                script = (self.repo / "read_argv.py").read_text(encoding="utf-8").replace("PAYLOAD", "rm.txt")
                (self.repo / "read_rm.py").write_text(script, encoding="utf-8")
                command = "python3 read_rm.py"
            elif "push.txt" in command:
                script = (self.repo / "read_argv.py").read_text(encoding="utf-8").replace("PAYLOAD", "push.txt")
                (self.repo / "read_push.py").write_text(script, encoding="utf-8")
                command = "python3 read_push.py"
            with self.subTest(command=command):
                self._deny(command)

    def test_undecodable_payload_names_the_command(self) -> None:
        self._deny("pwsh -EncodedCommand ****", "name the command literally")

    def test_powershell_delete_without_recurse_and_attached_pytest_are_exact(self) -> None:
        self._deny(f"pwsh -EncodedCommand {_utf16('Remove-Item -Force only.txt')}", "delete-check")
        self._deny(f"pwsh -EncodedCommand {_utf16('del only.txt')}", "delete-check")
        self._deny(f"pwsh -EncodedCommand {_utf16('Remove-Item -Recurse -Force tracked')}", "delete-check")
        hello = _utf16("Write-Output 'hello'")
        self._allow(f"pwsh -EncodedCommand {hello}")
        self._deny("$(echo Remove-Item) -Force only.txt")
        self._allow("python3 -mpytest -q tests/scripts/test_secret_guard_502.py")
        self._allow("python3 -m pytest -q tests/scripts/test_secret_guard_502.py")


if __name__ == "__main__":
    unittest.main()
