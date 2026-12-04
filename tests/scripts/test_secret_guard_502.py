"""#502 (test): secret guard staged hook skips blobs already on remote and respects force-push approval."""
from __future__ import annotations

import importlib.util
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
from runtime.repo_layout import runtime_root  # noqa: E402
GUARD = runtime_root(ROOT) / "secret_guard.py"
GIT_HOOKS = runtime_root(ROOT) / "git_hooks.py"


def _load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def _git(cwd: Path, *args: str, env: dict | None = None) -> subprocess.CompletedProcess:
    merged_env = dict(os.environ if env is None else env)
    merged_env.setdefault("GIT_AUTHOR_NAME", "Tester")
    merged_env.setdefault("GIT_AUTHOR_EMAIL", "tester@example.com")
    merged_env.setdefault("GIT_COMMITTER_NAME", "Tester")
    merged_env.setdefault("GIT_COMMITTER_EMAIL", "tester@example.com")
    return subprocess.run(
        ["git", "-C", str(cwd), *args],
        capture_output=True,
        text=True,
        env=merged_env,
        check=False,
    )


class StagedRemoteSkipTest(unittest.TestCase):
    def setUp(self):
        self.guard = _load(GUARD, "secret_guard_staged_remote")
        self.temp = tempfile.TemporaryDirectory()
        self.base = Path(self.temp.name)
        self.remote = self.base / "remote.git"
        self.repo = self.base / "repo"
        self.assertEqual(0, _git(self.base, "init", "-q", "--bare", str(self.remote)).returncode)
        self.assertEqual(0, _git(self.base, "init", "-q", "-b", "main", str(self.repo)).returncode)
        (self.repo / "README.md").write_text("init\n")
        _git(self.repo, "add", "README.md")
        _git(self.repo, "commit", "-q", "-m", "initial commit")
        _git(self.repo, "remote", "add", "origin", str(self.remote))
        _git(self.repo, "push", "-u", "origin", "main")

    def tearDown(self):
        self.temp.cleanup()

    def guard_cli(self, *args: str, stdin: str = "") -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(GUARD), *args], cwd=self.repo, input=stdin, capture_output=True, text=True)

    def test_staged_skips_blobs_already_on_remote(self):
        env = dict(os.environ, CHAOS_ENGINE_SECRET_GUARD="1")
        # Create branch feature from main, commit feat.txt
        _git(self.repo, "checkout", "-q", "-b", "feature")
        (self.repo / "feat.txt").write_text("feat\n")
        _git(self.repo, "add", "feat.txt")
        _git(self.repo, "commit", "-q", "-m", "feature commit")

        # Switch back to main, add secret file, commit and push (without hook installed yet)
        _git(self.repo, "checkout", "-q", "main")
        (self.repo / "src").mkdir(parents=True)
        (self.repo / "src" / "test.txt").write_text(
            "token=" + "eyJhbGciOiJIUzI1NiJ9" + "." + "eyJzdWIiOiIxMjM0NTY3ODkw" + ".sig\n")
        _git(self.repo, "add", "src/test.txt")
        _git(self.repo, "commit", "-q", "-m", "add token file")
        _git(self.repo, "push", "-u", "origin", "main")

        # Switch to feature, merge origin/main so src/test.txt is staged in git diff --cached
        _git(self.repo, "checkout", "-q", "feature")
        result = _git(self.repo, "merge", "--no-commit", "--no-ff", "origin/main")
        self.assertEqual(0, result.returncode)

        # Run secret guard on staged files -> should return 0 (already on remote)
        result = self.guard_cli("--staged")
        self.assertEqual(0, result.returncode, f"staged should skip already-remote blobs:\n{result.stderr}")

        # Now stage a NEW secret blob and verify it's caught (exit 1)
        (self.repo / "src" / "new_secret.txt").write_text(
            "token=" + "eyJhbGciOiJSUzI1NiJ9" + "." + "eyJpc3MiOiJ0ZXN0In0" + ".sig\n")
        _git(self.repo, "add", "src/new_secret.txt")
        result = self.guard_cli("--staged")
        self.assertEqual(1, result.returncode, f"staged should catch new secret blob:\n{result.stderr}")


class OwnerApprovedForcePushTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.base = Path(self.temp.name)
        self.remote = self.base / "remote.git"
        self.repo = self.base / "repo"
        self.assertEqual(0, _git(self.base, "init", "-q", "--bare", str(self.remote)).returncode)
        self.assertEqual(0, _git(self.base, "init", "-q", "-b", "main", str(self.repo)).returncode)
        (self.repo / "a.txt").write_text("base\n")
        _git(self.repo, "add", "a.txt")
        _git(self.repo, "commit", "-q", "-m", "init")
        _git(self.repo, "remote", "add", "origin", str(self.remote))
        _git(self.repo, "push", "-u", "origin", "main")

        self.git_hooks = _load(GIT_HOOKS, "git_hooks")
        self.git_hooks.install_secret_guard(self.repo, GUARD)

    def tearDown(self):
        self.temp.cleanup()

    def test_owner_approved_force_with_lease_on_main_is_allowed_once(self):
        env = dict(os.environ, CHAOS_ENGINE_SECRET_GUARD="1")

        # Amend main to create a non-fast-forward scenario
        (self.repo / "a.txt").write_text("amended 1\n")
        _git(self.repo, "add", "a.txt")
        _git(self.repo, "commit", "-q", "--amend", "-m", "amended init")

        # First push without approval should be refused
        result = subprocess.run(
            ["git", "-C", str(self.repo), "push", "--force-with-lease", "origin", "main"],
            capture_output=True, text=True, env=env, check=False)
        self.assertNotEqual(0, result.returncode)
        self.assertIn("no direct push to refs/heads/main", result.stderr)

        # Write approval file
        state_dir = self.repo / ".chaos-engine-state"
        state_dir.mkdir(exist_ok=True)
        approval_file = state_dir / "force-push-approval.txt"
        approval_file.write_text("git push --force-with-lease origin main\n")

        # Second push with approval should succeed
        result = subprocess.run(
            ["git", "-C", str(self.repo), "push", "--force-with-lease", "origin", "main"],
            capture_output=True, text=True, env=env, check=False)
        self.assertEqual(0, result.returncode, f"approved force push should succeed:\n{result.stderr}")

        # Third push without approval (approval was consumed) should be refused again
        (self.repo / "a.txt").write_text("amended 2\n")
        _git(self.repo, "add", "a.txt")
        _git(self.repo, "commit", "-q", "--amend", "-m", "amended again")

        result = subprocess.run(
            ["git", "-C", str(self.repo), "push", "--force-with-lease", "origin", "main"],
            capture_output=True, text=True, env=env, check=False)
        self.assertNotEqual(0, result.returncode)
        self.assertIn("no direct push to refs/heads/main", result.stderr)


if __name__ == "__main__":
    unittest.main()
