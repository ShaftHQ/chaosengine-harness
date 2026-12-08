# Iteration Diff & Implementation Gap Analysis

Load when comparing the current branch, RC, or release against its base ref/tag to audit scope, bloat, partial implementations, and optimization headroom before calling Done.

## 1. Measure the Diff Envelope First

Run objective diff metrics against the base ref before judging quality:

```bash
git diff --stat <base>..HEAD
git diff --numstat <base>..HEAD
```

Track five signals:

| Metric | Healthy Signal | Red Flag |
| --- | --- | --- |
| Files changed vs scope | Tight to stated epics | Drive-by edits in unrelated modules |
| `+lines / -lines` (add:delete ratio) | Refactoring & deletion alongside features | > 3:1 additive growth on existing subsystems |
| Test-byte share | Concise table-driven cases in existing files | Many small single-case boilerplate test files |
| Artifact / bundle budgets | Net-negative or within headroom | Growing serialized outputs or startup size |
| New dependencies / scripts | Reuses stdlib and existing helpers | Duplicated utilities across sibling modules |

## 2. Verify Claimed Waves Against Live Code

For every ticket, wave, or checklist item:
1. **Symbol & caller proof:** confirm every added function/flag is reachable from real entrypoints, not dead code.
2. **Sibling entrypoint scan:** if one hook, CLI subcommand, or OS wrapper changed, check every sibling adapter (Unix/Windows/macOS, interactive/headless, CI/local).
3. **Boundary & error paths:** check empty/missing env, unset `HOME`/`PATH`, symlinked roots, invalid partitions, and permission errors.
4. **Partial-fix detection:** flag `TODO` stubs, un-wired flags, silently swallowed exceptions, or fallback branches that mask broken primary logic.
5. **Refactor before append:** merge duplicated validation/normalization helpers and remove obsolete flags or dead modules rather than layering compatibility shims forever.
6. **Carbon AST & sync pre-done checks:** confirm zero unencoded `.read_text()`/`.write_text()` calls, zero raw Windows `os.kill(pid, 0)` (use `proc_utils`), zero `TEMP="."` or hardcoded `"/tmp"` fallbacks, `harness-index.json` synced with all L1 + L2 `references/*.md` cards, Business KB (`wiki/*.md`) + `traceability-matrix.md` synced when domain logic changes, and `docs/source-inventory.md` + `bootstrap.py` regenerated.

## 3. Output Format

Produce a concise gap report before sign-off:
- **Verified delivered:** requirement -> `file:line` + observed check output.
- **Gaps / partial implementations:** exact file, reproduction, severity.
- **Optimization / pruning wins:** bytes/lines reclaimed, consolidated helpers, latency reductions.
