# Forensic Epic Audit Playbook

Use before shipping or auditing multi-issue epics and installer/runtime refactors.

## 1. Snapshot-to-Snapshot AST Auditing

- Compare AST signatures (`ast.dump` / `def` inventory) between base and candidate snapshots when consolidating or splitting files so zero functions, branches, or assertions vanish silently.
- Verify sibling entrypoints share parity:
  - `launch.py` and `launch.js` (same `hook-python` user-scope/project pointer chain, Windows Store stub exclusion, managed Python 3.14 discovery).
  - POSIX (`bash`/`python3`) and Windows (`py -3`, `%LOCALAPPDATA%`, `win_hook.py` subprocess handoff).

## 2. Three-Budget Accounting

Track all three repo budgets on every change:
1. `always-loaded-budget.json`: `+0 B` net growth on session-start L1 payload.
2. `agent_guidance_budget.json` (`max_skill_listing_chars`): `+0` unbudgeted core L1 listing characters.
3. `SIZE_CAP` (`check_repo_hygiene.py`): keep `size_slack >= 100 KiB` via test deduplication and modular helpers; never raise caps to mask bloat.

## 3. Mandatory PNG Visual Proof for Terminal & UI Art

Whenever terminal banners, progress bars, decks, or HTML/Remotion UI frames change:
- Render actual PNGs via headless Chromium/Playwright or PTY frame capture and open the rendered PNGs visually to verify alignment, wrapping, contrast (`>= 7.0:1`), and zero clipping or ANSI leak.

## 4. Global User-Scope & Dual-Brand Visual Audit Invariants

- Global user-scope installs must keep the final `reporter.success()` TUI summary visible, register unified `/chaos-engine` across all 8 hosts without `-user` suffix divergence, fall back to `active_user_payload()/tool.py` in `plan_pane.py`, and keep per-workspace mutable state outside consumer repos lacking `.chaos-engine/`.
- Brand/SVG/animation changes must preserve contour fidelity (`IoU >= 0.985`), `@media (prefers-reduced-motion: no-preference)` gating with full-contrast `t=0` steady-state frames, and `>= 4.5:1` AA (`>= 7.0:1` AAA body) sRGB contrast across Light and Dark themes.

## 5. Subagent Anti-Churn & Two-Pass Diff-Size Split Law

- Never hand-golf indentation, variable names, or semicolon-chained lines to squeeze a multi-file diff under a single-ticket character ceiling (`<= 59,000` chars).
- Enforce a strict **Two-Pass Compression Cap**: if structural diff sizing does not fit a single ticket within 2 passes (or 50% of step budget), immediately split into dependency-ordered modular waves (`Wave 1/N .. Wave N/N`) or escalate mid-run with `(Completed & Staged Paths, Exact Blocker, 2 Unblock Options)`.
