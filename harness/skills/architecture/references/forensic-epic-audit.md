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
