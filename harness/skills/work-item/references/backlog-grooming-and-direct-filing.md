# Backlog Grooming and Direct Filing

Keep the issue backlog verified against code and duplicate-free without extra round trips.

## PR-First Code-Verified Auditing

1. Audit open issues and open PRs against `origin/main` code and recent merged PRs immediately before scheduling or filing work (open PRs share sequential `#N` numbering and lock their linked issues).
2. Consolidate overlapping issues into one canonical issue with full acceptance criteria; close duplicates citing the canonical `#N` and verified file paths.

## Direct Issue Creation

- Check repository labels (`gh label list`) and native GitHub Issue Types (`Bug`, `Feature` / `Enhancement`, `Task`) before filing so every created issue passes triage with valid metadata on the first write.
- Include observed file paths/line ranges, reproduction command, concrete acceptance criteria, and definition of done.
- Do not mention active closing keywords (`Closes #N`, `Fixes #N`) inside intermediate status issues or comments unless closing is intended.

## Mandatory In-Place Issue Body Editing (Never Comments for Specs/Code)

- When enriching, grooming, or refining any non-in-flight issue or Epic, edit the main issue body in place (`gh issue edit <N> --body-file ...`) rather than posting follow-up comments.
- `gh issue view <N>` (without `--comments`) must return the single, complete, unified specification, preserving any existing `## Evidence pack`. Never mutate issues actively linked (`Closes #N`) to an open in-flight PR.

## Self-Contained Zero-Prompt Epic Standard (`< 60,000` chars)

- Embed verified drop-in code/assets (`<details>` blocks), `## Autonomous Implementation Steps`, and `## Deterministic Validation & Acceptance Gates` directly inside the main issue body (splitting large waves into dependency-ordered modular Epics under GitHub's `65,536`-char ceiling rather than truncating code) and apply both right-sidebar `Labels` and `Type` (`Feature` / `Bug` / `Task`). Keep every Epic body self-contained (`< 60,000` chars) so `gh issue view <N>` returns the entire executable contract in one pass.
- Preserve unified-diff empty context lines when embedding `git show`/`git diff` blocks by stripping only `'\n'` (`.strip('\n')`, never whitespace-wide `.rstrip()`), extract fenced ```` ```diff ```` blocks back out to run plain `git apply --check`, and when an open PR is in flight on the target repository, verify `git apply --check` against both `origin/<default_branch>` and `refs/pull/<pr>/head`.
- **Static-only backlog grooming (zero test execution):** During backlog grooming, perform static code, manifest, open-PR, and patch-context inspection only — never provision test virtualenvs or execute `pytest`, `unittest`, or CI test suites while grooming. Record exact verification commands inside `## Deterministic Validation & Acceptance Gates` of each Wave Epic for the delivery PR, track remaining work directly inside the Epic bodies in place, confirm zero active subagents/background tasks remain before closing out, and re-embed any stage-1 standalone bootstrap catalog copies whenever shared path or option modules change.
