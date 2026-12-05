"""Session hook invocations and milliseconds."""

from __future__ import annotations

import json
from pathlib import Path


def _counter_path(root: Path) -> Path:
    return Path(root) / ".chaos-engine-state" / "hook-time.jsonl"


def record(root: Path, event: str, elapsed_ms: float) -> int:
    """Append one sample and return the new invocation count."""
    path = _counter_path(root)
    line = json.dumps(
        {"event": event or "unknown", "ms": round(float(elapsed_ms), 3)},
        separators=(",", ":"),
    )
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as handle:
            handle.write(line + "\n")
    except OSError:
        return int(read(root)["invocations"])
    return int(read(root)["invocations"])


def read(root: Path) -> dict[str, object]:
    """Sum the session hook counter. A missing file is zero."""
    path = _counter_path(root)
    total_ms = 0.0
    count = 0
    by_event: dict[str, dict[str, float]] = {}
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError:
        lines = []
    for line in lines:
        try:
            item = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(item, dict):
            continue
        name = str(item.get("event") or "unknown")
        try:
            elapsed = float(item.get("ms") or 0.0)
        except (TypeError, ValueError):
            continue
        total_ms += elapsed
        count += 1
        bucket = by_event.setdefault(name, {"invocations": 0, "milliseconds": 0.0})
        bucket["invocations"] += 1
        bucket["milliseconds"] += elapsed
    return {"invocations": count, "milliseconds": total_ms, "by_event": by_event}
