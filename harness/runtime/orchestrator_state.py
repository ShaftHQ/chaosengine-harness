"""Live orchestrator status outside the transcript (#576)."""

from __future__ import annotations

import json
from pathlib import Path


def _path(root: Path) -> Path:
    return Path(root) / ".chaos-engine-state" / "orchestrator.json"


def save(
    root: Path,
    *,
    pull_requests: list[int],
    shas: list[str],
    open_slices: list[str],
    review1: list[str] | None = None,
    ci: list[str] | None = None,
    ci_analyst: list[str] | None = None,
) -> dict[str, list]:
    payload = {
        "pull_requests": [int(number) for number in pull_requests],
        "shas": [str(sha) for sha in shas],
        "open_slices": [str(name) for name in open_slices],
        "review1": [str(r) for r in (review1 or [])],
        "ci": [str(c) for c in (ci or [])],
        "ci_analyst": [str(a) for a in (ci_analyst or [])],
    }
    path = _path(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return payload


def load(root: Path) -> dict[str, list]:
    path = _path(root)
    if not path.is_file():
        return {"pull_requests": [], "shas": [], "open_slices": [], "review1": [], "ci": [], "ci_analyst": []}
    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError("orchestrator state must be an object")
    return {
        "pull_requests": [int(number) for number in raw.get("pull_requests") or []],
        "shas": [str(sha) for sha in raw.get("shas") or []],
        "open_slices": [str(name) for name in raw.get("open_slices") or []],
        "review1": [str(r) for r in raw.get("review1") or []],
        "ci": [str(c) for c in raw.get("ci") or []],
        "ci_analyst": [str(a) for a in raw.get("ci_analyst") or []],
    }
