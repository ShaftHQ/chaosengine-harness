# Backlog Grooming and Direct Filing

Keep the issue backlog verified against code and duplicate-free without extra round trips.

## PR-First Code-Verified Auditing

1. Audit open issues against `origin/main` code and recent merged PRs before scheduling work.
2. Consolidate overlapping issues into one canonical issue with full acceptance criteria; close duplicates citing the canonical `#N` and verified file paths.

## Direct Issue Creation

- Check repository labels (`gh label list`) and native GitHub Issue Types (`Bug`, `Feature` / `Enhancement`, `Task`) before filing so every created issue passes triage with valid metadata on the first write.
- Include observed file paths/line ranges, reproduction command, concrete acceptance criteria, and definition of done.
- Do not mention active closing keywords (`Closes #N`, `Fixes #N`) inside intermediate status issues or comments unless closing is intended.
