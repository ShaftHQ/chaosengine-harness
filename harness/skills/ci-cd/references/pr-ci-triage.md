# Full-Scope Multi-Job PR CI Triage & Shard Isolation

Load whenever any PR CI run has red jobs. Diagnose every failing job together in one pass before editing product code—never play whack-a-mole one red check at a time.

## 1. Full-Scope Diagnostic Pass

1. **List every check and job status** across workflows (`gh pr checks <PR>`, `gh run view <id> --log-failed`). Wait or inspect all completed failures before patching.
2. **Cluster failures by root cause:** map N red lines/jobs to distinct root-cause clusters, each with **one proving reproduction test**.
3. **Separate failure classes before editing:**

| Class | Signature | Fix Strategy |
| --- | --- | --- |
| Product / regression bug | Reproduces in single-file pytest/unit run | Fix root cause + add targeted table-driven regression |
| Shard global-state / `sys.modules` leak | Passes solo, fails after another file in same shard | Isolate `sys.modules`, `cwd`, `os.environ`, or temp dirs |
| Repo budget / hygiene / doc drift | Size cap, listing chars, generated index/map stale | Regenerate artifacts / reclaim bloat cleanly |
| Workflow / runner / cache flake | Network fetch timeout, OS shell quoting, runner tool missing | Fix workflow/action quoting or dependency pin |

## 2. Shard Isolation Checks

- Verify new tests clean up mutated `os.environ`, `sys.modules` entries, `cwd`, and working-tree files in `try/finally` or `monkeypatch` / `TemporaryDirectory`.
- Reproduce multi-file shard failures with the exact shard runner before pushing fixes (`scripts/ci/run_test_shard.py` or CI matrix command).
- Check repo-wide budgets (`undefined-names`, hygiene, generated inventories, doc links) locally in one pre-push gate script before pushing.
