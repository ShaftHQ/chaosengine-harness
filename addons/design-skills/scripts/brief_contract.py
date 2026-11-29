#!/usr/bin/env python3
"""Compare a design brief to an artifact dump. NFC only. Stdlib only."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import unicodedata
from pathlib import Path


def payload_hash(texts: list[str], colours: list[str]) -> str:
    raw = json.dumps(
        {"required_hex": colours, "required_texts": texts},
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode()
    return hashlib.sha256(raw).hexdigest()


def _nfc(text: str) -> str:
    return unicodedata.normalize("NFC", text)


def _norm_hex(value: str) -> str:
    text = value.strip().lower()
    if not text.startswith("#"):
        text = "#" + text
    return text


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("brief")
    parser.add_argument("artifact")
    parser.add_argument("--owner-approved", action="store_true")
    args = parser.parse_args(argv)
    brief = json.loads(Path(args.brief).read_text(encoding="utf-8"))
    artifact = json.loads(Path(args.artifact).read_text(encoding="utf-8"))
    texts = [str(item) for item in brief.get("required_texts", [])]
    colours = [_norm_hex(str(item)) for item in brief.get("required_hex", brief.get("required_colours", []))]
    boxes = [_nfc(str(item)) for item in artifact.get("boxes", [])]
    problems: list[str] = []
    warnings: list[str] = []
    for required in texts:
        if _nfc(required) not in boxes:
            problems.append(f"missing required text: {required}")
    fills = artifact.get("fills", [])
    for colour in colours:
        used = [fill for fill in fills if _norm_hex(str(fill.get("hex", ""))) == colour]
        if not used:
            problems.append(f"required hex unused: {colour}")
            continue
        if all(float(fill.get("height", 0)) < 8 for fill in used):
            warnings.append(f"warning: {colour} is only a decorative strip under 8px")
    current = payload_hash(texts, colours)
    approved = str(brief.get("approved_sha256") or "")
    round_no = int(brief.get("round") or 1)
    if round_no > 1 and approved and approved != current and not args.owner_approved:
        problems.append(f"brief changed after round 1 approved_sha256={approved} current_sha256={current}")
    status = "fail" if problems else "pass"
    print(json.dumps({
        "approved_sha256": approved,
        "current_sha256": current,
        "problems": problems,
        "status": status,
        "warnings": warnings,
    }, ensure_ascii=False, sort_keys=True))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
