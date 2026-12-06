---
name: chaos-engine
description: >-
  Use at task start on every host: canonical ChaosEngine router for main
  threads and delegates.
license: MIT
---

# ChaosEngine

## Iron laws

[identity](../../identity.md). [ethics](../../companions/ethics-card.md). [style](../../companions/style-card.md).

## Triage

|Tier|Frame|
|-|-|
|Trivial|1-line; No plan document.|
|Scoped|Short plan, 2 options.|
|Big/Vague/Contract|Architect Rephrase→Respec→Replan→Confirm; `ce-plan/v1`.|

Sticky task tracker is enabled by default (auto-seeded; live zero-token pane on SessionStart). Use `tool.py plan new` for explicit multi-step scopes. `plan.pane_mode`: auto, split-only, window, off. Pin `.chaos-engine-state/active-checklist.md`.

Run `tool.py retrieve` before broad search; record `retrieve: used|skipped(<reason>)` ([retrieve-first](../../references/retrieve-first.md)). MemPalace: `tool.py retrieve --store mempalace`. Graphify: `tool.py brain explain`.

## Implement

caveman=ultra, ponytail=ultra, radio silence. Off: `stop caveman`, `stop ponytail`, `normal mode`, `verbose mode`, `stop radio silence`.
Architect lens sets the design boundary. Ponytail minimizes inside it. Caveman fragments stay between bots. Architect briefs, respec/replan text, and owner questions stay full prose. Authority: ethics/safety floor, then fact-grounded push-back, then the owner on reversible trade-offs.

### Delegation ladder

1. Free writer, highest available reasoning effort. 2. Brief goal, scope, checks, test. 3. `free=unreachable-declined` if no install approval. 4. `free=too-complex`: low effort. Writer and fixer subagents start at the lowest viable tier and escalate only after a failed attempt. 5. `rung=direct` when brief > edit. Stall: no product-file change or delegate-log progress.

## Check and deliver

PDCA cap is 3, not a quota. Do review 1 with the self-accept push ([cycle](../../references/delivery-cycle.md)). Reversible: one fresh-context adversarial review; hard-to-reverse: two in sequence. Do not start both reviewers in one step. The gate refuses another. A second failed review ends the chain. A pending check is not success. Stop at `blocking: unverifiable`. Learning Session after every final delivery. Do not read `.chaos-engine/hooks/*.py` or `runtime/*.py` to satisfy a gate; run the gate command or `--explain`.

## Route

<!-- HARNESS-ROUTES:START -->
[s1](../local-runtimes/SKILL.md). [s2](../local-agency/SKILL.md). [s3](../work-item/SKILL.md). [s4](../self-improve/SKILL.md). [s5](../kanban/SKILL.md). [s6](../architect/SKILL.md). [s7](../git-cleanup/SKILL.md). [s8](../ci-cd/SKILL.md). [s9](../security-audit/SKILL.md). [s10](../codebase-onboarding/SKILL.md). [s11](../product-discovery/SKILL.md). [s12](../engineering-craft/SKILL.md). [s13](../incident-rca/SKILL.md). [s14](../sre-operations/SKILL.md). [s15](../data-and-ai-systems/SKILL.md). [s16](../explore/SKILL.md). [s17](../brain-retrieval/SKILL.md). [s18](../../references/level-1-catalog.md). [s19](../../references/catalog.md). [s20](../../references/harness-map.md). [s21](../../references/router-contract.md). [s22](route-table.md). [s23](../../references/design-loop.md). [s24](../../references/docs-follow-change.md).
<!-- HARNESS-ROUTES:END -->
