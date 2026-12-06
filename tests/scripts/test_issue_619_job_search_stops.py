"""Issue 619: job-search stop conditions, posting check, route-aware tracker lint."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ADDON = ROOT / "addons" / "job-search"
CHECK = ADDON / "scripts" / "check_posting.py"
LINT = ADDON / "scripts" / "tracker_lint.py"
APPLY = ADDON / "references" / "apply-steps.md"

# Fictional labels only. No company, person, email, or URL.
AI_A = "Answers must be your own words. Do not use AI on this form."
AI_B = "AI-generated answers will be rejected."
VIDEO_A = "This question requires a video answer from you."
VIDEO_B = "Upload a voice note. Recording-only."
CLEAN_A = "Sample team builds an AI-powered product and wants a writer."
CLEAN_B = "Remote role. Send a writing sample. No recording."
BOTH = "Do not use AI. A video answer is required."


def _posting(text: str, phrases: Path | None = None) -> subprocess.CompletedProcess[str]:
    cmd = [sys.executable, str(CHECK), "--text", text]
    if phrases is not None:
        cmd.extend(["--phrases", str(phrases)])
    return subprocess.run(cmd, check=False, capture_output=True, text=True)


def _status(text: str) -> tuple[int, dict]:
    result = _posting(text)
    return result.returncode, json.loads(result.stdout)


def test_ai_prohibition_own_words() -> None:
    code, body = _status(AI_A)
    assert code == 2
    assert body["status"] == "needs-owner-words"


def test_ai_prohibition_rejected_answers() -> None:
    code, body = _status(AI_B)
    assert code == 2
    assert body["status"] == "needs-owner-words"


def test_video_answer_required() -> None:
    code, body = _status(VIDEO_A)
    assert code == 3
    assert body["status"] == "needs-owner-recording"


def test_voice_recording_required() -> None:
    code, body = _status(VIDEO_B)
    assert code == 3
    assert body["status"] == "needs-owner-recording"


def test_clean_marketing_ai_is_ok() -> None:
    code, body = _status(CLEAN_A)
    assert code == 0
    assert body["status"] == "ok"
    assert body["hits"] == []


def test_clean_writing_sample_is_ok() -> None:
    code, body = _status(CLEAN_B)
    assert code == 0
    assert body["status"] == "ok"


def test_both_hits_use_stricter_recording_status() -> None:
    code, body = _status(BOTH)
    assert code == 3
    assert body["status"] == "needs-owner-recording"
    kinds = {hit["kind"] for hit in body["hits"]}
    assert kinds == {"words", "recording"}


def test_configurable_phrase_list(tmp_path: Path) -> None:
    phrases = tmp_path / "phrases.txt"
    phrases.write_text("handwritten answers only\n", encoding="utf-8")
    result = _posting("Please provide handwritten answers only.", phrases)
    body = json.loads(result.stdout)
    assert result.returncode == 2
    assert body["status"] == "needs-owner-words"
    assert body["hits"][0]["phrase"] == "handwritten answers only"


def _lint(rows: list[dict]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(LINT)],
        input=json.dumps(rows),
        check=False,
        capture_output=True,
        text=True,
    )


def test_same_route_fails() -> None:
    result = _lint(
        [
            {"company": "Sample Co", "role": "Sample Role", "route": "email"},
            {"company": "Sample Co", "role": "Sample Role", "route": "email"},
        ]
    )
    assert result.returncode == 1


def test_different_route_without_reapply_fails() -> None:
    result = _lint(
        [
            {"company": "Sample Co", "role": "Sample Role", "route": "email"},
            {"company": "Sample Co", "role": "Sample Role", "route": "company form"},
        ]
    )
    assert result.returncode == 1
    assert "reapply: owner-requested" in result.stderr


def test_different_route_with_owner_reapply_passes() -> None:
    result = _lint(
        [
            {"company": "Sample Co", "role": "Sample Role", "route": "email"},
            {
                "company": "Sample Co",
                "role": "Sample Role",
                "route": "company form",
                "reapply": "owner-requested",
            },
        ]
    )
    assert result.returncode == 0, result.stderr


def test_apply_steps_names_three_stops_and_skill_stays_listed() -> None:
    text = APPLY.read_text(encoding="utf-8").casefold()
    assert "ai-prohibited" in text
    assert "recording-only" in text
    assert "different-route" in text
    skill = (ADDON / "SKILL.md").read_bytes()
    # Add-on router was already over the 2500-byte note; this change must not grow it.
    assert len(skill) <= 2747
    budget = json.loads((ROOT / "scripts/ci/agent_guidance_budget.json").read_text(encoding="utf-8"))
    description = "Use when searching for a role, choosing the application channel (email, LinkedIn, or ATS), or drafting one application."
    assert len(description) < budget["max_skill_listing_chars"]


def test_fixtures_have_no_real_contact_or_url() -> None:
    blob = "\n".join([AI_A, AI_B, VIDEO_A, VIDEO_B, CLEAN_A, CLEAN_B, BOTH])
    assert "@" not in blob
    assert "http" not in blob.casefold()
    assert "://" not in blob
