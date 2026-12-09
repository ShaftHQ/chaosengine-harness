---
name: ci-cd
description: >-
  Use when PR merge waits are long or CI/CD is being designed, audited, or sped
  up.
license: MIT
---

# CI/CD tiers and PR merge time

Fix the loop first, then the slowest leg. [Playbook](references/ci-cd-playbook.md); [GHA workflows](references/github-actions-workflows.md); [PR triage](references/pr-ci-triage.md); [CI quotas](../verification-loop/references/ci-triage-and-runner-quotas.md); [deps](references/release-and-dependency-hygiene.md); [flags & migrations](references/feature-flags-and-migrations.md).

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
- Do not move/loosen a gate until that step's log names it; missing log != evidence.
- Cheap local checks before every push.
- Skill/ref edit: pre-push + `overlay_pre_push.py --skill-doc`. One command owner; other skills link.
- Topic split (#600): `python -m pytest -q -p no:cacheprovider -n auto tests` or workflow-pin suite before push (record command + exit code). Installer-contract green never waives Harness; skip `watch_pr_checks.py` during open mass-fail; offline hosts note `blocking: unverifiable` + command.
- One PR at a time. Babysit to merged. Read `mergeQueueEntry`, not a null `autoMergeRequest`.
- PR wait: event-wake (`watch_pr_checks.py --wake-file`), else `--adaptive`, else `--interval` ≥15s. A model turn must not poll CI.
- Required checks: concurrency group `github.run_id`, `cancel-in-progress: false`.
- Empty-step cancelled `installer-contract` is runner reclaim: rerun once; second empty cancel is a runner problem.
- Pin actions to full commit SHA. Floor: `permissions: contents: read`.
- Checked action docs: https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax.md, https://docs.github.com/en/actions/reference/security/secure-use.md, https://docs.github.com/en/actions/tutorials/store-and-share-data.md, https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/run-job-variations.md, and https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/find-and-customize-actions.md.

## Report

Before/after p50/p90 wait, open-to-merge median, PRs merged, admin items.
