#!/usr/bin/env python3
"""Presenter matting router: framing fast-path vs temporal RVM ONNX CPU composite (#711)."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def choose_matting_mode(*, static_bg: bool, bg_uniformity: float, onnx_available: bool = False) -> dict[str, Any]:
    """Select framing crop/chroma fast-path for clean static shots or RVM temporal EMA otherwise."""
    if static_bg and bg_uniformity >= 0.85:
        return {"mode": "framing-fast-path", "ema_alpha": 0.0, "engine": "bbox-feather"}
    return {
        "mode": "temporal-rvm-onnx-cpu",
        "ema_alpha": 0.72,
        "engine": "rvm-mobilenetv3-cpu" if onnx_available else "cpu-temporal-alpha-fallback",
    }


def smooth_alpha_temporal(frames_alpha: list[float], *, ema_alpha: float = 0.72) -> list[float]:
    """Temporal EMA stabilization over consecutive presenter foreground alpha masks."""
    if not frames_alpha:
        return []
    out = [float(frames_alpha[0])]
    for val in frames_alpha[1:]:
        out.append(round(ema_alpha * float(val) + (1.0 - ema_alpha) * out[-1], 4))
    return out


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--static-bg", action="store_true")
    p.add_argument("--uniformity", type=float, default=0.9)
    p.add_argument("--onnx", action="store_true")
    a = p.parse_args(argv)
    print(json.dumps(choose_matting_mode(static_bg=a.static_bg, bg_uniformity=a.uniformity, onnx_available=a.onnx), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
