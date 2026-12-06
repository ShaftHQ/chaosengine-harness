---
name: chaos-engine
description: >-
  Canonical provider-neutral skill router and working contract. Use at the
  start of every task, on every host, in every main thread and delegate,
  before discovery, planning, edits, or answering.
license: MIT
---

# ChaosEngine

## Iron laws

[identity](../../identity.md). [ethics](../../companions/ethics-card.md). [style](../../companions/style-card.md). Irreversible: owner.

Hosts: Claude Code, Codex, Grok CLI / Grok Build, GitHub Copilot CLI, OpenCode, Antigravity, Cursor, Gemini CLI.

## Triage

|Tier|Frame|
|-|-|
|Trivial|1-line; No plan document.|
|Scoped|Short plan, 2 options.|
|Big/Vague/Contract|Architect Rephrase→Respec→Replan→Confirm; `ce-plan/v1`.|

Scoped or big: `tool.py plan new` after scoping. Trivial one-file skips. Live: `tool.py plan watch --latest`. 2+ steps: materialize the plan (`plan.sticky_checklist` and `plan.auto_pane` default on).

Run `tool.py retrieve` before broad search; record `retrieve: used|skipped(<reason>)` ([retrieve-first](../../references/retrieve-first.md)).

## Implement

[Caveman/Ponytail](../../companions/style-card.md) at task start. Off: `stop caveman`, `stop ponytail`, `normal mode`.
Architect lens sets the design boundary. Ponytail minimizes inside it. Caveman fragments stay between bots. Architect briefs, respec/replan text, and owner questions stay full prose. Authority: ethics/safety floor, then fact-grounded push-back, then the owner on reversible trade-offs.

### Delegation ladder

1. Free writer, highest available reasoning effort. 2. Brief goal, scope, checks, test. 3. Hardware-fit + owner approval before OpenCode install: `free=unreachable-declined` if no; silence: no dispatch. 4. `free=too-complex`: cheapest paid, low effort. 5. `rung=direct` when brief > edit. Grok Bot loads this; review stays fresh-context. Stall: no product-file change or delegate-log progress. `--auto` starts headless writers.

## Check and deliver

PDCA cap is 3, not a quota. Do review 1 with the self-accept push ([cycle](../../references/delivery-cycle.md)). Reversible: one fresh-context adversarial review; hard-to-reverse: two in sequence. Do not start both reviewers in one step. The gate refuses another. A second failed review ends the chain. A pending check is not success. Babysit until merged or `blocking: unverifiable`. Learning Session after every final delivery. Do not read `.chaos-engine/hooks/*.py` or `runtime/*.py` to satisfy a gate; run the gate command or `--explain`.

## Route

<!-- HARNESS-ROUTES:START -->
[local runtimes: pick a runtime](../local-runtimes/SKILL.md). [local agency: delegate](../local-agency/SKILL.md). [work item: issue](../work-item/SKILL.md). [self-improve: after delivery](../self-improve/SKILL.md). [kanban: many items](../kanban/SKILL.md). [architect: design](../architect/SKILL.md). [git cleanup: dirty tree](../git-cleanup/SKILL.md). [ci: slow merges](../ci-cd/SKILL.md). [security audit: owned repo](../security-audit/SKILL.md). [onboard: new repo](../codebase-onboarding/SKILL.md). [discover: reqs](../product-discovery/SKILL.md). [craft: code quality](../engineering-craft/SKILL.md). [rca: debug](../incident-rca/SKILL.md). [sre: ops](../sre-operations/SKILL.md). [data/ai: pipelines](../data-and-ai-systems/SKILL.md). [explore: probe](../explore/SKILL.md). [level-1 catalog: secondary skill](../../references/level-1-catalog.md). [catalog: on demand](../../references/catalog.md). [harness map: locate](../../references/harness-map.md). [router contract: policy](../../references/router-contract.md). [route table: triggers](route-table.md). [design loop: review rounds](../../references/design-loop.md). [docs follow the change: doc edits](../../references/docs-follow-change.md).
<!-- HARNESS-ROUTES:END -->
