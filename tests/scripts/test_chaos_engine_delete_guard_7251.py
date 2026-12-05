"""#7251: the delete guard refuses deletes of work that exists nowhere else."""

from __future__ import annotations

import sys

import contextlib
import hashlib
import importlib.util
import io
import json
import os
import shutil
import subprocess  # nosec B404 - fixed git argv in temp fixtures.
import tempfile
import unittest
from pathlib import Path
import unittest.mock

GIT = shutil.which("git") or "git"
ROOT = Path(__file__).resolve().parents[2]
_HARNESS = ROOT / "harness"
if _HARNESS.is_dir() and str(_HARNESS) not in sys.path:
    sys.path.insert(0, str(_HARNESS))
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from runtime.repo_layout import hooks_root, installer_entry, references_root, runtime_root  # noqa: E402
CORE = ROOT

def _module_text(path: Path) -> str:
    parts = path.parent / f"{path.stem}_parts"
    chunks = [path.read_text(encoding="utf-8")]
    if parts.is_dir():
        chunks.extend(item.read_text(encoding="utf-8") for item in sorted(parts.glob("*.py")))
    return "".join(chunks)


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


GUARD = load("chaos_engine_delete_guard_7251", runtime_root(CORE) / "delete_guard.py")


def git(cwd: Path, *argv: str) -> None:
    subprocess.run(  # nosec B603 - fixed git argv, temp fixture paths.
        [GIT, "-C", str(cwd), "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false", *argv],
        check=True,
        capture_output=True,
    )


class DeleteGuardTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.base = Path(self.temp.name).resolve()
        home = self.base / "home"
        home.mkdir()
        # The fixture lives under /tmp, which is allow-listed; drop defaults so the git rules are exercised.
        self.patches = [
            unittest.mock.patch.object(GUARD, "DEFAULT_ALLOW", ()),
            unittest.mock.patch.dict(os.environ, {"HOME": str(home), "XDG_STATE_HOME": str(home / "state")}),
        ]
        for patch in self.patches:
            patch.start()
        self.repo = self.base / "work"
        self.repo.mkdir()
        git(self.repo, "init", "-q", "-b", "main")
        (self.repo / "keep.txt").write_text("x", encoding="utf-8")
        git(self.repo, "add", ".")
        git(self.repo, "commit", "-qm", "init")

    def tearDown(self):
        for patch in reversed(self.patches):
            patch.stop()
        self.temp.cleanup()

    def reason(self, command: str, cwd: Path | None = None) -> str:
        return GUARD.block_reason(command, cwd or self.base, self.repo)

    def push(self) -> None:
        remote = self.base / "remote.git"
        subprocess.run([GIT, "init", "-q", "--bare", str(remote)], check=True, capture_output=True)  # nosec B603
        git(self.repo, "remote", "add", "origin", str(remote))
        git(self.repo, "push", "-q", "-u", "origin", "main")

    def test_delete_guard_blocks_untracked_dir_allows_pushed_clean(self):
        data = self.repo / "data"
        data.mkdir()
        (data / "only-copy.txt").write_text("precious", encoding="utf-8")
        self.assertIn("untracked", self.reason(f"rm -rf {data}"))
        git(self.repo, "add", ".")
        git(self.repo, "commit", "-qm", "data")
        self.assertIn("no upstream", self.reason(f"rm -rf {data}"))
        self.push()
        self.assertEqual("", self.reason(f"rm -rf {data}"))
        self.assertEqual("", self.reason(f"rm -rf {self.repo}"))
        (self.repo / "keep.txt").write_text("edited", encoding="utf-8")
        self.assertIn("modified", self.reason(f"rm -rf {self.repo}"))

    def test_ahead_of_upstream_is_refused(self):
        self.push()
        (self.repo / "new.txt").write_text("n", encoding="utf-8")
        git(self.repo, "add", ".")
        git(self.repo, "commit", "-qm", "local only")
        self.assertIn("ahead", self.reason(f"rm -rf {self.repo}"))

    def test_find_delete_and_exec_rm_are_refused(self):
        (self.repo / "u.txt").write_text("u", encoding="utf-8")
        self.assertIn("refused", self.reason(f"find {self.repo} -name '*.txt' -delete"))
        self.assertIn("refused", self.reason(f"find {self.repo} -type f -exec rm -f {{}} +"))
        self.assertEqual("", self.reason(f"find {self.repo} -name '*.txt' -print"))

    def test_glob_cd_and_xargs_cases(self):
        (self.repo / "a.log").write_text("a", encoding="utf-8")
        self.assertIn("a.log", self.reason(f"rm -f {self.repo}/*.log"))
        self.assertIn("a.log", self.reason(f"cd {self.repo} && rm -rf a.log"))
        self.assertIn("a.log", self.reason("rm -rf a.log", cwd=self.repo))
        self.assertIn("a.log", self.reason(f"bash -c 'cd {self.repo}; rm a.log'"))
        self.assertIn("stdin", self.reason(f"ls {self.repo} | xargs rm -f"))
        self.assertIn("computed", self.reason('rm -rf "$TARGET"'))
        self.assertIn("a.log", self.reason(f"git -C {self.repo} clean -fdx"))
        self.assertEqual("", self.reason(f"git -C {self.repo} clean -n"))

    def test_outside_git_needs_allow_list_and_tmp_default(self):
        loose = self.base / "loose"
        loose.mkdir()
        self.assertIn("outside git", self.reason(f"rm -rf {loose}"))
        state = self.repo / ".chaos-engine-state"
        state.mkdir()
        (state / "delete-allow.txt").write_text(f"{loose}/**\n", encoding="utf-8")
        self.assertEqual("", self.reason(f"rm -rf {loose}"))
        self.assertEqual("", self.reason("rm -rf /nonexistent-7251/x"))

    def test_default_allow_list_covers_tmp_caches_and_video_renders(self):
        allowed = (
            str(Path(tempfile.gettempdir()).resolve() / "x"),
            str(Path.home() / ".cache/pip"),
            "/w/app/node_modules/.cache/babel",
            "/w/app/target/classes",
            "/w/pkg/__pycache__/m.pyc",
            "/w/pkg/.pytest_cache",
            "/w/bot/video/clips/a.mp4",
            "/w/bot/video/renders",
            "/w/bot/videos/ep1/out/final.mp4",
        )
        refused = ("/w/bot/video/src/a.mp4", "/w/bot/website", "/w/bot/video", "/w/app/src/target.py")
        with unittest.mock.patch.object(GUARD, "DEFAULT_ALLOW", load("fresh_7251", runtime_root(CORE) / "delete_guard.py").DEFAULT_ALLOW):
            for path in allowed:
                self.assertTrue(GUARD.allow_listed(Path(path)), path)
            for path in refused:
                self.assertFalse(GUARD.allow_listed(Path(path)), path)

    def test_windows_backslash_path_matches_forward_slash_allow_patterns(self):
        literal = "D:\\Code\\proj\\src\\Scratch.java"
        self.assertNotIn("/", literal)
        self.assertIn("\\", literal)
        path = Path(literal)
        state = self.repo / ".chaos-engine-state"
        state.mkdir()
        allow = state / "delete-allow.txt"
        for pattern in ("**/Scratch.java", "**/src/Scratch.java", "**Scratch.java", "**\\src\\Scratch.java"):
            allow.write_text(pattern + "\n", encoding="utf-8")
            self.assertTrue(GUARD.allow_listed(path, self.repo), pattern)
        allow.write_text("**/Other.java\n", encoding="utf-8")
        self.assertFalse(GUARD.allow_listed(path, self.repo))
        docs = (references_root(CORE) / "execution-workflows.md").read_text(encoding="utf-8")
        self.assertIn("forward slashes on every OS", docs)
        self.assertIn("`**/filename` is the portable form", docs)

    def test_windows_backslash_path_matches_never_touch_patterns(self):
        self.assertEqual("never-touch `**/.ssh/**`", GUARD.never_touch(Path("D:\\Code\\proj\\.ssh\\id_rsa")))
        self.assertEqual("never-touch `**/.env`", GUARD.never_touch(Path("D:\\Code\\proj\\.env")))
        self.assertEqual("", GUARD.never_touch(Path("D:\\Code\\proj\\src\\Scratch.java")))
        never_file = Path.home() / ".config" / "chaos-engine" / "never-delete.txt"
        never_file.parent.mkdir(parents=True, exist_ok=True)
        for pattern in ("**/secrets/key.pem", "**\\secrets\\key.pem"):
            never_file.write_text(pattern + "\n", encoding="utf-8")
            self.assertIn("never-touch", GUARD.never_touch(Path("D:\\Code\\proj\\secrets\\key.pem")), pattern)
            self.assertIn("never-touch", GUARD.never_touch(Path("/w/proj/secrets/key.pem")), pattern)

    def test_python_rmtree_literal_checked_and_computed_refused(self):
        (self.repo / "d").mkdir()
        (self.repo / "d" / "f").write_text("f", encoding="utf-8")
        self.assertIn("refused", self.reason(f"python3 -c \"import shutil; shutil.rmtree('{self.repo / 'd'}')\""))
        self.assertIn("non-literal", self.reason("python3 -c 'import shutil,sys; shutil.rmtree(sys.argv[1])' x"))

    def _loose(self, name="loose"):
        path = self.base / name
        path.mkdir()
        return path

    def test_code_match_allows_once_with_warning_and_logs(self):
        """#7343: owner pastes the chat code back; it unlocks exactly once."""
        loose = self._loose()
        self.assertIn("outside git", self.reason(f"rm -rf {loose}"))
        code = GUARD.request_code([loose])
        self.assertRegex(code, r"^[A-Z2-9]{6}$")
        self.assertNotIn(code, GUARD._ack_store().read_text(encoding="utf-8"))  # Only the hash is stored.
        reason, warnings = GUARD.check(f"rm -rf {loose}", self.base, self.base, code.lower())
        self.assertEqual("", reason)
        self.assertIn("outside git", warnings[0])  # Not-pushed becomes a warning, not a block.
        self.assertIn("used", GUARD._ack_store().with_name("delete-overrides.jsonl").read_text(encoding="utf-8"))
        again, _ = GUARD.check(f"rm -rf {loose}", self.base, self.base, code)  # Reuse.
        self.assertIn("already used", again)

    def test_code_mismatch_expiry_and_path_change_refuse(self):
        loose, other = self._loose(), self._loose("other")
        code = GUARD.request_code([loose])
        self.assertIn("unknown", GUARD.check(f"rm -rf {loose}", self.base, self.base, "ZZZZZZ")[0])
        self.assertIn("different path list", GUARD.check(f"rm -rf {loose} {other}", self.base, self.base, code)[0])
        self.assertIn("different path list", GUARD.check(f"rm -rf {other}", self.base, self.base, code)[0])
        with unittest.mock.patch.dict(os.environ, {"CHAOS_DELETE_ACK": code}):
            self.assertEqual("", self.reason(f"rm -rf {loose}"))  # Env form; still valid after mismatches.
        stale = GUARD.request_code([loose], ttl=-1)
        self.assertIn("expired", GUARD.check(f"rm -rf {loose}", self.base, self.base, stale)[0])
        self.assertFalse(hasattr(GUARD, "issue_ack"))  # TTY-only override is gone.

    def test_never_touch_list_no_code_unlocks(self):
        for name in ("yt", "designer-ws.git.retired", "ROG-x"):
            target = self._loose(name)
            with self.assertRaises(PermissionError):
                GUARD.request_code([target])
            self.assertIn("never-touch", self.reason(f"rm -rf {target}/sub"))
        self.assertIn("contains never-touch", self.reason(f"rm -rf {self.base}"))
        profile = self.base / "h" / ".config" / "google-chrome"
        profile.mkdir(parents=True)
        self.assertIn("never-touch", self.reason(f"rm -rf {profile}/Default"))
        self.assertIn("browser profile", self.reason(f"rm -rf {self.base / 'h'}"))
        self.assertEqual(2, GUARD.main(["--request-code", str(profile)]))

    def test_unlocked_names_need_a_code(self):
        for name in ("wt-relblock", "wt-ls", "ce-src-abc"):
            target = self._loose(name)
            self.assertEqual("", GUARD.never_touch(target))
            self.assertIn("outside git", self.reason(f"rm -rf {target}"))
            code = GUARD.request_code([target])
            self.assertEqual("", GUARD.check(f"rm -rf {target}", self.base, self.base, code)[0])

    def _sha(self, path: Path) -> str:
        return hashlib.sha256(path.read_bytes()).hexdigest()

    def _write_allow(self, allow: Path, lines: list[str]) -> None:
        allow.parent.mkdir(parents=True, exist_ok=True)
        allow.write_text("\n".join(lines) + "\n", encoding="utf-8")
        allow.chmod(0o600)

    def test_yt_verified_d1_d2_d3_proof_containment_and_env(self):
        """#7525: sha256+oEmbed verification, containment, owner-only env; injected verifier."""
        yt = self.base / "yt"
        (yt / "meta").mkdir(parents=True)
        (yt / "src").mkdir(parents=True)
        outside = self.base / "secrets.mp4"
        outside.write_text("secret", encoding="utf-8")
        listed = yt / "src" / "AbCdEfGhIjK.mp4"
        unlisted = yt / "src" / "unlisted.mp4"
        meta_listed = yt / "meta" / "AbCdEfGhIjK.mp4"
        for target in (listed, unlisted, meta_listed):
            target.write_text("payload-" + target.name, encoding="utf-8")
        good_sha = self._sha(listed)
        wrong_sha = "0" * 64
        allow = self.base / "home" / "yt-verified-delete.txt"
        escape = yt / "src" / ".." / ".." / "secrets.mp4"
        symlink = yt / "src" / "link.mp4"
        try:
            symlink.symlink_to(outside)
        except OSError:
            symlink = None
        self._write_allow(
            allow,
            [
                f"{listed} AbCdEfGhIjK {good_sha}",
                f"{listed} FakeId00001 {good_sha}",
                f"{unlisted} AbCdEfGhIjK {wrong_sha}",
                f"{meta_listed} AbCdEfGhIjK {self._sha(meta_listed)}",
                f"{escape} AbCdEfGhIjK {self._sha(outside)}",
                f"{yt / 'src'}/** AbCdEfGhIjK {good_sha}",
                f"{yt / 'src'}/ AbCdEfGhIjK {good_sha}",
            ]
            + ([f"{symlink} AbCdEfGhIjK {self._sha(outside)}"] if symlink is not None else []),
        )
        # Default verifier rejects everything until we inject.
        GUARD.set_youtube_video_verifier(lambda _vid: False)
        with unittest.mock.patch.dict(os.environ, {"CHAOS_YT_VERIFIED_DELETE": str(allow)}):
            # oEmbed/network reject (injected False)
            self.assertIn("never-touch", GUARD.never_touch(listed))
            # FakeId: even with True verifier, FakeId line is a second entry for same path —
            # loader keeps last write; use separate path for FakeId.
            fake = yt / "src" / "fake.mp4"
            fake.write_text("fake", encoding="utf-8")
            self._write_allow(allow, [f"{fake} FakeId00001 {self._sha(fake)}", f"{listed} AbCdEfGhIjK {good_sha}"])
            GUARD.set_youtube_video_verifier(lambda vid: vid == "AbCdEfGhIjK")
            self.assertIn("never-touch", GUARD.never_touch(fake))  # FakeId rejected by verifier False
            GUARD.set_youtube_video_verifier(lambda vid: True)  # even True shouldn't matter if we treat FakeId specially?
            # Spec: FakeId rejected — meaning forged id that fails oEmbed. Inject False for FakeId.
            GUARD.set_youtube_video_verifier(lambda vid: vid != "FakeId00001")
            self.assertIn("never-touch", GUARD.never_touch(fake))
            # sha mismatch
            self._write_allow(allow, [f"{unlisted} AbCdEfGhIjK {wrong_sha}"])
            GUARD.set_youtube_video_verifier(lambda _vid: True)
            self.assertIn("never-touch", GUARD.never_touch(unlisted))
            # oEmbed 404
            self._write_allow(allow, [f"{listed} AbCdEfGhIjK {good_sha}"])
            GUARD.set_youtube_video_verifier(lambda _vid: False)
            self.assertIn("never-touch", GUARD.never_touch(listed))
            # network error => locked (verifier raises → treat as reject via wrapper returning False)
            GUARD.set_youtube_video_verifier(lambda _vid: (_ for _ in ()).throw(RuntimeError("net")))
            # Production catches network; injected verifier should not raise — simulate by returning False
            GUARD.set_youtube_video_verifier(lambda _vid: False)
            self.assertIn("never-touch", GUARD.never_touch(listed))
            # .. escape rejected
            self._write_allow(allow, [f"{escape} AbCdEfGhIjK {self._sha(outside)}"])
            GUARD.set_youtube_video_verifier(lambda _vid: True)
            self.assertIn("never-touch", GUARD.never_touch(escape))
            with self.assertRaises(PermissionError):
                GUARD.request_code([escape])
            # symlink escape rejected
            if symlink is not None:
                self._write_allow(allow, [f"{symlink} AbCdEfGhIjK {self._sha(outside)}"])
                self.assertIn("never-touch", GUARD.never_touch(symlink))
                with self.assertRaises(PermissionError):
                    GUARD.request_code([symlink])
            # yt/meta rejected even if listed + sha + oEmbed ok
            self._write_allow(allow, [f"{meta_listed} AbCdEfGhIjK {self._sha(meta_listed)}"])
            self.assertIn("never-touch", GUARD.never_touch(meta_listed))
            with self.assertRaises(PermissionError):
                GUARD.request_code([meta_listed])
            # valid entry + code allowed (TOCTOU re-check at check time)
            self._write_allow(allow, [f"{listed} AbCdEfGhIjK {good_sha}"])
            GUARD.set_youtube_video_verifier(lambda vid: vid == "AbCdEfGhIjK")
            self.assertEqual("", GUARD.never_touch(listed))
            self.assertIn("outside git", self.reason(f"rm -f {listed}"))
            code = GUARD.request_code([listed])
            self.assertEqual("", GUARD.check(f"rm -f {listed}", self.base, self.base, code)[0])
            # env file not 0600 rejected (no widening)
            allow.chmod(0o644)
            GUARD.set_youtube_video_verifier(lambda _vid: True)
            self.assertEqual({}, GUARD._load_yt_verified())
            self.assertIn("never-touch", GUARD.never_touch(listed))
            allow.chmod(0o600)
        GUARD.set_youtube_video_verifier(None)

    def test_yt_verified_default_oembed_network_fail_closed(self):
        """Injected absence uses default path; patched urlopen failure stays locked."""
        yt = self.base / "yt" / "src"
        yt.mkdir(parents=True)
        listed = yt / "AbCdEfGhIjK.mp4"
        listed.write_text("x", encoding="utf-8")
        allow = self.base / "home" / "yt-verified-delete.txt"
        self._write_allow(allow, [f"{listed} AbCdEfGhIjK {self._sha(listed)}"])
        GUARD.set_youtube_video_verifier(None)
        env = {
            "CHAOS_YT_VERIFIED_DELETE": str(allow),
            # Empty string clears ambient bind (patch.dict does not delete keys).
            "CHAOS_YT_EXPECTED_AUTHORS": "",
        }
        with unittest.mock.patch.dict(os.environ, env, clear=False):
            with unittest.mock.patch.object(GUARD.urllib.request, "urlopen", side_effect=OSError("down")):
                self.assertFalse(GUARD.youtube_video_exists("AbCdEfGhIjK"))
                self.assertIn("never-touch", GUARD.never_touch(listed))
                cache = GUARD._load_oembed_cache()
                entry = cache.get("AbCdEfGhIjK")
                self.assertIsInstance(entry, dict)
                self.assertFalse(entry.get("ok"))
                self.assertEqual(GUARD.YT_OEMBED_SOFT_TTL, entry.get("ttl"))

    def _fake_oembed(self, status: int, body: bytes):
        class _Resp:
            def __init__(self):
                self.status = status

            def read(self):
                return body

            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

        return _Resp()

    def test_yt_oembed_requires_author_json_and_optional_channel_bind(self):
        """HTTP 200 alone is not enough; author_name proof + optional expected authors."""
        GUARD.set_youtube_video_verifier(None)
        with unittest.mock.patch.dict(os.environ, {"CHAOS_YT_EXPECTED_AUTHORS": ""}, clear=False):
            # empty JSON author → locked
            with unittest.mock.patch.object(
                GUARD.urllib.request,
                "urlopen",
                return_value=self._fake_oembed(200, b'{"title":"x"}'),
            ):
                self.assertFalse(GUARD.youtube_video_exists("AbCdEfGhIjK"))
            # wipe cache between cases
            GUARD._save_oembed_cache({})
            good = b'{"title":"x","author_name":"Channel One","author_url":"https://www.youtube.com/@one"}'
            with unittest.mock.patch.object(
                GUARD.urllib.request, "urlopen", return_value=self._fake_oembed(200, good)
            ):
                self.assertTrue(GUARD.youtube_video_exists("AbCdEfGhIjK"))
            GUARD._save_oembed_cache({})
            with unittest.mock.patch.dict(os.environ, {"CHAOS_YT_EXPECTED_AUTHORS": "Other Channel"}):
                with unittest.mock.patch.object(
                    GUARD.urllib.request, "urlopen", return_value=self._fake_oembed(200, good)
                ):
                    self.assertFalse(GUARD.youtube_video_exists("AbCdEfGhIjK"))
            GUARD._save_oembed_cache({})
            with unittest.mock.patch.dict(os.environ, {"CHAOS_YT_EXPECTED_AUTHORS": "Channel One,Other"}):
                with unittest.mock.patch.object(
                    GUARD.urllib.request, "urlopen", return_value=self._fake_oembed(200, good)
                ):
                    self.assertTrue(GUARD.youtube_video_exists("AbCdEfGhIjK"))

    def test_yt_oembed_403_private_long_ttl_fail_closed(self):
        """oEmbed 403 (private) stays locked and uses the long definitive TTL."""
        GUARD.set_youtube_video_verifier(None)
        GUARD._save_oembed_cache({})
        err = GUARD.urllib.error.HTTPError(
            GUARD.YT_OEMBED.format(id="AbCdEfGhIjK"), 403, "Forbidden", hdrs=None, fp=None
        )
        with unittest.mock.patch.object(GUARD.urllib.request, "urlopen", side_effect=err):
            self.assertFalse(GUARD.youtube_video_exists("AbCdEfGhIjK"))
        entry = GUARD._load_oembed_cache()["AbCdEfGhIjK"]
        self.assertFalse(entry["ok"])
        self.assertEqual(403, entry.get("status"))
        self.assertEqual(GUARD.YT_OEMBED_TTL, entry.get("ttl"))

    def test_yt_oembed_5xx_soft_ttl_fail_closed(self):
        """HTTP 5xx stays locked and uses the short soft TTL (not the day-long definitive TTL)."""
        GUARD.set_youtube_video_verifier(None)
        GUARD._save_oembed_cache({})
        err = GUARD.urllib.error.HTTPError(
            GUARD.YT_OEMBED.format(id="AbCdEfGhIjK"), 503, "Service Unavailable", hdrs=None, fp=None
        )
        with unittest.mock.patch.object(GUARD.urllib.request, "urlopen", side_effect=err):
            self.assertFalse(GUARD.youtube_video_exists("AbCdEfGhIjK"))
        entry = GUARD._load_oembed_cache()["AbCdEfGhIjK"]
        self.assertFalse(entry["ok"])
        self.assertEqual(503, entry.get("status"))
        self.assertEqual(GUARD.YT_OEMBED_SOFT_TTL, entry.get("ttl"))

    def test_yt_oembed_cache_hit_revalidates_author_bind(self):
        """Warm positive cache must re-apply CHAOS_YT_EXPECTED_AUTHORS; bare ok:true is not enough."""
        import time

        GUARD.set_youtube_video_verifier(None)
        now = time.time()
        GUARD._save_oembed_cache(
            {
                "AbCdEfGhIjK": {
                    "ok": True,
                    "expires": now + GUARD.YT_OEMBED_TTL,
                    "checked": int(now),
                    "status": 200,
                    "author": "Channel One",
                    "ttl": GUARD.YT_OEMBED_TTL,
                }
            }
        )
        # Unbound: stored non-empty author still unlocks without a network call.
        with unittest.mock.patch.dict(os.environ, {"CHAOS_YT_EXPECTED_AUTHORS": ""}, clear=False):
            with unittest.mock.patch.object(GUARD.urllib.request, "urlopen") as urlopen:
                self.assertTrue(GUARD.youtube_video_exists("AbCdEfGhIjK"))
                urlopen.assert_not_called()
        # Tighten bind without wiping cache → must lock (D1).
        with unittest.mock.patch.dict(os.environ, {"CHAOS_YT_EXPECTED_AUTHORS": "Other Channel"}, clear=False):
            with unittest.mock.patch.object(GUARD.urllib.request, "urlopen") as urlopen:
                self.assertFalse(GUARD.youtube_video_exists("AbCdEfGhIjK"))
                urlopen.assert_not_called()
        # Matching bind still unlocks from cache.
        with unittest.mock.patch.dict(os.environ, {"CHAOS_YT_EXPECTED_AUTHORS": "Channel One"}, clear=False):
            self.assertTrue(GUARD.youtube_video_exists("AbCdEfGhIjK"))

    def test_yt_oembed_poisoned_or_malformed_cache_fail_closed(self):
        """Poisoned ok:true / empty author / non-bool ok / bad expires never unlock or raise."""
        import time

        GUARD.set_youtube_video_verifier(None)
        now = time.time()
        yt = self.base / "yt" / "src"
        yt.mkdir(parents=True)
        listed = yt / "AbCdEfGhIjK.mp4"
        listed.write_text("x", encoding="utf-8")

        # ok:true with empty author → locked (D1 poison).
        GUARD._save_oembed_cache(
            {
                "AbCdEfGhIjK": {
                    "ok": True,
                    "expires": now + GUARD.YT_OEMBED_TTL,
                    "author": "",
                }
            }
        )
        with unittest.mock.patch.dict(os.environ, {"CHAOS_YT_EXPECTED_AUTHORS": "Channel One"}, clear=False):
            with unittest.mock.patch.object(GUARD.urllib.request, "urlopen") as urlopen:
                self.assertFalse(GUARD.youtube_video_exists("AbCdEfGhIjK"))
                urlopen.assert_not_called()

        # Non-bool ok string would be truthy under bool(); must miss and re-fetch as locked.
        GUARD._save_oembed_cache(
            {
                "AbCdEfGhIjK": {
                    "ok": "false",
                    "expires": now + GUARD.YT_OEMBED_TTL,
                    "author": "Channel One",
                }
            }
        )
        with unittest.mock.patch.object(
            GUARD.urllib.request, "urlopen", side_effect=OSError("down")
        ):
            self.assertFalse(GUARD.youtube_video_exists("AbCdEfGhIjK"))

        # Malformed expires must not raise into never_touch / block_reason (D2).
        GUARD._save_oembed_cache(
            {
                "AbCdEfGhIjK": {
                    "ok": True,
                    "expires": "not-a-number",
                    "author": "Channel One",
                }
            }
        )
        allow = self.base / "home" / "yt-verified-delete.txt"
        self._write_allow(allow, [f"{listed} AbCdEfGhIjK {self._sha(listed)}"])
        with unittest.mock.patch.dict(
            os.environ,
            {
                "CHAOS_YT_VERIFIED_DELETE": str(allow),
                "CHAOS_YT_EXPECTED_AUTHORS": "",
            },
            clear=False,
        ):
            with unittest.mock.patch.object(
                GUARD.urllib.request, "urlopen", side_effect=OSError("down")
            ):
                self.assertFalse(GUARD.youtube_video_exists("AbCdEfGhIjK"))
                # never_touch / block_reason must not raise TypeError
                self.assertIn("never-touch", GUARD.never_touch(listed))
                self.assertIn("never-touch", GUARD.block_reason(f"rm -f {listed}", self.base, self.repo))

    def test_yt_old_renders_need_a_code_rest_refused(self):
        yt = self.base / "yt"
        (yt / "meta").mkdir(parents=True)
        for name in ("ep1.r3.mp4", "ep1.mp4", "meta/ep1.r3.mp4", "meta/notes.json"):
            (yt / name).write_text("x", encoding="utf-8")
        old = yt / "ep1.r3.mp4"
        self.assertEqual("", GUARD.never_touch(old))
        self.assertIn("outside git", self.reason(f"rm -f {old}"))
        code = GUARD.request_code([old])
        self.assertEqual("", GUARD.check(f"rm -f {old}", self.base, self.base, code)[0])
        for kept in (yt, yt / "meta", yt / "ep1.mp4", yt / "meta" / "ep1.r3.mp4", yt / "meta" / "notes.json"):
            self.assertIn("never-touch", self.reason(f"rm -rf {kept}"))
            with self.assertRaises(PermissionError):
                GUARD.request_code([kept])

    def test_cli_request_and_verify(self):
        loose = self._loose()
        out = io.StringIO()
        with unittest.mock.patch("sys.stdout", out), unittest.mock.patch.object(GUARD.Path, "cwd", return_value=self.base):
            self.assertEqual(0, GUARD.main(["--request-code", str(loose)]))
            code = out.getvalue().split()[1]
            self.assertEqual(1, GUARD.main([str(loose)]))
            self.assertEqual(0, GUARD.main(["--code", code, str(loose)]))
            self.assertEqual(1, GUARD.main(["--code", code, str(loose)]))

    def test_issue_186_one_step_delete_ttl_and_code_diagnostics(self):
        self.assertEqual(1800, GUARD.CODE_TTL)
        loose = self._loose("one-step")
        (loose / "f.txt").write_text("data", encoding="utf-8")
        out = io.StringIO()
        err = io.StringIO()
        with unittest.mock.patch("sys.stdout", out), unittest.mock.patch("sys.stderr", err), unittest.mock.patch.object(
            GUARD.Path, "cwd", return_value=self.base
        ):
            self.assertEqual(0, GUARD.main(["--request-code", str(loose)]))
            issued_line = out.getvalue().strip()
            code = issued_line.split()[1]
            self.assertIn("30 min", issued_line)
            self.assertRegex(issued_line, r"expires \d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z")
            # PreToolUse hook block_reason allows the documented delete-check --code --command without spending the code
            hook_cmd = f"python3 .chaos-engine/tool.py delete-check --code {code} --command 'rm -rf -- {loose}'"
            self.assertEqual("", GUARD.block_reason(hook_cmd, self.base, self.repo))
            self.assertEqual("", GUARD.block_reason(f"python3 .chaos-engine/tool.py delete-check --request-code {loose}", self.base, self.repo))
            # Now run main with --code and --command: it must spend the code and remove the directory
            out.truncate(0)
            out.seek(0)
            self.assertEqual(0, GUARD.main(["--code", code, "--command", f"rm -rf -- {loose}"]))
            self.assertFalse(loose.exists())
            self.assertIn("delete-check: allowed", out.getvalue())
            # Second invocation with the same code (even after directory is gone) is refused as already used
            err.truncate(0)
            err.seek(0)
            self.assertEqual(1, GUARD.main(["--code", code, "--command", f"rm -rf -- {loose}"]))
            self.assertIn("already used", err.getvalue())
            self.assertIn("already used", GUARD.block_reason(hook_cmd, self.base, self.repo))

        # Expired code reports specific expiry timestamp and leaves directory intact
        exp_dir = self._loose("expired-dir")
        (exp_dir / "keep.txt").write_text("keep", encoding="utf-8")
        stale = GUARD.request_code([exp_dir], ttl=-5)
        err = io.StringIO()
        with unittest.mock.patch("sys.stderr", err), unittest.mock.patch.object(GUARD.Path, "cwd", return_value=self.base):
            self.assertEqual(1, GUARD.main(["--code", stale, "--command", f"rm -rf -- {exp_dir}"]))
            self.assertTrue(exp_dir.exists())
            self.assertRegex(err.getvalue(), r"code expired at \d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z")

        # Path mismatch leaves code unspent and does not delete either directory
        dir_a = self._loose("dir-a")
        dir_b = self._loose("dir-b")
        code_a = GUARD.request_code([dir_a])
        err = io.StringIO()
        with unittest.mock.patch("sys.stderr", err), unittest.mock.patch.object(GUARD.Path, "cwd", return_value=self.base):
            self.assertEqual(1, GUARD.main(["--code", code_a, "--command", f"rm -rf -- {dir_b}"]))
            self.assertIn("different path list", err.getvalue())
            self.assertTrue(dir_a.exists())
            self.assertTrue(dir_b.exists())
            # A non-delete segment is refused before the code is spent.
            err.truncate(0)
            err.seek(0)
            self.assertEqual(1, GUARD.main(["--code", code_a, "--command", f"rm -rf -- {dir_a} && echo smuggled"]))
            self.assertTrue(dir_a.exists())
            self.assertEqual(0, GUARD.main(["--code", code_a, "--command", f"rm -rf -- {dir_a}"]))
            self.assertFalse(dir_a.exists())
            # A Python delete that also runs another command is not a pure delete.
            py_dir = self._loose("py-smuggle")
            py_code = GUARD.request_code([py_dir])
            py_cmd = (
                "python3 -c 'import shutil; shutil.rmtree(\""
                + str(py_dir)
                + "\"); import os; os.system(\"echo smuggled\")'"
            )
            self.assertEqual(1, GUARD.main(["--code", py_code, "--command", py_cmd]))
            self.assertTrue(py_dir.exists())
            self.assertEqual(0, GUARD.main(["--code", py_code, "--command", f"rm -rf -- {py_dir}"]))
            self.assertFalse(py_dir.exists())
            # find -delete that also -execs is not a pure delete.
            find_dir = self._loose("find-smuggle")
            find_code = GUARD.request_code([find_dir])
            find_cmd = f"find {find_dir} -delete -exec echo smuggled \\;"
            self.assertEqual(1, GUARD.main(["--code", find_code, "--command", find_cmd]))
            self.assertTrue(find_dir.exists())
            self.assertEqual(0, GUARD.main(["--code", find_code, "--command", f"rm -rf -- {find_dir}"]))
            self.assertFalse(find_dir.exists())

    def test_hook_blocks_and_doctor_row_passes(self):
        guard = load("chaos_engine_guard_hook_7251", hooks_root(CORE) / "guard.py")
        (self.repo / "u.txt").write_text("u", encoding="utf-8")
        with unittest.mock.patch.object(guard, "_delete_guard", return_value=GUARD):
            self.assertIn("Delete guard", guard.delete_guard_reason((f"rm -rf {self.repo}",), self.base))
        self.assertIsNotNone(guard._delete_guard())  # Real wiring: the hook finds the core module.
        event = {"hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_input": {"command": f"rm -rf {self.repo}"}, "cwd": str(self.base)}
        skill = {"hook_event_name": "PreSkillShellCommand", "tool_name": "Bash", "tool_input": {"command": f"rm -rf {self.repo}"}, "cwd": str(self.base)}
        with unittest.mock.patch.object(guard, "_delete_guard", return_value=GUARD), unittest.mock.patch.object(guard, "_record_denial_with_significance"), unittest.mock.patch.object(guard, "_run_event", return_value=0) as rest:
            self.assertEqual(2, guard._guarded_event(event, "claude"))
            self.assertEqual(2, guard._guarded_event(skill, "claude"))
            rest.assert_not_called()
        permission = {"hook_event_name": "PermissionRequest", "tool_name": "Bash", "tool_input": {"command": f"rm -rf {self.repo}"}, "cwd": str(self.base)}
        with unittest.mock.patch.object(guard, "_delete_guard", return_value=GUARD), unittest.mock.patch.object(guard, "_record_denial_with_significance"), unittest.mock.patch.object(guard, "_run_event", return_value=0) as rest:
            self.assertEqual(2, guard._guarded_event(permission, "codex"))
            rest.assert_not_called()
            self.assertEqual(0, guard._guarded_event(permission, "claude"))
            rest.assert_called_once()
        for name in ("Interrupt", "PreModelRequest", "PostModelRequest"):
            observed = {"hook_event_name": name, "cwd": str(self.base)}
            with unittest.mock.patch.object(guard, "_run_event", return_value=7) as rest:
                stdout = io.StringIO()
                with contextlib.redirect_stdout(stdout):
                    self.assertEqual(0, guard._guarded_event(observed, "codex"))
                rest.assert_not_called()
                text = stdout.getvalue()
                self.assertNotIn("followup", text)
                self.assertNotIn("additionalContext", text)
                self.assertNotIn("systemMessage", text)
        self.assertIn("_guarded_event", _module_text(hooks_root(CORE) / "guard.py").split("def main()")[1])
        self.assertEqual(("pass", ""), GUARD.doctor_check(CORE))
        install = load("chaos_engine_install_7251", installer_entry(CORE, "install.py"))
        self.assertEqual(("pass",), install.delete_guard_status(CORE))
        status = install.backup_remote_advisory(self.repo, CORE)
        self.assertEqual("warn", status[0])
        self.assertIn("no remote", status[1])
        self.push()
        (self.repo / "u.txt").unlink()
        self.assertEqual(("pass",), install.backup_remote_advisory(self.repo, CORE))


    def test_backup_remote_silent_in_consumer_mode(self):
        """#7263 superseded 2026.10.30.2: consumer mode is silent (Client/Coordinator)."""
        self.push()
        self.assertEqual(("pass", ""), GUARD.backup_remote_status(self.repo))
        marker = self.repo / ".chaos-engine-state" / "consumer-mode"
        marker.parent.mkdir()
        marker.write_text("consumer\n", encoding="utf-8")
        exclude = self.repo / ".git" / "info" / "exclude"
        exclude.write_text("/.chaos-engine-state/\n/.memory/\n", encoding="utf-8")
        (self.repo / ".memory").mkdir()
        (self.repo / ".memory" / "m.md").write_text("only copy", encoding="utf-8")
        status, reason = GUARD.backup_remote_status(self.repo)
        self.assertEqual("pass", status)
        self.assertEqual("", reason)

class RawFilesystemDeleteGuardTest(unittest.TestCase):
    """Red-without-fix coverage for mv / rsync --delete / Path().rmdir|unlink."""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.base = Path(self.temp.name).resolve()
        home = self.base / "home"
        home.mkdir()
        self.patches = [
            unittest.mock.patch.object(GUARD, "DEFAULT_ALLOW", ()),
            unittest.mock.patch.dict(os.environ, {"HOME": str(home), "XDG_STATE_HOME": str(home / "state")}),
        ]
        for patch in self.patches:
            patch.start()
        self.loose = self.base / "precious"
        self.loose.mkdir()
        (self.loose / "only.txt").write_text("only-copy", encoding="utf-8")

    def tearDown(self):
        for patch in reversed(self.patches):
            patch.stop()
        self.temp.cleanup()

    def reason(self, command: str) -> str:
        return GUARD.block_reason(command, self.base, None)

    def test_mv_protected_source_refused_rename_of_pushed_allowed(self):
        self.assertIn("outside git", self.reason(f"mv {self.loose} {self.base / 'elsewhere'}"))
        self.assertIn("outside git", self.reason(f"mv {self.loose} {self.base / 'Trash' / 'precious'}"))
        self.assertIn("cannot tell", self.reason("mv $SRC /tmp/out"))
        repo = self.base / "repo"
        repo.mkdir()
        git(repo, "init", "-q", "-b", "main")
        (repo / "a.txt").write_text("a", encoding="utf-8")
        git(repo, "add", ".")
        git(repo, "commit", "-qm", "init")
        remote = self.base / "remote.git"
        subprocess.run([GIT, "init", "-q", "--bare", str(remote)], check=True, capture_output=True)  # nosec B603
        git(repo, "remote", "add", "origin", str(remote))
        git(repo, "push", "-q", "-u", "origin", "main")
        self.assertEqual("", self.reason(f"mv {repo / 'a.txt'} {repo / 'b.txt'}"))

    def test_rsync_delete_dest_refused_plain_rsync_allowed(self):
        self.assertIn("outside git", self.reason(f"rsync -a --delete {self.base / 'empty'}/ {self.loose}/"))
        self.assertIn("outside git", self.reason(f"rsync -a --delete-excluded {self.base / 'empty'}/ {self.loose}/"))
        self.assertIn("outside git", self.reason(f"rsync -a --remove-source-files {self.loose}/ {self.base / 'copy'}/"))
        self.assertEqual("", self.reason(f"rsync -a {self.loose}/ {self.base / 'copy'}/"))
        self.assertIn("cannot tell", self.reason("rsync -a --delete $SRC/ $DEST/"))

    def test_pathlib_constructor_unlink_and_rmdir_refused(self):
        target = self.loose / "only.txt"
        unlink_cmd = "python3 -c \"from pathlib import Path; Path('%s').unlink()\"" % target
        rmdir_cmd = "python3 -c \"from pathlib import Path; Path('%s').rmdir()\"" % self.loose
        heredoc = "python3 <<'PY'\nfrom pathlib import Path\nPath('%s').rmtree()\nPY" % self.loose
        self.assertIn("outside git", self.reason(unlink_cmd))
        self.assertIn("outside git", self.reason(rmdir_cmd))
        self.assertIn("outside git", self.reason(heredoc))

    def test_backups_watch_self_test_and_doctor_tip_no_daemon(self):
        watch = load("chaos_engine_backups_watch", runtime_root(CORE) / "backups_watch.py")
        with unittest.mock.patch.dict(os.environ, {"XDG_STATE_HOME": str(self.base / "home" / "state")}):
            self.assertEqual(0, watch.main(["--self-test"]))
            log = watch.log_path()
            self.assertTrue(log.is_file())
            last = json.loads(log.read_text(encoding="utf-8").splitlines()[-1])
            self.assertEqual("SELF_TEST", last["event"])
            self.assertIn("pid", last)
            self.assertIn("cmdline", last)
            root = self.base / "backups"
            root.mkdir()
            # Seed baseline, then create a child, resnapshot, delete child, resnapshot -> DELETE log.
            self.assertEqual(0, watch.main(["--path", str(root), "--force-poll", "--once", "--poll-seconds", "0.2"]))
            (root / "gone").mkdir()
            self.assertEqual(0, watch.main(["--path", str(root), "--force-poll", "--once", "--poll-seconds", "0.2"]))
            before = len(log.read_text(encoding="utf-8").splitlines())
            (root / "gone").rmdir()
            self.assertEqual(0, watch.main(["--path", str(root), "--force-poll", "--once", "--poll-seconds", "0.2"]))
            lines = log.read_text(encoding="utf-8").splitlines()
            self.assertGreater(len(lines), before)
            self.assertTrue(any('"event": "DELETE"' in line and "gone" in line for line in lines))
        status, reason = watch.doctor_row()
        self.assertEqual("pass", status)
        self.assertIn("tool.py backups-watch", reason)
        install = load("chaos_engine_install_rawfs", installer_entry(CORE, "install.py"))
        row = install.backups_watch_advisory(CORE)
        self.assertEqual("pass", row[0])
        self.assertIn("backups-watch", row[1])
        docs = (references_root(CORE) / "execution-workflows.md").read_text(encoding="utf-8")
        self.assertIn("Backup dir = push to remote before parking", docs)
        self.assertIn("backups-watch", docs)
        entry = (references_root(CORE) / "bot-entry.md").read_text(encoding="utf-8")
        self.assertIn("backup dir = push", entry.casefold())



class SymlinkFollowDeleteGuardTest(unittest.TestCase):
    """D1: tree ops resolve symlink operands; plain rm of a link stays link-only."""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.base = Path(self.temp.name).resolve()
        home = self.base / "home"
        home.mkdir()
        self.patches = [
            unittest.mock.patch.object(GUARD, "DEFAULT_ALLOW", ()),
            unittest.mock.patch.dict(os.environ, {"HOME": str(home), "XDG_STATE_HOME": str(home / "state")}),
        ]
        for patch in self.patches:
            patch.start()
        self.precious = self.base / "precious"
        self.precious.mkdir()
        (self.precious / "KEEP.txt").write_text("keep", encoding="utf-8")
        self.alias = self.base / "alias"
        self.alias.symlink_to(self.precious)
        self.empty = self.base / "empty"
        self.empty.mkdir()

    def tearDown(self):
        for patch in reversed(self.patches):
            patch.stop()
        self.temp.cleanup()

    def reason(self, command: str) -> str:
        return GUARD.block_reason(command, self.base, None)

    def test_find_delete_through_symlink_refuses_target(self):
        self.assertIn("outside git", self.reason(f"find {self.alias} -type f -delete"))
        self.assertIn("outside git", self.reason(f"find {self.alias} -type f -exec rm -f {{}} +"))

    def test_rsync_delete_through_symlink_refuses_target(self):
        self.assertIn("outside git", self.reason(f"rsync -a --delete {self.empty}/ {self.alias}/"))
        self.assertIn(
            "outside git",
            self.reason(f"rsync -a --remove-source-files {self.alias}/ {self.base / 'copy'}/"),
        )

    def test_rm_recursive_trailing_slash_follows_plain_rm_link_allowed(self):
        self.assertIn("outside git", self.reason(f"rm -rf {self.alias}/"))
        self.assertEqual("", self.reason(f"rm -rf {self.alias}"))

    def test_shutil_rmtree_through_symlink_refuses_target(self):
        cmd = "python3 -c \"import shutil; shutil.rmtree('%s')\"" % self.alias
        self.assertIn("outside git", self.reason(cmd))

    def test_mv_trailing_slash_follows_plain_mv_link_allowed(self):
        self.assertIn("outside git", self.reason(f"mv {self.alias}/ {self.base / 'elsewhere'}"))
        self.assertEqual("", self.reason(f"mv {self.alias} {self.base / 'elsewhere'}"))

    def test_broken_symlink_follow_fails_closed(self):
        broken = self.base / "broken"
        broken.symlink_to(self.base / "missing-target")
        self.assertIn("cannot resolve", self.reason(f"find {broken} -delete"))
        self.assertIn("cannot resolve", self.reason(f"rsync -a --delete {self.empty}/ {broken}/"))


class SessionCloseWorktreeCleanupTests(unittest.TestCase):
    """#489: verified-merged temporary worktrees & branches remove cleanly; unmerged/dirty refuse."""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.origin = self.base / "origin.git"
        self.repo = self.base / "repo"
        subprocess.run(["git", "init", "--bare", str(self.origin)], check=True, capture_output=True)
        subprocess.run(["git", "clone", str(self.origin), str(self.repo)], check=True, capture_output=True)
        subprocess.run(["git", "-C", str(self.repo), "checkout", "-B", "main"], check=True, capture_output=True)
        subprocess.run(["git", "-C", str(self.repo), "config", "user.email", "t@example.invalid"], check=True)
        subprocess.run(["git", "-C", str(self.repo), "config", "user.name", "Test"], check=True)
        (self.repo / "a.txt").write_text("base\n", encoding="utf-8")
        subprocess.run(["git", "-C", str(self.repo), "add", "a.txt"], check=True)
        subprocess.run(["git", "-C", str(self.repo), "commit", "-m", "base"], check=True, capture_output=True)
        subprocess.run(["git", "-C", str(self.repo), "push", "-u", "origin", "main"], check=True, capture_output=True)
        subprocess.run(["git", "-C", str(self.repo), "remote", "set-head", "origin", "main"], check=True, capture_output=True)

    def test_merged_clean_worktree_remove_allowed_and_unmerged_or_dirty_refused(self):
        merged_wt = self.base / "wt-merged"
        subprocess.run(
            ["git", "-C", str(self.repo), "worktree", "add", "-b", "feat-merged", str(merged_wt), "origin/main"],
            check=True,
            capture_output=True,
        )
        # Clean and merged into origin/main -> allowed without owner code.
        self.assertEqual("", GUARD.block_reason(f"git worktree remove {merged_wt}", self.repo, self.repo))
        self.assertEqual("", GUARD.block_reason("git branch -d feat-merged", self.repo, self.repo))

        # Dirty worktree -> refused.
        (merged_wt / "dirty.txt").write_text("wip\n", encoding="utf-8")
        self.assertIn("dirty", GUARD.block_reason(f"git worktree remove {merged_wt}", self.repo, self.repo))
        self.assertIn("dirty", GUARD.block_reason(f"git worktree remove --force {merged_wt}", self.repo, self.repo))

        # Unmerged worktree & git branch -D on unmerged -> refused.
        unmerged_wt = self.base / "wt-unmerged"
        subprocess.run(
            ["git", "-C", str(self.repo), "worktree", "add", "-b", "feat-unmerged", str(unmerged_wt), "origin/main"],
            check=True,
            capture_output=True,
        )
        (unmerged_wt / "u.txt").write_text("u\n", encoding="utf-8")
        subprocess.run(["git", "-C", str(unmerged_wt), "add", "u.txt"], check=True)
        subprocess.run(["git", "-C", str(unmerged_wt), "commit", "-m", "unmerged"], check=True, capture_output=True)
        self.assertIn("not merged", GUARD.block_reason(f"git worktree remove {unmerged_wt}", self.repo, self.repo))
        self.assertIn("unmerged", GUARD.block_reason("git branch -D feat-unmerged", self.repo, self.repo))

        # Primary checkout cannot be removed via worktree remove.
        self.assertIn("primary checkout", GUARD.block_reason(f"git worktree remove {self.repo}", self.repo, self.repo))

    def test_pre_done_flags_leftover_session_worktrees_after_merged_pr(self):
        import importlib.util

        spec = importlib.util.spec_from_file_location("ce_pre_done_489", runtime_root(ROOT) / "pre_done_review.py")
        pre_done = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(pre_done)
        wt = self.base / "wt-leftover"
        subprocess.run(
            ["git", "-C", str(self.repo), "worktree", "add", "-b", "feat-leftover", str(wt), "origin/main"],
            check=True,
            capture_output=True,
        )
        obs = {
            "proofs": [{"id": "unit", "ran": True}],
            "pr_merged": True,
            "project_root": str(self.repo),
            "session_worktrees": [str(wt)],
            "session_branches": ["feat-leftover"],
        }
        findings = pre_done.mechanical_problems(obs)
        self.assertTrue(any("leftover temporary worktree" in item for item in findings))
        self.assertTrue(any("leftover merged branch" in item for item in findings))

        subprocess.run(["git", "-C", str(self.repo), "worktree", "remove", str(wt)], check=True, capture_output=True)
        subprocess.run(["git", "-C", str(self.repo), "branch", "-d", "feat-leftover"], check=True, capture_output=True)
        self.assertEqual([], pre_done.mechanical_problems(obs))


if __name__ == "__main__":
    unittest.main()
