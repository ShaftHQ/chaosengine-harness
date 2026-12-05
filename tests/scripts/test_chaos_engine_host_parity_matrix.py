"""Conformance-matrix host ids that the host router enumerates are present."""

from __future__ import annotations

import importlib.util
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
from runtime.repo_layout import runtime_root  # noqa: E402


def _hosts():
    path = runtime_root(ROOT) / "hosts.py"
    spec = importlib.util.spec_from_file_location("ce_hosts_parity_matrix", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class HostParityMatrixTests(unittest.TestCase):
    def test_enumerated_host_ids_are_in_the_conformance_matrix(self) -> None:
        hosts = _hosts()
        matrix = json.loads(
            (ROOT / "evals" / "conformance-matrix.json").read_text(encoding="utf-8")
        )
        matrix_ids = {
            row["host"]
            for row in matrix["hosts"]
            if isinstance(row, dict) and isinstance(row.get("host"), str)
        }
        enumerated = set(hosts.host_routes())
        self.assertTrue(enumerated)
        matched = sorted(host_id for host_id in matrix_ids if host_id in enumerated)
        self.assertTrue(matched)
        missing = sorted(host_id for host_id in enumerated if host_id not in matrix_ids)
        self.assertEqual([], missing)


if __name__ == "__main__":
    unittest.main()
