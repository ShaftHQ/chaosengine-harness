"""#474 REQ-12/REQ-14 org-hub provenance (in addition to test_chaos_engine_memory_provenance_6520)."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from runtime import memory_provenance  # noqa: E402


def test_org_hub_origin_registered_not_trusted():
    assert "org-hub" in memory_provenance.ORIGINS
    assert "org-hub" not in memory_provenance.TRUSTED_ORIGINS
    assert memory_provenance.normalize_origin("org-hub") == "org-hub"
    assert memory_provenance.default_trust("org-hub") != "trusted"


def test_org_hub_synced_lesson_verified_retrievable_not_promotable():
    item = {
        "id": "ol-0123abcd",
        "text": "x",
        "provenance": {"origin": "org-hub", "trust": "verified", "verifiedBy": "hub-ci", "verifiedAt": "2026-01-01"},
    }
    prov = memory_provenance.read_provenance(item)
    assert prov["origin"] == "org-hub" and prov["trust"] == "verified" and prov["verifiedBy"]
    assert memory_provenance.is_retrievable(item) is True
    assert memory_provenance.is_promotable(item) is False  # until a local promote
    assert memory_provenance.is_promotable(memory_provenance.promote_local(item, by="owner")) is True


def test_org_hub_nested_provenance_read():
    item = {"origin": None, "trust": None, "provenance": {"origin": "org-hub", "trust": "verified", "verifiedBy": "ci", "verifiedAt": 1}}
    assert memory_provenance.read_provenance(item)["origin"] == "org-hub"
