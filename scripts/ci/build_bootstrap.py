#!/usr/bin/env python3
"""Rebuild bootstrap.py from bootstrap_parts.

curl still needs one file. The parts are the source of truth. This script
writes the single-file bundle. Do not hand-edit bootstrap.py. ``--check``
exits 1 when the committed bundle bytes differ.
"""
from __future__ import annotations

import sys
from pathlib import Path

MARKER = "# GENERATED-BUNDLE-OK: scripts/ci/build_bootstrap.py\n"
ROOT = Path(__file__).resolve().parents[2]
_HARNESS = ROOT / "harness"
if _HARNESS.is_dir() and str(_HARNESS) not in sys.path:
    sys.path.insert(0, str(_HARNESS))
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from runtime.repo_layout import ensure_import_path, installer_root  # noqa: E402
ensure_import_path(ROOT)

INSTALLER = installer_root(ROOT)
PARTS = INSTALLER / "bootstrap_parts"
TARGET = INSTALLER / "bootstrap.py"


def bundle_text() -> str:
    parts = sorted(PARTS.glob("*.py"))
    if not parts:
        raise SystemExit("bootstrap_parts is empty")
    body = "".join(part.read_text(encoding="utf-8") for part in parts)
    lines = body.splitlines(keepends=True)
    if not lines:
        raise SystemExit("bootstrap parts are empty")
    if any(line.startswith("# GENERATED-BUNDLE-OK") for line in lines[:2]):
        return body
    return lines[0] + MARKER + "".join(lines[1:])


def bundle_bytes() -> bytes:
    return bundle_text().encode("utf-8")


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    payload = bundle_bytes()
    if args == ["--check"]:
        current = TARGET.read_bytes() if TARGET.is_file() else b""
        if current != payload:
            print(
                "bootstrap.py drift: run python3 scripts/ci/build_bootstrap.py",
                file=sys.stderr,
            )
            return 1
        return 0
    if args:
        print(
            "usage: python3 scripts/ci/build_bootstrap.py [--check]",
            file=sys.stderr,
        )
        return 2
    TARGET.write_text(payload.decode("utf-8"), encoding="utf-8")
    print(f"wrote {TARGET.name} {len(payload.splitlines())} lines")
    return 0


if __name__ == "__main__":
    sys.exit(main())
