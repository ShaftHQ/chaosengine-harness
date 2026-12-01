"""#474 REQ-20 S1 Learning Session -> draft_from_learning_session wiring (org-hub consent matrix)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import runtime.org_lessons as org_lessons  # noqa: E402
from runtime import learning_session  # noqa: E402


def test_draft_from_learning_session_default_deny(tmp_path):
    (tmp_path / ".chaos-engine-user").mkdir()
    notes = [{"track": "project", "lesson": "A verified project-track insight about testing.", "instruction": "x"}]
    assert org_lessons.draft_from_learning_session(tmp_path, notes, consent_path=tmp_path / "none.json") == []
    assert org_lessons.draft_from_learning_session(tmp_path, notes, consent_path=_consent(tmp_path, "deny")) == []


def _consent(tmp_path: Path, decision: str) -> Path:
    p = tmp_path / "org-hub-consent.json"
    p.write_text(json.dumps({"decision": decision}), encoding="utf-8")
    return p


def test_draft_from_learning_session_allow_outbox_only(tmp_path):
    (tmp_path / ".chaos-engine-user").mkdir()
    notes = [{"track": "project", "lesson": "A verified project-track insight about testing discipline.", "instruction": "x"}]
    created = org_lessons.draft_from_learning_session(tmp_path, notes, consent_path=_consent(tmp_path, "allow"), max_drafts=3)
    assert 1 <= len(created) <= 3
    outbox = tmp_path / ".chaos-engine-state" / "org-hub" / "outbox"
    assert list(outbox.glob("*.md"))
    assert not (tmp_path / ".chaos-engine-state" / "org-hub" / "cache").exists()  # never auto-pushed


def test_learning_session_finalize_never_breaks_without_consent(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("CHAOS_ENGINE_USER_HOME", str(tmp_path / "home"))
    monkeypatch.setenv("CHAOS_ENGINE_CONFIG_HOME", str(tmp_path / "home" / ".config"))
    receipt = learning_session.finalize("s", disposition="issues-first", extract_heuristics=False)
    assert receipt["draftPrs"] is False
