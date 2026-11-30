"""Project MemPalace config follows the palace embedder and stays on sqlite_exact."""

from __future__ import annotations

import json
import sqlite3
import subprocess
import tempfile
import unittest
from pathlib import Path

import runpy


ROOT = Path(__file__).resolve().parents[2]


def _load(name: str, relative: str):
    return runpy.run_path(str(ROOT / relative), run_name=name)


def _repo(path: Path, model: str) -> None:
    subprocess.run(["git", "init"], cwd=path, check=True, capture_output=True)
    palace = path / ".git" / "chaos-engine" / "mempalace"
    palace.mkdir(parents=True)
    connection = sqlite3.connect(palace / "sqlite_exact.sqlite3")
    connection.execute("CREATE TABLE meta (key TEXT, value TEXT)")
    connection.execute(
        "INSERT INTO meta (key, value) VALUES (?, ?)",
        ("embedder_model:mempalace_drawers", model),
    )
    connection.commit()
    connection.close()


class MempalaceProjectConfigTest(unittest.TestCase):
    def test_minilm_palace_overwrites_a_gemma_config_and_stays_aligned(self) -> None:
        stores = _load("ce_mempalace_config_stores", "runtime/stores.py")
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            _repo(root, "minilm")
            config = root / ".git" / "chaos-engine" / "mempalace-config" / "config.json"
            config.parent.mkdir(parents=True)
            config.write_text(
                json.dumps({"backend": "chroma", "embedding_model": "embeddinggemma2", "kept": 1}),
                encoding="utf-8",
            )
            first = stores["ensure_mempalace_project_config"](root)
            self.assertEqual("minilm", first["embeddingModel"])
            self.assertIs(True, first["wrote"])
            written = json.loads(config.read_text(encoding="utf-8"))
            self.assertEqual("sqlite_exact", written["backend"])
            self.assertEqual("minilm", written["embedding_model"])
            self.assertEqual(1, written["kept"])
            second = stores["ensure_mempalace_project_config"](root)
            self.assertIs(False, second["wrote"])
            self.assertIsNone(stores["mempalace_config_gap"](root))

    def test_missing_config_on_a_recorded_palace_is_a_gap_until_ensure(self) -> None:
        stores = _load("ce_mempalace_config_gap", "runtime/stores.py")
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            _repo(root, "minilm")
            self.assertEqual("missing", stores["mempalace_config_gap"](root))
            stores["ensure_mempalace_project_config"](root)
            self.assertIsNone(stores["mempalace_config_gap"](root))

    def test_doctor_names_a_disagreement_without_requiring_recovery(self) -> None:
        stores = _load("ce_mempalace_config_doctor_stores", "runtime/stores.py")
        overlay = _load("ce_mempalace_config_overlay", "runtime/overlay_match.py")
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            _repo(root, "minilm")
            config = stores["mempalace_project_config_dir"](root) / "config.json"
            config.parent.mkdir(parents=True)
            config.write_text(
                json.dumps({"backend": "sqlite_exact", "embedding_model": "embeddinggemma2"}) + "\n",
                encoding="utf-8",
            )
            result = {"status": "healthy", "components": {}}
            overlay["apply_mempalace_backend_doctor"](result, root)
            row = result["components"]["mempalace-config"]
            self.assertEqual("degraded", row["status"])
            self.assertEqual("advisory", row["taskImpact"])
            self.assertEqual("disagree", row["reason"])
            self.assertIn("repair --project . --component mempalace", row["fixNext"])
            self.assertEqual("healthy", result["status"])

    def test_runtime_init_writes_the_config_for_an_existing_palace(self) -> None:
        hosts = _load("ce_mempalace_config_hosts", "runtime/hosts.py")
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            _repo(root, "minilm")
            hosts["initialize_mempalace_runtime"](root)
            config = root / ".git" / "chaos-engine" / "mempalace-config" / "config.json"
            written = json.loads(config.read_text(encoding="utf-8"))
            self.assertEqual("sqlite_exact", written["backend"])
            self.assertEqual("minilm", written["embedding_model"])


if __name__ == "__main__":
    unittest.main()
