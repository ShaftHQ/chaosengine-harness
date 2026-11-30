# Lessons 2026-11-30

Full record for the learning session after the mempalace repair delivery. The chat note is not this record.

## What happened

Pull request 457 merged as `c004ac1b8bf3ba39bd752b22bfd57f5f402eae18`. Issue 451 is in the merged state. Repair of the mempalace component now calls the project config writer that doctor already named. After a successful write, doctor no longer flags `mempalace-config`.

The text printer was not part of that change. `install_parts/08.py` `_emit_result`, when `command == repair` and JSON mode is off, prints:

`ChaosEngine repair: <status> component=<component> action=<action>`

It then returns 0. A payload `reason` is not printed. Repair statuses in the installer include `repaired`, `skipped`, and `blocked`. JSON mode returns the payload, including `reason` when the writer set one.

Both reviews of head `68c2326` called this a residual. They did not fail the config-write acceptance. No open issue covered the text exit until issue 458.

## Why it happened

Issue 451's acceptance was that the suggested repair rewrites the doctor-named config. The change put `reason` on the machine-readable payload when the write is skipped. The human-readable printer already returned 0 for every repair result, including `blocked`, and that path was left as it was. A caller that checks the exit code still treats a skipped or blocked repair as success, and a reader of the text line never sees `reason`.

## Dedupe

Each candidate was abstracted, generalized, and compared with `main` and with open and already-merged issues.

| Candidate | Verdict | Evidence |
|---|---|---|
| A gate that reads a receipt cannot be satisfied by writing that receipt in the same command | already-have | `references/delegation.md` already says to record the receipt before invoking the writer. The denial is that rule holding. |
| A quota probe that greps an accumulated log treats an old failure as the current target | reject | No harness probe owns that behavior. It was an operator shell over one log. |
| A fresh linked worktree has no installed overlay | already-have | Issue 258 is already merged. `materialize()` already copies the overlay. Not running it is not a new rule. |
| Text-mode repair exits 0 and omits payload `reason` | improve-existing | The printer is `install_parts/08.py` `_emit_result`. Issue 451 is already merged and did not change this branch. No earlier open issue stated this exit rule. Filed as issue 458. |

## Rule

A repair result whose status is `skipped` or `blocked` prints `reason` when the payload has one, and that path exits non-zero. A `repaired` result still exits 0 and does not require a reason. One test invokes the text printer, not only the payload dict.

This applies to every repair component, not only mempalace. The same status values already exist on the shared repair result.

## Outcome changed

Text-mode repair would show the skip or block reason and exit non-zero, so a skipped promised write would not look like success to a reader or to a caller that checks the exit code. That is the defect this session left in place. Issue 458 tracks the printer change. This pull request is the lesson record. It does not change `install_parts/08.py`. Issue 458 stays the open tracker.

## Acceptance for issue 458

- A repair result whose status is `skipped` or `blocked` prints `reason` when the payload has one.
- That path exits non-zero.
- A `repaired` result still exits 0 and does not require a reason.
- One test invokes the text printer, not only the payload dict.

## Continue, stop, start

Continue: one free writer at the highest available effort, two sequential reviews on a public contract, and a merge only after the required check is green.

Stop: treating a text-mode exit 0 as proof that a skipped or blocked repair succeeded.

Start: print `reason` and exit non-zero for `skipped` and `blocked` repair results, with a test on the text printer.

## Proof

- Merged delivery: https://github.com/ShaftHQ/chaosengine-harness/pull/457
- Merge commit: `c004ac1b8bf3ba39bd752b22bfd57f5f402eae18`
- Closed issue: https://github.com/ShaftHQ/chaosengine-harness/issues/451
- Surviving rule: https://github.com/ShaftHQ/chaosengine-harness/issues/458
- Printer: `install_parts/08.py` `_emit_result` for `command == repair`
- Config write that landed in the same delivery: `install_parts/05.py` mempalace repair calls `ensure_mempalace_project_config` and sets payload `reason` when the write is skipped

retrieve: exempt(harness)
