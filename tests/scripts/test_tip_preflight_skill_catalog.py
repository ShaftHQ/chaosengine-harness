"""Tip preflight: a new on-demand skill must be in the level-1 catalog."""

from __future__ import annotations

import sys

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
_HARNESS = ROOT / "harness"
if _HARNESS.is_dir() and str(_HARNESS) not in sys.path:
    sys.path.insert(0, str(_HARNESS))
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from runtime.repo_layout import skills_root  # noqa: E402


def _load():
    path = skills_root(ROOT) / "local-agency/scripts/tip_preflight.py"
    spec = importlib.util.spec_from_file_location("ce_tip_preflight_catalog", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


TIP = _load()


def _repo(tmp_path: Path, *, linked: bool) -> Path:
    root = tmp_path / "repo"
    (root / "references").mkdir(parents=True)
    catalog = "See [`../skills/explore/SKILL.md`](../skills/explore/SKILL.md).\n" if linked else "empty\n"
    (root / "references" / "level-1-catalog.md").write_text(catalog, encoding="utf-8")
    index = {
        "entries": [
            {"family": "on-demand", "path": "skills/explore/SKILL.md"},
            {"family": "core", "path": "skills/chaos-engine/SKILL.md"},
        ]
    }
    (root / "harness-index.json").write_text(json.dumps(index), encoding="utf-8")
    return root


def test_missing_on_demand_skill_fails_preflight(tmp_path: Path):
    root = _repo(tmp_path, linked=False)
    failures = TIP.preflight_failures(root, ["skills/explore/SKILL.md"])
    assert any("level-1-catalog.md: skills/explore/SKILL.md" in item for item in failures)


def test_linked_on_demand_skill_passes_catalog_check(tmp_path: Path):
    root = _repo(tmp_path, linked=True)
    assert TIP.skill_catalog_failures(root, ["skills/explore/SKILL.md"]) == []


def test_core_skill_is_not_a_level1_requirement(tmp_path: Path):
    root = _repo(tmp_path, linked=False)
    assert TIP.skill_catalog_failures(root, ["skills/chaos-engine/SKILL.md"]) == []


def test_census_skips_a_tree_without_the_hygiene_script(tmp_path: Path):
    root = _repo(tmp_path, linked=True)
    assert TIP.census_failures(root, ["runtime/explore.py"]) == []
