"""#495 REQ-6: Local Runtime KV Cache Docs & Read-Only /props Probe."""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
_HARNESS = ROOT / "harness"
if _HARNESS.is_dir() and str(_HARNESS) not in sys.path:
    sys.path.insert(0, str(_HARNESS))
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from runtime.repo_layout import skills_root  # noqa: E402
PROBE = skills_root(ROOT) / "local-runtimes" / "scripts" / "local-openai-compat" / "kv_probe.py"
DOC = skills_root(ROOT) / "local-runtimes" / "references" / "kv-cache-and-ssd.md"


def _load_probe():
    spec = importlib.util.spec_from_file_location("ce_test_kv_probe", PROBE)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


KV = _load_probe()


class LocalRuntimeKV495Test(unittest.TestCase):
    def test_req6_ac1_readonly_props_fixture_and_zero_slots_mutation(self) -> None:
        requests_seen: list[tuple[str, str]] = []
        payload = {
            "default_generation_settings": {
                "n_ctx": 65536,
                "cache_type_k": "q8_0",
                "cache_type_v": "q8_0",
            },
            "total_slots": 1,
        }

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self) -> None:  # noqa: N802
                requests_seen.append(("GET", self.path))
                if self.path == "/props":
                    body = json.dumps(payload).encode("utf-8")
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                else:
                    self.send_response(404)
                    self.end_headers()

            def do_POST(self) -> None:  # noqa: N802
                requests_seen.append(("POST", self.path))
                self.send_response(405)
                self.end_headers()

            def log_message(self, format: str, *args) -> None:
                pass

        server = HTTPServer(("127.0.0.1", 0), Handler)
        port = server.server_port
        t = threading.Thread(target=server.serve_forever, daemon=True)
        t.start()
        try:
            proc = subprocess.run(
                [
                    sys.executable, str(PROBE),
                    "--url", f"http://127.0.0.1:{port}",
                    "--kv-layers", "10", "--kv-heads", "2", "--head-dim", "256",
                ],
                capture_output=True,
                text=True,
                check=True,
            )
        finally:
            server.shutdown()
            server.server_close()
            t.join(timeout=2)

        # AC3: strictly read-only GET /props; zero POST or /slots calls
        self.assertEqual([("GET", "/props")], requests_seen)
        # AC1: prints n_ctx, exposed KV types, and KV MiB at window
        self.assertIn("n_ctx: 65536", proc.stdout)
        self.assertIn("KV types: K=q8_0 V=q8_0", proc.stdout)
        self.assertIn("KV MiB at window: 640.00 MiB", proc.stdout)

        # Unexposed KV types gracefully reported as unexposed
        summary_unexposed = KV.inspect_props(
            {"default_generation_settings": {"n_ctx": 65536}, "total_slots": 1},
            kv_layers=10, kv_heads=2, head_dim=256,
        )
        self.assertFalse(summary_unexposed["kv_types_exposed"])
        self.assertEqual("unknown", summary_unexposed["type_k"])
        self.assertEqual(1280.0, summary_unexposed["kv_mib_at_window"])

    def test_req6_ac2_worked_hybrid_10_of_40_formula_matches_docs(self) -> None:
        # Qwen3.6-35B-A3B 10-of-40 hybrid: n_ctx=65536, kv_layers=10, kv_heads=2, head_dim=256
        f16_mib = KV.compute_kv_mib(65536, 10, 2, 256, type_k="f16")
        q8_nom = KV.compute_kv_mib(65536, 10, 2, 256, type_k="q8_0", exact_ggml=False)
        q8_exact = KV.compute_kv_mib(65536, 10, 2, 256, type_k="q8_0", exact_ggml=True)
        q4_nom = KV.compute_kv_mib(65536, 10, 2, 256, type_k="q4_0", exact_ggml=False)
        q4_exact = KV.compute_kv_mib(65536, 10, 2, 256, type_k="q4_0", exact_ggml=True)

        self.assertEqual(1280.0, f16_mib)
        self.assertEqual(640.0, q8_nom)
        self.assertEqual(680.0, q8_exact)
        self.assertEqual(320.0, q4_nom)
        self.assertEqual(360.0, q4_exact)

        doc_text = DOC.read_text(encoding="utf-8")
        for needle in (
            "10",
            "40",
            "1,280.0 MiB",
            "640.0 MiB",
            "680.0 MiB",
            "320.0 MiB",
            "360.0 MiB",
            "--ctx-checkpoints",
            "--slot-save-path",
            "#26004",
            "--no-kv-offload",
            "3x–9x",
        ):
            self.assertIn(needle, doc_text)

    def test_req6_ac3_non_loopback_refused_and_no_slots_in_code(self) -> None:
        with self.assertRaises(ValueError):
            KV.props_url("https://example.com:8080")
        with self.assertRaises(ValueError):
            KV.fetch_props("http://192.168.1.50:8080")
        src = PROBE.read_text(encoding="utf-8")
        self.assertNotIn("/slots", src)
        self.assertNotIn("POST", src)


if __name__ == "__main__":
    unittest.main()
