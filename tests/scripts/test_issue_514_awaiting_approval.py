"""Proof that awaiting-approval with a draft is a valid close."""

import importlib.util
import pathlib
import sys

_PATH = pathlib.Path(__file__).resolve().parents[2] / "runtime" / "enhancement_disposition.py"
_spec = importlib.util.spec_from_file_location("enhancement_disposition", _PATH)
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)

enhancement_errors = _mod.enhancement_errors


def _note(*, enhancements: str = "") -> str:
    return f"# Retrospective\n\n{enhancements}"


def awaiting_approval_draft_block(draft: str = "initial notes") -> str:
    return "## Enhancements\n\n- awaiting approval: " + draft


def test_awaiting_approval_non_empty_draft_no_errors():
    """A ## Enhancements block whose only bullet is awaiting approval: plus a draft returns no errors."""
    note = _note(enhancements=awaiting_approval_draft_block("initial notes"))
    assert enhancement_errors(note) == []


def test_awaiting_approval_empty_draft_error_names_draft():
    """awaiting approval: with an empty draft returns an error that names the draft."""
    note = _note(enhancements="## Enhancements\n\n- awaiting approval:")
    errs = enhancement_errors(note)
    assert len(errs) == 1
    assert "draft" in errs[0]


def test_nothing_actionable_with_draft_bullet_error():
    """nothing actionable together with that draft bullet returns an error."""
    note = _note(
        enhancements="## Enhancements\n\n- nothing actionable\n- awaiting approval: initial notes"
    )
    errs = enhancement_errors(note)
    assert len(errs) >= 1
    assert "nothing actionable" in errs[-1]


def test_shipped_without_url_error():
    """shipped: without a GitHub URL returns an error."""
    note = _note(enhancements="## Enhancements\n\n- shipped: fixed the login bug")
    errs = enhancement_errors(note)
    assert len(errs) == 1
    assert "URL" in errs[0] or "url" in errs[0]
