"""#495 REQ-1: Context-Budget Mode, Read-Only Detection, and Prefix-Order Invariant."""

from __future__ import annotations

import http.server
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
from runtime.repo_layout import hooks_root, runtime_root, tool_entry, harness_root  # noqa: E402
CONTEXT_BUDGET = runtime_root(ROOT) / "context_budget.py"
LIFECYCLE = hooks_root(ROOT) / "lifecycle.py"


def _load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {path}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


class ContextBudget495Test(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.cb = _load(CONTEXT_BUDGET, "ce_context_budget_495")
        cls.lc = _load(LIFECYCLE, "ce_lifecycle_495")

    def _isolated_env(self, root: Path, **extra: str) -> dict[str, str]:
        for name in ("mempalace", "graphify", "registry", "tasks", "home"):
            (root / name).mkdir(exist_ok=True)
        env = os.environ.copy()
        env["CHAOS_ENGINE_MEMPALACE"] = str(root / "mempalace")
        env["CHAOS_ENGINE_GRAPHIFY_OUT"] = str(root / "graphify")
        env["CHAOS_ENGINE_STORE_REGISTRY"] = str(root / "registry")
        env["CHAOS_ENGINE_TASKS_DIR"] = str(root / "tasks")
        env["HOME"] = str(root / "home")
        env["USERPROFILE"] = str(root / "home")
        for key in (
            "CHAOS_ENGINE_CONTEXT_WINDOW",
            "CHAOS_ENGINE_SMALL_WINDOW_THRESHOLD",
            "CHAOS_ENGINE_TOKEN_BUDGET",
            "CHAOS_ENGINE_HOST_CONFIG",
            "CHAOS_ENGINE_LOOPBACK_URL",
        ):
            env.pop(key, None)
        env.update(extra)
        return env

    def test_req1_ac1_env_and_threshold_detection(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            r60 = subprocess.run(
                [sys.executable, str(tool_entry(ROOT)), "entry", "--full"],
                cwd=ROOT,
                env=self._isolated_env(root, CHAOS_ENGINE_CONTEXT_WINDOW="60000"),
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertIn("context-budget: on (window 60000, source env)", r60.stdout)

            r300 = subprocess.run(
                [sys.executable, str(tool_entry(ROOT)), "entry", "--full"],
                cwd=ROOT,
                env=self._isolated_env(root, CHAOS_ENGINE_CONTEXT_WINDOW="300000"),
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertIn("context-budget: off (window 300000, source env)", r300.stdout)

            r_thresh = subprocess.run(
                [sys.executable, str(tool_entry(ROOT)), "entry", "--full"],
                cwd=ROOT,
                env=self._isolated_env(
                    root,
                    CHAOS_ENGINE_CONTEXT_WINDOW="200000",
                    CHAOS_ENGINE_SMALL_WINDOW_THRESHOLD="128000",
                ),
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertIn("context-budget: off (window 200000, source env)", r_thresh.stdout)

    def test_req1_ac2_explicit_token_budget_override(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            env_default = self._isolated_env(root, CHAOS_ENGINE_CONTEXT_WINDOW="60000")
            self.assertEqual("ultra-lean", self.lc.resolve_token_budget_mode(env_default, root))

            env_deep = self._isolated_env(
                root,
                CHAOS_ENGINE_CONTEXT_WINDOW="60000",
                CHAOS_ENGINE_TOKEN_BUDGET="deep",
            )
            self.assertEqual("deep", self.lc.resolve_token_budget_mode(env_deep, root))
            r_deep = subprocess.run(
                [sys.executable, str(tool_entry(ROOT)), "entry", "--full"],
                cwd=ROOT,
                env=env_deep,
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertIn("Token budget: deep", r_deep.stdout)

    def test_req1_ac3_host_config_readonly_mtime_unchanged(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            cfg = root / "opencode.json"
            cfg.write_text(
                json.dumps({"provider": {"local": {"models": {"q": {"limit": {"context": 60000}}}}}}),
                encoding="utf-8",
            )
            before = cfg.stat().st_mtime_ns
            env = self._isolated_env(root, CHAOS_ENGINE_HOST_CONFIG=str(cfg))
            info = self.cb.detect_context_budget(root, environ=env)
            after = cfg.stat().st_mtime_ns
            self.assertEqual(before, after)
            self.assertTrue(info["enabled"])
            self.assertEqual(60000, info["window"])
            self.assertEqual("host-config", info["source"])

    def test_req1_loopback_props_detection(self) -> None:
        class _Handler(http.server.BaseHTTPRequestHandler):
            def do_GET(self):  # noqa: N802
                if self.path == "/props":
                    body = json.dumps({"default_generation_settings": {"n_ctx": 65536}}).encode("utf-8")
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.end_headers()
                    self.wfile.write(body)
                else:
                    self.send_response(404)
                    self.end_headers()

            def log_message(self, *args):
                return

        srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
        thread = threading.Thread(target=srv.serve_forever, daemon=True)
        thread.start()
        try:
            port = srv.server_address[1]
            with tempfile.TemporaryDirectory() as td:
                env = self._isolated_env(
                    Path(td),
                    CHAOS_ENGINE_LOOPBACK_URL=f"http://127.0.0.1:{port}",
                )
                info = self.cb.detect_context_budget(Path(td), environ=env)
            self.assertTrue(info["enabled"])
            self.assertEqual(65536, info["window"])
            self.assertEqual("loopback", info["source"])
        finally:
            srv.shutdown()
            srv.server_close()

    def test_req1_ac4_and_ac5_token_cap_safety_blocks_and_prefix_order(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            env = self._isolated_env(root, CHAOS_ENGINE_CONTEXT_WINDOW="60000")
            # Seed an unfinished task in isolated tasks dir to test Prefix-Order Invariant.
            tasks_dir = Path(env["CHAOS_ENGINE_TASKS_DIR"])
            (tasks_dir / "t1.jsonl").write_text(
                json.dumps({"t": 1700000000, "step": "s1", "workdir": str(ROOT), "next": "finish I1"}) + "\n",
                encoding="utf-8",
            )
            small_out = subprocess.check_output(
                [sys.executable, str(tool_entry(ROOT)), "entry", "--full"],
                cwd=ROOT,
                env=env,
                text=True,
            )
            # AC4: entry + loop card <= 1200 tokens (chars / 4).
            static_only = small_out.split("Unfinished tasks", 1)[0]
            self.assertLessEqual(len(static_only) // 4, 1200)
            self.assertIn("# Micro-Worker Loop Card", small_out)

            # Prefix-Order Invariant: static safety/loop cards MUST appear before dynamic Unfinished tasks.
            self.assertLess(
                small_out.index("<!-- CHAOSENGINE-IDENTITY-TRUTH:START -->"),
                small_out.index("Unfinished tasks"),
            )
            self.assertLess(
                small_out.index("# Micro-Worker Loop Card"),
                small_out.index("Unfinished tasks"),
            )

            # AC5: protected safety blocks byte-identical between lean and default profiles.
            identity = (harness_root(ROOT) / "identity.md").read_text(encoding="utf-8")
            start = identity.index("<!-- CHAOSENGINE-IDENTITY-TRUTH:START -->")
            end = identity.index("<!-- CHAOSENGINE-IDENTITY-TRUTH:END -->") + len(
                "<!-- CHAOSENGINE-IDENTITY-TRUTH:END -->"
            )
            truth_block = identity[start:end]
            ethics_block = (harness_root(ROOT) / "companions" / "ethics-card.md").read_text(encoding="utf-8").strip()

            default_out = subprocess.check_output(
                [sys.executable, str(tool_entry(ROOT)), "entry", "--full"],
                cwd=ROOT,
                env=self._isolated_env(root),
                text=True,
            )
            self.assertIn(truth_block, small_out)
            self.assertIn(truth_block, default_out)
            self.assertIn(ethics_block, small_out)
            self.assertIn(ethics_block, default_out)


if __name__ == "__main__":
    unittest.main()
