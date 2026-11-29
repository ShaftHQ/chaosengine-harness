"""Parallel streams of one delivery wave share one pull request."""

from __future__ import annotations

import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SENTENCE = (
    "Parallel writers share one pull request. "
    "A separate pull request per stream falls behind the base and conflicts with the others."
)
PUSH_RULE = (
    "the writer pushes only its own stream branch, with explicit paths; never "
    "`git add -A`, `git commit -a`, or the pull-request branch; **no force-push**"
)
ORCHESTRATOR = (
    "The orchestrator merges stream branches and is the only one who "
    "pushes the pull-request branch."
).replace("\n", "")


def test_parallel_writers_share_one_pull_request() -> None:
    streams_path = ROOT / "references" / "parallel-streams.md"
    text = streams_path.read_text(encoding="utf-8")
    flat = re.sub(r"\s+", " ", text)
    assert text.count(SENTENCE) == 1
    assert flat.count(PUSH_RULE) == 1
    paragraph = flat[flat.index(PUSH_RULE) : flat.index(SENTENCE) + len(SENTENCE)]
    assert ORCHESTRATOR in paragraph
    for path in ROOT.rglob("*.md"):
        if path == streams_path or ".git" in path.parts:
            continue
        assert SENTENCE not in path.read_text(encoding="utf-8"), path
