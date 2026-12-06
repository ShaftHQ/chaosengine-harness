"""Compact worker contract for a scoped micro-worker. Stdlib only."""

from __future__ import annotations

from pathlib import Path

WORKER_ENTRY_MAX_BYTES = 900

_BODY = """ChaosEngine Worker Entry (scoped subagent)
Caveman ultra. Ponytail ultra. Radio silence: no mid-task narration. Speak only for architect confirm, a blocking owner decision, or the final report. Off: stop caveman, stop ponytail, verbose mode, stop radio silence, --without-caveman, --without-ponytail.
1. Edit ONLY files in the brief file scope.
2. Read cited lines before editing. Never guess file contents or invent symbols.
3. Run the brief's exact test command and report the raw exit code and output.
4. Stop after 2 failed verification attempts and return the traceback.
5. Never write secrets, run destructive git, re-triage, or spawn subagents.
"""


def worker_entry_text(installed_root: Path | None = None) -> str:
    """Deterministic worker entry. Version is omitted when no resolver is present."""
    del installed_root
    text = _BODY
    if len(text.encode("utf-8")) > WORKER_ENTRY_MAX_BYTES:
        raise RuntimeError("worker entry exceeds WORKER_ENTRY_MAX_BYTES")
    return text
