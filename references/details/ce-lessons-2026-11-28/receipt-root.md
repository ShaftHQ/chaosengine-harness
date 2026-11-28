# Receipt root, 2026-11-28

Source: the session that merged https://github.com/ShaftHQ/chaosengine-harness/pull/404 as `40ce217`. Tracked by https://github.com/ShaftHQ/chaosengine-harness/issues/411 and https://github.com/ShaftHQ/chaosengine-harness/pull/412. The earlier note in this directory stays as it was.

## What happened

Parallel free writers landed the open harness issues in one pull request. Two sequential reviews ran. The required check failed once because a hand-written route row named a specialist inside the always-loaded skill. After that row left the generated table and the contract moved to an origin-only reference, the required check and the installer-contract cells passed, and the pull request merged.

While those writers ran, `delegation_gate.py record` without `--root` wrote the receipt into the writer worktree the shell had entered. The parent tree kept its previous receipt.

## Why

`record` defaults `--root` to the process cwd. `project_root` then selects the nearest tree that contains `skills/chaos-engine/SKILL.md`. A writer worktree matches. The published command in `references/delegation.md`, `guides/local-agency.md`, and `skills/local-agency/SKILL.md` omitted `--root`, so the next copy of that command repeats the miss.

## Continue

- Keep one doing item, file-disjoint writers, and two sequential reviews on a public contract.
- Treat a free writer that exits without the named files as a failed acceptance check and switch free models. The stall rule already lives in [delegation](../../delegation.md).
- Regenerate `docs/agents/reference.md` when `install.py` command anchors move. [docs-follow-change](../../docs-follow-change.md) already says to.
- Rerun one Maven Central 429. [ci-status-economy](../../ci-status-economy.md) already calls a single flake that a rerun clears noise.

## Stop

- Do not hand-edit the marked route table in `skills/chaos-engine/SKILL.md`. `runtime/harness_index.py` emits it.
- Do not copy a record command that omits `--root`.
- Do not replace `learn-retrospective.md` in this directory. Do not start another learning session from this lessons pull request.

## Start

- Pass `--root <worktree>` for the tree that will be edited. Omitting `--root` writes the receipt for the process cwd. Owned by [delegation](../../delegation.md). Issue: https://github.com/ShaftHQ/chaosengine-harness/issues/411.

## Outcome changed

A later session that copies the published record command names the worktree. A `cd` into a writer worktree no longer leaves the parent receipt on the previous rung.

## Already shipped in pull request 404

| Lesson | Owner |
| --- | --- |
| Brief writes are exempt from `rung=direct`; a `..` segment still is not a brief | `hooks/delegation_gate.py` |
| Fresh and upgraded plugin sources use `plugins/<name>` | `runtime/hosts.py` |
| A dry-run decodes a base64 receipt before it plans removals | `bootstrap.py` |
| Doctor JSON status and both exit codes follow the agent summary | `install.py` |
| Tip preflight reads committed lines (`base...HEAD`) and uncommitted lines (`HEAD`) | `runtime/tip_preflight.py` |
| The specialist CLI contract is origin-only and stays out of the always-loaded router | `references/details/automation-on-demand.md` |

## Next action

Merge https://github.com/ShaftHQ/chaosengine-harness/pull/412 after the required check is green and the review threads are resolved.

## Enhancements

- tracked: the `--root` command and this note, https://github.com/ShaftHQ/chaosengine-harness/issues/411 and https://github.com/ShaftHQ/chaosengine-harness/pull/412
- tracked: the false-green writer class `declared-done-unchecked`, https://github.com/ShaftHQ/chaosengine-harness/issues/373
- tracked: the delivery already on main, https://github.com/ShaftHQ/chaosengine-harness/pull/404
- rejected: a doctor change that keeps component names matching secret or credential, because `_diagnostic_value` strips credential-shaped keys on purpose and the doctor status plus both exit codes already fail when those components fail
- rejected: a new stall rule for a free writer that summarizes missing files and stops, because [delegation](../../delegation.md) already treats no product-file change as a failed acceptance check and issue #373 stays open for the ledger
- rejected: a product change for the Maven Central 429, because the rerun passed and [ci-status-economy](../../ci-status-economy.md) already classifies one cleared flake as noise
