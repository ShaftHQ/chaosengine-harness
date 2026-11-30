"""Dry-run preview of installer mutations: create, merge with backup path, skip.

Prints the diff before any file is written. Marker-only merge is supported.
"""

from __future__ import annotations

from pathlib import Path


class DiffLine:
    """One planned mutation line: action, path, and optional backup."""

    def __init__(self, action: str, path: str, *, backup: str | None = None) -> None:
        self.action = action
        self.path = path
        self.backup = backup

    def __str__(self) -> str:
        if self.action == "merge" and self.backup:
            return f"merge {self.path} (backup {self.backup})"
        if self.action == "skip":
            return f"skip  {self.path}"
        return f"create {self.path}"

    def __repr__(self) -> str:  # pragma: no cover - debugging
        return f"DiffLine({self.action!r}, {self.path!r}, backup={self.backup!r})"


def diff_line(action: str, path: str | Path, *, backup: str | Path | None = None) -> DiffLine:
    """Build one dry-run diff line."""
    return DiffLine(action=str(action), path=str(path), backup=str(backup) if backup is not None else None)


def preview_diff(
    lines: list[DiffLine],
    *,
    dry_run: bool = True,
) -> str:
    """Render the dry-run diff. Empty when nothing changes."""
    if not dry_run:
        return ""
    if not lines:
        return "No changes: overlay already matches source.\n"
    out = ["Dry-run: no files will be written.\n", "Planned mutations:"]
    for line in lines:
        out.append(f"  {line}")
    out.append("")
    return "\n".join(out) + "\n"


def marker_merge_line(path: str | Path, marker_start: str, marker_end: str) -> DiffLine:
    """A marker-only merge: only the CHAOSENGINE marker region is merged."""
    return diff_line("merge", path, backup=f"{path}.backup")
