---
name: work-item
description: "Use for work items on any git SCM: GitHub, GitLab, Azure Boards are adapters."
license: MIT
permissions:
  - read
  - write
---

# Work item

Open or rewrite a work item without vendoring Spec Kit or `.specify/`. One GitHub issue tracks the full plan; GitHub PR delivery stays on `work-github-playbook.md`. When the owner names an active PR, deliver the plan and fix in that PR. Full checklists: [references/spec-and-explore.md](references/spec-and-explore.md).

## Contract & routing

| Rule | Owner / Detail | Reference |
| --- | --- | --- |
| Contract & adapters | Detect live CLI (`gh`, `glab`, `az repos pr` / `az boards`); dry-run proves others | [work-item contract](../../references/lean-agile.md#work-item-contract), [delivery-cycle.md](../../references/delivery-cycle.md#order) |
| Remote intake & AC | Hydrate Jira, Azure DevOps, GitHub, GitLab via `tool.py intake` | [requirements-intake](../requirements-intake/SKILL.md) |
| Spec template & K1–K8 | TL;DR <= 5 lines; brief <= 150 lines; SHA permalinks | [spec template](../../references/lean-agile.md#spec-template), [spec-and-explore.md](references/spec-and-explore.md) |
| Speaker & Decisions | Message id + quote for owner; `use-case:` on lessons REQ | [spec-and-explore.md](references/spec-and-explore.md) |
| Required Spec Kit headings | Scenarios, Edge Cases, FR, SC, Assumptions/Out of scope | [spec-and-explore.md](references/spec-and-explore.md) |
| Backlog grooming & non-binding specs | Code-grounded full-body edits; challenge plans vs code | [backlog-grooming-and-specs.md](references/backlog-grooming-and-specs.md), [backlog-grooming-and-direct-filing.md](references/backlog-grooming-and-direct-filing.md) |

## Core gates

- **Session handoff:** finish what can land, then open one pickup ticket stating where the next session resumes (never a second pickup ticket).
- **One item, one problem:** trackers list children; rewrites preserve acceptance and specialize `FR-*` / `SC-*`.
- **Taxonomy:** one primary type, one lifecycle, >= 1 subsystem/module; `ready` needs proof plan; `blocked` needs >= 1 https dependency URL.
- **Repository (`runtime/issue_repository.py`):** harness defects (installer, hooks, skills, doctor, CI, this repo) -> `ShaftHQ/chaosengine-harness`; SHAFT_ENGINE product defects -> `ShaftHQ/SHAFT_ENGINE` (vendored `chaos-engine/` does not move harness bugs).
- **Baby steps:** a multi-file work item decomposes into steps of at most 2 files, under 20K context, with one verify command, whenever a small or local writer may implement it.
- **Evidence pack:** a harness-opened bug, and an enhancement draft that needs approval, includes `## Evidence pack` (date, tip SHA, PR/issue URLs, CI run/job URLs, representative log excerpt, checkpoint) via `runtime/ticket_evidence.py`. Omit it only with `<!-- evidence-pack: waived -->`. Enhancements still wait for owner approval before `gh issue create`.
