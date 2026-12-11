---
name: video-restoration-upscaling
description: Use when footage needs denoising, deflicker, stabilization, or upscaling, and to decide when re-capturing is the better fix.
---

# D19 Video restoration and upscaling

## Use when

Footage is noisy, flickering, shaky, interlaced, banded, or below the
delivery resolution. Screen recordings are re-captured natively at the
delivery size instead of being upscaled.

## Decision tree

1. Can the source be re-captured at full resolution? Re-capture (D11).
2. Is it noise, flicker, banding, or shake? Use FFmpeg filters:
   `hqdn3d` or `nlmeans` (noise), `deflicker`, `deband`, `bwdif`
   (deinterlace), `vidstabdetect` plus `vidstabtransform` (shake).
3. Is it camera or archival footage below delivery size? Upscale with
   Real-ESRGAN (ncnn Vulkan build) on a GPU machine, with owner approval
   recorded in the manifest.
4. No GPU available: deliver at the native size or re-shoot.

## Rules

- Never upscale text, code, or UI; models invent glyphs. Rejected frames are
  re-captured.
- Restore before grading (D14) and before the edit render.
- Keep the original next to the restored file; restoration is reversible.
- Judge with metrics and crops, not only by eye.

## Workflow

1. Pick a reference: for upscaling, downscale a high-quality clip, restore it,
   and compare with the original (the downscale-then-restore protocol).
2. Tune filters on a 5-second sample; then process the clip.
3. Export side-by-side crops at 100% for the PR.

## Verify

- `design_qc.py ssim restored.mp4 reference.mp4` passes (0.95 or more).
- `design_qc.py vmaf restored.mp4 reference.mp4` passes (90 or more) when
  ffmpeg has libvmaf; otherwise it reports skipped and the PR says so.
- Temporal flicker is not worse than the source (frame luma standard
  deviation from `signalstats`).
- Crops show no hallucinated text or edges.

## Sources

Real-ESRGAN (BSD-3-Clause) and Real-ESRGAN-ncnn-vulkan (MIT); Netflix VMAF
(BSD-2-Clause-Patent); FFmpeg video filter documentation.

## Perceived HD Talking-Head Restoration & Violet-Safe Chroma Keying (`presenter_matte.py`)

- **Perceived HD Portrait Chain (`hd_portrait_restore_filterchain`):** On washed-out mobile/webcam presenter A-roll, apply `Lanczos` `1080x1920` scaling -> light luma/chroma pre-denoise (`hqdn3d=1.0:1.8:2.0:2.5`) -> `33^3` portrait HaldCLUT (dehazed blacks, creamy `>0.72` highlight roll-off, natural skin warmth) -> contrast-adaptive sharpening (`cas=0.45`) -> `deband` -> `1.5%` temporal micro-grain (`noise=alls=3:allf=t+u`).
- **Halo-Free Foreground Color Decontamination (`decontaminate_foreground_halo_rgb`):** Pair Guided-Filter alpha refinement (`r=4, eps=1e-3`) with `7px` semi-transparent edge color decontamination (`F = clamp((I - (1-a)*B)/max(a, 0.15))`) and subtle background rim light-wrap to erase gray room-wall hair/shoulder halos.
- **Violet-Safe `#FF00FF` Sprite Chroma Keying (`chroma_key_rgba_grid`):** Key pure high-luminance `#FF00FF` (`R>202, B>202, G<75, |R-B|<44, min(R,B)-G>135`) and restrict alpha/color despill strictly to the `2px` outer boundary touching the background so interior purple, violet, and indigo art stays `100%` opaque.
- **Commercial-Safe SPDX Firewall (`addons/artcraft-suite`):** Never invoke `CodeFormer`, `GFPGAN`, `BRIA RMBG`, `LBM_relighting`, `RelightVid`, `UniRelight`, `RobustVideoMatting`, `IC-Light FLUX.1-dev`, or `YOLO`; validate stacks via `video_restore_relight.py audit-licenses` (preferring `OIDN`, `BEN2`/`BiRefNet` + `ViTMatte`, `Real-ESRGAN -dn 0.35` without `--face_enhance`, `Marigold` + `IC-Light` quotient relighting, and `libplacebo` CAS).

## ArtCraft-Core + Remotion-UI Hybrid Pipeline, Private-Git Asset Lifecycle & Closed-Hole Glow Chroma Keying

1. **ArtCraft-Core (`*-cli` Rust `wgpu`) + Browser-DOM UI (`Remotion`) Split & Fail-Fast Preflight:** Execute linear optical stages in headless pure-Rust Creator Pro CLIs (`filmcraft-cli probe`, `lightcraft-cli render` 32-bit float Rec.2020/OkLCh HaldCLUT, `photocraft-cli batch` using verified `commands --json` entries such as `layer.removeBackground` and `layer.matting.colorDecontaminate` under `"command"` with `--headless --automation-read-root <dir> --automation-write-root <dir>`, and `effectcraft-cli --gpu render --format webm --channels rgba` using `.ecproj` light-rig commands like `comp.new`, `file.import` `sequence: true`, `layer.setSwitch` `"threeD": true`, `layer.newLight` or a real `essential.exportTemplate` archive containing `manifest.json`—never raw JSON as `.ectemplate`), run `BEN2` / `BiRefNet + ViTMatte-Small` hair-strand matting in the commercial-safe Python/ONNX worker (`photocraft-cli` does not run `BEN2+ViTMatte`), and feed the mastered RGBA presenter plate plus `-14.0 LUFS` continuous audio bus into Chromium/React (`npx remotion render`) strictly for HarfBuzz mixed-script RTL + single-span `<bdi>` UI overlays. Fail fast (`rc=2`) when required `*-cli` binaries are missing rather than silently degrading to 8-bit `ffmpeg` filters unless `--fallback-ffmpeg` is passed.
2. **Private-Git-First / Zero-Cloud-Archive Lifecycle:** Keep shared cloud folders strictly for raw camera/script inputs and final rendered deliverables (`*.mp4`, QC contact sheet, publish metadata). Version reusable skills, LUTs, Remotion templates, and per-episode config/sprite/SFX packs inside a private Git repository (`episodes/<slug>/`), keep OAuth `client_secret.json` and refresh tokens strictly local (`~/.config/`, `0600`, `.gitignore`-enforced), and expose an idempotent `purge-packages` routine (`PATCH /drive/v3/files/<id> {"trashed": true}`) to sweep legacy `.zip` / `.superseded` bundles from cloud folders.
3. **Closed-Hole + Proportional Glow-Unmixing `#FF00FF` Chroma Keying & Studio Logo Firewall:** Key pure `#FF00FF` globally (`R>196, B>196, G<82, |R-B|<48, min(R,B)-G>125`) so enclosed interior loops clear completely, unmix warm-crimson and cyan outer light halos proportionally against `#FF00FF`, apply `3px` boundary despill, block unmentioned developer/publisher `PD-textlogo` wordmarks unless spoken aloud in that beat, and encode identical-channel synthesized `48 kHz` WAV stingers as 1-channel mono PCM alongside `-vn` audio-only BGM stems.
