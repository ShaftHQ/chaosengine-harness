---
name: ci-cd
description: >-
  Use when PR merge waits are long or CI/CD is being designed, audited, or sped
  up.
license: MIT
---

# CI/CD tiers and PR merge time

Fix the loop first, then the slowest leg. Commands and diagnostics: [references/ci-cd-playbook.md](references/ci-cd-playbook.md).

## Decide

| Question | Move |
| --- | --- |
| Gate p90 is over 10 minutes, or open-to-merge median is over 15 minutes | Measure, then move the slowest leg off the PR tier |
| A leg is over 5 minutes, caught no PR-only regression in its last ~20–30 runs, and main runs it | Move it to push-to-main or nightly |
| A quality layer looks unused | Keep it unless repeated evidence shows it is utter waste |
| A post-merge leg is red | Roll forward. One tracker issue. Never auto-revert |
| A release workflow publishes | Hard gate before publish. `continue-on-error` only after publish |
| A workflow is privileged | `pull_request_target` and `workflow_run` never check out PR code |

## Tiers

| Tier | Runs | Rule |
| --- | --- | --- |
| PR (blocking) | path-filtered affected-module build, unit tests, lint, required governance | only what must block |
| Push to main | the same path filters, never cancelled, plus slow OS and E2E legs | one tracker issue on red, auto-close on green |
| Nightly | full cross-OS, live suites, security scans, EAP verifiers | tracker issue, no `Closes` keyword |
| Release | full verify, always | never weakened |

## Iron rules

- Measure before moving a leg. Report p50, p90, max, and the open-to-merge median.
- Tests, static analysis, coverage, and review may move. They are not removed. A moved layer keeps equal or better coverage.
- A new gate is done only after one real pass and one real fail.
- Do not move or loosen a gate until the failed step's log explicitly names that gate; a missing log is never evidence for a different gate.
- Run cheap local checks before every push. Plain-`unittest` contract tests stay stdlib-only.
- After a reference topic-split (#600): Harness suite green before first push; record the pytest command and exit code. Installer-contract green does not waive Harness. Do not restart `watch_pr_checks.py` while a known mass-fail on that tip is open.
- One PR at a time. Babysit to merged. Read `mergeQueueEntry`, not a null `autoMergeRequest`.
- PR wait: event-wake (`watch_pr_checks.py --wake-file`), else `--adaptive`, else `--interval` ≥15s. No model-turn CI polls.
- Required checks use concurrency group `github.run_id` with `cancel-in-progress: false`.
- Empty-step cancelled `installer-contract` is a runner reclaim: rerun once; a second empty cancel is a runner problem.
- Pin actions to a full commit SHA. Floor: `permissions: contents: read`.
- Action docs: workflow-syntax, secure-use, store-and-share-data, run-job-variations, find-and-customize-actions under `docs.github.com/en/actions`.

## Report

Before and after p50/p90 gate time, the open-to-merge median, the PRs merged, and the admin changes left for the owner.
