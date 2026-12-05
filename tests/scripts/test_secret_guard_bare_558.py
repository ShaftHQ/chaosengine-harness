"""#558: secret_guard --push / --staged / --rev must not crash in a bare repo."""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
from runtime.repo_layout import runtime_root  # noqa: E402

GUARD = runtime_root(ROOT) / "secret_guard.py"
ZERO = "0" * 40


def _marker(letter: str) -> str:
    return "eyJ" + (letter * 12) + ".eyJ" + (letter * 12)


def _git(cwd: Path, *args: str, stdin: str = "") -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    env["GIT_AUTHOR_NAME"] = "Tester"
    env["GIT_AUTHOR_EMAIL"] = "tester@example.com"
    env["GIT_COMMITTER_NAME"] = "Tester"
    env["GIT_COMMITTER_EMAIL"] = "tester@example.com"
    return subprocess.run(
        ["git", "-C", str(cwd), *args],
        input=stdin,
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )


def _guard(cwd: Path, *args: str, stdin: str = "") -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(GUARD), *args],
        cwd=cwd,
        input=stdin,
        capture_output=True,
        text=True,
        check=False,
    )


def _ok(result: subprocess.CompletedProcess[str], step: str) -> None:
    if result.returncode != 0:
        raise AssertionError(step)


class BareRepoSecretGuardTest(unittest.TestCase):
    def setUp(self) -> None:
        self._temp = tempfile.TemporaryDirectory()
        self.base = Path(self._temp.name)

    def tearDown(self) -> None:
        self._temp.cleanup()

    def _assert_no_crash_or_leak(self, result: subprocess.CompletedProcess[str], marker: str, repo: Path) -> None:
        text = result.stdout + result.stderr
        crashed = "Traceback" in text or "CalledProcessError" in text
        self.assertFalse(crashed, "uncaught crash")
        self.assertFalse(marker in text, "output leaked a value")
        self.assertFalse(str(repo) in text, "output leaked a path")

    def _bare_commit(self, body: str) -> tuple[Path, str]:
        bare = self.base / "bare.git"
        _ok(_git(self.base, "init", "--bare", "-q", str(bare)), "init bare")
        blob = _git(bare, "hash-object", "-w", "--stdin", stdin=body)
        _ok(blob, "hash-object")
        tree = _git(bare, "mktree", stdin=f"100644 blob {blob.stdout.strip()}\tnote.txt\n")
        _ok(tree, "mktree")
        commit = _git(bare, "commit-tree", tree.stdout.strip(), "-m", "seed")
        _ok(commit, "commit-tree")
        sha = commit.stdout.strip()
        _ok(_git(bare, "update-ref", "refs/heads/topic", sha), "update-ref")
        return bare, sha

    def test_bare_push_blocks_secret_without_traceback(self) -> None:
        marker = _marker("a")
        bare, sha = self._bare_commit(marker + "\n")
        result = _guard(
            bare,
            "--push",
            stdin=f"refs/heads/topic {sha} refs/heads/topic {ZERO}\n",
        )
        self._assert_no_crash_or_leak(result, marker, bare)
        self.assertEqual(1, result.returncode, "guard exit")
        self.assertIn("secret_guard BLOCKED", result.stderr)
        self.assertIn("values not shown", result.stderr)

    def test_bare_rev_blocks_and_staged_does_not_crash(self) -> None:
        marker = _marker("b")
        bare, sha = self._bare_commit(marker + "\n")
        rev = _guard(bare, "--rev", sha)
        self._assert_no_crash_or_leak(rev, marker, bare)
        self.assertEqual(1, rev.returncode, "rev exit")
        self.assertIn("secret_guard BLOCKED", rev.stderr)
        staged = _guard(bare, "--staged")
        self._assert_no_crash_or_leak(staged, marker, bare)
        self.assertEqual(0, staged.returncode, "staged exit")

    def test_nonbare_push_still_scans(self) -> None:
        marker = _marker("c")
        repo = self.base / "repo"
        repo.mkdir()
        _ok(_git(repo, "init", "-q", "-b", "main"), "init")
        (repo / "note.txt").write_text(marker + "\n", encoding="utf-8")
        _ok(_git(repo, "add", "note.txt"), "add")
        _ok(_git(repo, "commit", "-q", "-m", "seed"), "commit")
        sha = _git(repo, "rev-parse", "HEAD").stdout.strip()
        result = _guard(
            repo,
            "--push",
            stdin=f"refs/heads/topic {sha} refs/heads/topic {ZERO}\n",
        )
        self._assert_no_crash_or_leak(result, marker, repo)
        self.assertEqual(1, result.returncode, "guard exit")
        self.assertIn("secret_guard BLOCKED", result.stderr)
        self.assertIn("values not shown", result.stderr)
