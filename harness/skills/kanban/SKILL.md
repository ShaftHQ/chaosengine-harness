---
name: kanban
description: "Use for multi-deliverable work: board, WIP 1 writer + 2 review, pull rule, DoD."
license: MIT
permissions:
  - read
  - write
---

# Kanban task flow

Use when work has more than one deliverable, ticket, or delegate. Flow beats busyness: finish before starting. Full rules: [references/board-and-dod.md](references/board-and-dod.md).

## Board & WIP

Keep one JSON board in session state (`backlog` -> `ready` -> `doing` -> `review` -> `done`; never in tracked files).

| Column | Gate / WIP | Reference |
| --- | --- | --- |
| `ready` | Acceptance criteria + proof command required | [board-and-dod.md](references/board-and-dod.md) |
| `doing` | WIP **1 writer** per stream (default stays one stream; fan-out: [execution workflows](../../references/execution-workflows.md)) | [board-and-dod.md](references/board-and-dod.md) |
| `review` | WIP **2**; 1 adversarial review (2 sequential if hard-to-reverse) | [delivery-cycle.md](../../references/delivery-cycle.md) |
| `done` | Definition of Done + findings fixed or filed | [board-and-dod.md](references/board-and-dod.md) |
| Mega-PR wave synthesis & pre-seeded tree reconciliation | Workflow & waves | [mega-pr-wave-synthesis.md](references/mega-pr-wave-synthesis.md) |
| Specialist roster & combined review | Parallel fan-in | [specialist-roster-and-combined-review.md](references/specialist-roster-and-combined-review.md) |

An orchestrator breaks each card into 60K-safe micro-items in `runtime/task_ledger.py` before dispatching a writer. Each micro-item names at most 2 files and one verify command.

## Pull rule & Definition of Done

Drain right to left (`review` / open PRs with auto-merge off -> `doing` -> red default branch) before pulling `ready`; never dodge WIP with drafts or split branches.

Ship each card as a small vertical slice (~90 changed lines or a named `size_waiver`). One grouped pull request is allowed when an epic or batch waiver names it.

- Review 1 starts on self-accepted push; Review 2 starts on reconcile push (never both at once). Required checks green; all review threads resolved.
- Mega integrate first push after a reference topic-split (#600): local Harness `python -m pytest -q -p no:cacheprovider -n auto tests` (or the documented workflow-pin suite) is green. Record that command and its exit code on the receipt before the push. Installer-contract green does not waive it. Do not restart watchers while that tip's mass-fail pattern is still open.
- Check DoD with `python3 .chaos-engine/tool.py dod <PR>`.
- After each completed delivery run `python3 .chaos-engine/tool.py maintain`.
- Drop Poppendieck's seven wastes before each pull; every finding ends **fixed** or **filed** (outside scope and non-critical/blocker/high).

## Status

In single-agent Kanban, every status report is a 5-column Markdown table, one row per card (`ID | Issue(s) | PR | Status | Proof or blocker`), then Risks (multi-agent orchestrated mode uses the 7-column format in [delegation](../../references/execution-workflows.md#delegation) and [orchestrator-bootstrap](../../references/execution-workflows.md#orchestrator-bootstrap)). Never prose or bullet lists; report only changed rows.
