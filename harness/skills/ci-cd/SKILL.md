---
name: ci-cd
description: >-
  Use when PR merge waits are long or CI/CD is being designed, audited, or sped
  up.
license: MIT
---

# CI/CD tiers and PR merge time

Fix the loop first, then the slowest leg. Commands: [references/ci-cd-playbook.md](references/ci-cd-playbook.md).

## Decide

| Question | Move |
| --- | --- |
| Gate p90 >10m or open-to-merge median >15m | Measure; move slowest leg off PR tier |
| Leg >5m, no PR-only regression in ~20–30 runs, main runs it | Push-to-main or nightly |
| Quality layer looks unused | Keep unless repeated evidence of waste |
| Post-merge leg red | Roll forward. One tracker. Never auto-revert |
| Release publishes | Hard gate before publish. `continue-on-error` only after |
| Privileged workflow | `pull_request_target` / `workflow_run` never check out PR code |

## Tiers

| Tier | Runs | Rule |
| --- | --- | --- |
| PR | path-filtered build, unit, lint, required governance | only what must block |
| Push to main | same filters, never cancelled, plus slow OS/E2E | tracker on red, auto-close on green |
| Nightly | full cross-OS, live, security, EAP | tracker, no `Closes` |
| Release | full verify | never weakened |

## Iron rules

- Measure before moving. Report p50, p90, max, open-to-merge median.
- Tests/static/coverage/review may move, not drop. Moved layer keeps ≥ coverage.
- New gate done only after one real pass and one real fail.
- Do not move/loosen a gate until that step's log names it; missing log ≠ evidence.
- Cheap local checks before every push. Plain-`unittest` contract tests stay stdlib-only.
- Skill or reference edit: pre-push and Offline step `Skill-doc contract` (`overlay_pre_push.py --skill-doc`). One owner for a full command; other skills keep a pointer.
- After a reference topic-split (#600): Harness green before first push, or the documented workflow-pin suite. Command: `python -m pytest -q -p no:cacheprovider -n auto tests`. Record that command and its exit code. Installer-contract green does not waive Harness. Do not restart `watch_pr_checks.py` while a known mass-fail on that tip is open. Offline hosts: `blocking: unverifiable` plus the missing command.
- One PR at a time. Babysit to merged. Read `mergeQueueEntry`, not a null `autoMergeRequest`.
- PR wait: event-wake (`watch_pr_checks.py --wake-file`), else `--adaptive`, else `--interval` ≥15s. A model turn must not poll CI.
- Required checks: concurrency group `github.run_id`, `cancel-in-progress: false`.
- Empty-step cancelled `installer-contract` is runner reclaim: rerun once; second empty cancel is a runner problem.
- Pin actions to full commit SHA. Floor: `permissions: contents: read`.
- Checked action docs: https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax.md, https://docs.github.com/en/actions/reference/security/secure-use.md, https://docs.github.com/en/actions/tutorials/store-and-share-data.md, https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/run-job-variations.md, and https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/find-and-customize-actions.md.

## Report

Before/after p50/p90 gate time, open-to-merge median, PRs merged, admin changes left for the owner.
