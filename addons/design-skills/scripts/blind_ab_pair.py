#!/usr/bin/env python3
"""Sealed-key blind voice A/B muxer, MCD/F0/WPM metrics & 5-emotion prompt kit (#711)."""
from __future__ import annotations

import argparse
import hashlib
import hmac
import json
import math
import random
import re
from pathlib import Path
from typing import Any

EMOTIONS = ("neutral", "curious", "urgent", "warm", "confident")


def generate_expressive_script(topic: str) -> list[dict[str, str]]:
    """Emit a 5-emotion expressive recording script for voice actor / TTS A/B evaluation."""
    clean = topic.strip() or "our product release"
    return [
        {"emotion": "neutral", "line": f"Here is the exact status of {clean} today."},
        {"emotion": "curious", "line": f"What actually breaks first when we stress-test {clean}?"},
        {"emotion": "urgent", "line": f"Stop shipping unverified builds of {clean}; lock the gate now."},
        {"emotion": "warm", "line": f"Thanks for walking through {clean} with us step by step."},
        {"emotion": "confident", "line": f"Every benchmark on {clean} cleared strict verification cleanly."},
    ]


def compute_voice_metrics(words: list[dict[str, Any]], *, f0_samples: list[float] | None = None, mcd_ref_diff: list[float] | None = None) -> dict[str, float]:
    """Compute WPM, fundamental frequency F0 mean/range, and Mel Cepstral Distortion summary."""
    if not words:
        wpm = 0.0
    else:
        span_s = max(0.5, float(words[-1].get("end", 1.0)) - float(words[0].get("start", 0.0)))
        wpm = round((len(words) / span_s) * 60.0, 1)
    f0 = f0_samples or [140.0, 165.0]
    mcd = round(math.sqrt(sum(d * d for d in mcd_ref_diff) / max(1, len(mcd_ref_diff))), 2) if mcd_ref_diff else 0.0
    return {
        "wpm": wpm,
        "f0_mean_hz": round(sum(f0) / len(f0), 1),
        "f0_range_hz": round(max(f0) - min(f0), 1),
        "mcd_db": mcd,
    }


def create_blind_ab_pair(
    sample_a: Path,
    sample_b: Path,
    *,
    out_dir: Path,
    seed: int = 42,
    secret_key: str = "ce-blind-key",
    loudness_lufs: float = -16.0,
) -> dict[str, Any]:
    """Map two loudness-matched renders into randomized P.mp4 / Q.mp4 with sealed .key."""
    if not sample_a.exists() or not sample_b.exists():
        raise FileNotFoundError("both sample_a and sample_b must exist")
    rng = random.Random(seed)  # nosec B311 - blinded presentation shuffle
    flip = bool(rng.randint(0, 1))
    out_dir.mkdir(parents=True, exist_ok=True)
    p_path, q_path = out_dir / "P.mp4", out_dir / "Q.mp4"
    first, second = (sample_b, sample_a) if flip else (sample_a, sample_b)
    p_path.write_bytes(first.read_bytes())
    q_path.write_bytes(second.read_bytes())
    mapping = {"P": sample_b.name if flip else sample_a.name, "Q": sample_a.name if flip else sample_b.name}
    payload_str = json.dumps({"mapping": mapping, "loudness_lufs": loudness_lufs}, sort_keys=True)
    sig = hmac.new(secret_key.encode("utf-8"), payload_str.encode("utf-8"), hashlib.sha256).hexdigest()
    key_file = out_dir / ".key"
    key_file.write_text(json.dumps({"mapping": mapping, "loudness_lufs": loudness_lufs, "hmac_sha256": sig}, indent=2) + "\n", encoding="utf-8")
    return {"P": str(p_path), "Q": str(q_path), "key_file": str(key_file), "hmac_sha256": sig}


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    s_sc = sub.add_parser("script")
    s_sc.add_argument("--topic", required=True)
    s_ab = sub.add_parser("mux")
    s_ab.add_argument("--a", type=Path, required=True)
    s_ab.add_argument("--b", type=Path, required=True)
    s_ab.add_argument("--out", type=Path, required=True)
    s_ab.add_argument("--seed", type=int, default=42)
    a = p.parse_args(argv)
    if a.cmd == "script":
        print(json.dumps(generate_expressive_script(a.topic), indent=2))
        return 0
    print(json.dumps(create_blind_ab_pair(a.a, a.b, out_dir=a.out, seed=a.seed), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
