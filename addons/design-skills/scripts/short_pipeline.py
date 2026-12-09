#!/usr/bin/env python3
"""Brand-kit 1080x1920 Remotion Short pre-validator & V07 contrast auto-tuner (#711)."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

SAFE_ZONE_Y_MIN = 168
SAFE_ZONE_Y_MAX = 1330
WCAG_V07_MIN_RATIO = 7.0
HOOK_PROBES_S = (0.8, 1.5, 1.7)
MAX_BROLL_CLIP_S = 3.0


def _hex_to_rgb(color: str) -> tuple[float, float, float]:
    h = color.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) != 6:
        raise ValueError(f"invalid hex color: {color!r}")
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))  # type: ignore[return-value]


def _relative_luminance(rgb: tuple[float, float, float]) -> float:
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def wcag_contrast(fg_hex: str, bg_rgb: tuple[float, float, float]) -> float:
    l1 = _relative_luminance(_hex_to_rgb(fg_hex))
    l2 = _relative_luminance(bg_rgb)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def autotune_caption_scrim(
    *,
    text_hex: str,
    scrim_hex: str,
    underlay_rgb: tuple[float, float, float],
    min_ratio: float = WCAG_V07_MIN_RATIO,
) -> dict[str, Any]:
    """Increase caption pill-scrim opacity alpha in [0.35, 1.0] until WCAG >= 7.0:1 passes."""
    scrim_rgb = _hex_to_rgb(scrim_hex)
    for step in range(35, 101):
        alpha = step / 100.0
        comp = tuple((1.0 - alpha) * u + alpha * s for u, s in zip(underlay_rgb, scrim_rgb))
        ratio = wcag_contrast(text_hex, comp)  # type: ignore[arg-type]
        if ratio >= min_ratio:
            return {"alpha": round(alpha, 2), "contrast_ratio": round(ratio, 2), "passes": True}
    comp = scrim_rgb
    return {"alpha": 1.0, "contrast_ratio": round(wcag_contrast(text_hex, comp), 2), "passes": False}


def verify_hook_continuity(cues: list[dict[str, Any]], *, safe_y_min: int = SAFE_ZONE_Y_MIN, safe_y_max: int = SAFE_ZONE_Y_MAX) -> list[str]:
    """Verify hook/caption chrome visibility inside 1080x1920 safe zone at 0.8s, 1.5s, 1.7s."""
    errors: list[str] = []
    for probe_t in HOOK_PROBES_S:
        active = [
            c for c in cues
            if float(c.get("start", 0.0)) <= probe_t <= float(c.get("end", 0.0))
            and safe_y_min <= int(c.get("y", safe_y_min)) <= safe_y_max
        ]
        if not active:
            errors.append(f"hook-continuity-gap at t={probe_t}s inside y=[{safe_y_min},{safe_y_max}]")
    return errors


def validate_broll_manifest(manifest: dict[str, Any]) -> list[str]:
    """Enforce <= 3.0s fair-use clip duration cap, visual transform, and commercial/fair-use license ledger."""
    errors: list[str] = []
    clips = manifest.get("clips") or []
    for idx, clip in enumerate(clips, 1):
        dur = float(clip.get("duration_s", clip.get("duration", 0.0)))
        if dur <= 0 or dur > MAX_BROLL_CLIP_S:
            errors.append(f"clip {idx}: duration_s={dur} violates (0, {MAX_BROLL_CLIP_S}]s fair-use cap")
        if not str(clip.get("transform") or "").strip():
            errors.append(f"clip {idx}: missing visual transform (crop/scale/overlay)")
        if not str(clip.get("license") or "").strip():
            errors.append(f"clip {idx}: missing license ledger entry")
    return errors


def prevalidate_short_plan(
    *,
    brand_kit: dict[str, Any],
    cues: list[dict[str, Any]],
    broll_manifest: dict[str, Any] | None = None,
    fps: int = 30,
) -> dict[str, Any]:
    """Run full pre-render validation + V07 scrim tuning and emit Remotion/ffmpeg encode args."""
    fg = str(brand_kit.get("caption_text_hex") or "#FFFFFF")
    scrim = str(brand_kit.get("caption_scrim_hex") or "#090B10")
    tuned: list[dict[str, Any]] = []
    errors: list[str] = []
    for i, c in enumerate(cues, 1):
        underlay = tuple(float(x) for x in c.get("underlay_rgb", (0.7, 0.7, 0.7)))
        res = autotune_caption_scrim(text_hex=fg, scrim_hex=scrim, underlay_rgb=underlay)  # type: ignore[arg-type]
        if not res["passes"]:
            errors.append(f"cue {i}: cannot clear WCAG >= {WCAG_V07_MIN_RATIO}:1 even at alpha=1.0")
        tuned.append({**c, "scrim_alpha": res["alpha"], "contrast_ratio": res["contrast_ratio"]})
    errors.extend(verify_hook_continuity(cues))
    if broll_manifest is not None:
        errors.extend(validate_broll_manifest(broll_manifest))
    return {
        "status": "FAIL" if errors else "PASS",
        "errors": errors,
        "tuned_cues": tuned,
        "ffmpeg_args": ["-r", str(fps), "-g", str(fps), "-pix_fmt", "yuv420p"],
        "safe_zone": {"width": 1080, "height": 1920, "y_min": SAFE_ZONE_Y_MIN, "y_max": SAFE_ZONE_Y_MAX},
    }


def _audit_storyboard(spec: dict[str, Any]) -> list[str]:
    import importlib.util

    path = Path(__file__).resolve().parent / "web_and_media_qc.py"
    mod_spec = importlib.util.spec_from_file_location("web_and_media_qc", path)
    if mod_spec is None or mod_spec.loader is None:
        raise RuntimeError(f"missing {path}")
    mod = importlib.util.module_from_spec(mod_spec)
    mod_spec.loader.exec_module(mod)
    return mod.audit_short_storyboard_spec(spec)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--brand-kit", type=Path, required=False, default=None)
    p.add_argument("--cues", type=Path, required=False, default=None)
    p.add_argument("--broll", type=Path, default=None)
    p.add_argument("--fps", type=int, default=30)
    p.add_argument("--audit-storyboard", type=Path, default=None, help="Run 10-point 1080x1920 short storyboard QC gate")
    a = p.parse_args(argv)
    if a.audit_storyboard is not None:
        spec = json.loads(a.audit_storyboard.read_text(encoding="utf-8"))
        errors = _audit_storyboard(spec)
        res = {"status": "FAIL" if errors else "PASS", "errors": errors}
        print(json.dumps(res, indent=2))
        return 2 if errors else 0
    if a.brand_kit is None or a.cues is None:
        p.error("--brand-kit and --cues are required unless --audit-storyboard is given")
    bk = json.loads(a.brand_kit.read_text(encoding="utf-8"))
    cues = json.loads(a.cues.read_text(encoding="utf-8"))
    broll = json.loads(a.broll.read_text(encoding="utf-8")) if a.broll and a.broll.is_file() else None
    res = prevalidate_short_plan(brand_kit=bk, cues=cues, broll_manifest=broll, fps=a.fps)
    print(json.dumps(res, indent=2))
    return 2 if res["status"] == "FAIL" else 0


if __name__ == "__main__":
    raise SystemExit(main())
