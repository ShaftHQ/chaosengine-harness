# Short-Form Vertical Video Production & 10-Point Adversarial QC

Brand-neutral specification for `1080x1920` (`9:16`, `30 fps`) vertical short-form video production and objective storyboard/encode validation via `addons/design-skills/scripts/short_pipeline.py --audit-storyboard <spec.json>`.

## Five-Beat Retention Arc (35s - 50s)

1. **Beat 1 (`0.0s - 2.2s`) — Zero-Delay Hook:** Hold the visual hook `>= 2.0s` (`>= 1.6s` for RTL) with `0` transition flash frames.
2. **Beat 2 (`2.2s - 10.0s`) — Assumption Pivot:** Break the listener's default mental model before detailing implementation.
3. **Beat 3 (`10.0s - 30.0s`) — Mechanism + Midpoint Pattern Interrupt:** Walk the mechanism using distinct infographic/blueprint `card_id` visuals (zero duplicate `card_id` entries across beats).
4. **Beat 4 (`30.0s - 39.5s`) — Takeaway + Sign-Off:** Deliver the crisp takeaway and ASR-normalized closing cue.
5. **Beat 5 — Pre-Look-Away Cut & Outro Bumper:** Trim presenter A-roll `0.25s - 0.8s` before gaze drops (`presenter_trim_sec <= gaze_drop_sec - 0.25`), followed immediately by `<OutroBumper />` (`outro_duration_sec >= 1.5`, `outro_start_sec >= presenter_trim_sec`).

## Vertical 1080x1920 Framing, Typography & Sprites

- **Head Clearance:** Keep presenter `head_top_y >= 120` px on A-roll and `60/40` split-screen frames.
- **Face-Exclusion Zone (`y: 120px - 860px`):** Full-frame `mode == "a-roll"` overlays must stay outside the face zone (allowed bands: `y: 190..310` or `y: 920..1240`).
- **Captions & Bilingual Wrappers:** Progressive karaoke captions occupy `y: 1290px - 1520px`, `x: 60px - 940px`, rendered with a bundled display/pixel `caption_font` (never generic `sans-serif`/`Arial`/`system-ui` fallbacks). Wrap embedded Latin tokens inside RTL cues in `<span dir="ltr">...</span>`.
- **B-Roll Bottom HUD Clearance:** Gameplay/screen B-roll with `has_bottom_hud == True` requires `scale >= 1.25` or bottom crop so native UI clears the caption band.
- **Companion Sprites:** Maximum `2` A-roll sprite pop-ins, all placed outside `y: 120..860`.

## Vocal-Pocket Audio Mix & Encode Budget

- **Audio Loudness & EQ:** Vocal isolation (`DeepFilterNet` / `Demucs`) -> `-15.0 <= voice_lufs <= -13.0` (`voice_tp_db <= -1.0`), `bgm_lufs <= -24.0` (`voice_lufs - bgm_lufs >= 10.0`), and `bgm_vocal_pocket_eq_db <= -3.5` across `1.5 - 3.5 kHz`.
- **Delivery Encode:** H.264 `yuv420p`, `30 fps`, `18 <= crf <= 21`, `estimated_mb_per_sec <= 1.2`.
