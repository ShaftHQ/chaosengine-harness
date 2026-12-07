---
name: chaos-engine
description: >-
  Use at task start on every host: canonical ChaosEngine router for main
  threads and delegates.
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

Sticky task tracker is enabled by default (auto-seeded; live zero-token pane on SessionStart). Scoped or big: `tool.py plan new` after scoping. 2+ steps: materialize the plan; plan.sticky_checklist and plan.auto_pane default on. `plan.pane_mode`: auto, split-only, window, off. Pin `.chaos-engine-state/active-checklist.md`.

Run `tool.py retrieve` before broad search; record `retrieve: used|skipped(<reason>)` ([retrieve-first](../../references/retrieve-first.md)). MemPalace: `tool.py retrieve --store mempalace`. Graphify: `tool.py brain explain`.

## Implement

caveman=ultra, ponytail=ultra, radio silence. Off: `stop caveman`, `stop ponytail`, `normal mode`, `verbose mode`, `stop radio silence`.
Architect lens sets the design boundary. Ponytail minimizes inside it. Caveman fragments stay between bots. Architect briefs, respec/replan text, and owner questions stay full prose. Authority: ethics/safety floor, then fact-grounded push-back, then the owner on reversible trade-offs.

### Delegation ladder

1. Free writer, highest available reasoning effort. 2. Brief goal, scope, checks, test. 3. Hardware-fit + owner approval before OpenCode install: `free=unreachable-declined` if no; silence: no dispatch. 4. `free=too-complex`: cheapest paid, low effort. Writer and fixer subagents start at the lowest viable tier and escalate only after a failed attempt. 5. `rung=direct` when brief > edit. Stall: no product-file change or delegate-log progress.

An epic or high-complexity brief skips the free rung (`skip_reason=epic-skips-free`). A stall on that stream records `free=too-complex` and does not retry free (`epic-no-second-free`). A fixer for an adversarial-review or CI-investigation report uses writer tier `high` with reason `follows-adv-or-ci-report`. Reviewers and CI analysts stay `high`, never `xhigh`; a quota miss stays at `high`.

## Check and deliver

PDCA cap is 3, not a quota. Do review 1 with the self-accept push ([cycle](../../references/delivery-cycle.md)). Reversible: one fresh-context adversarial review; hard-to-reverse: two in sequence. Do not start both reviewers in one step. The gate refuses another. A second failed review ends the chain. A pending check is not success. Stop at `blocking: unverifiable`. Learning Session after every final delivery. Do not read `.chaos-engine/hooks/*.py` or `runtime/*.py` to satisfy a gate; run the gate command or `--explain`.

## Route

<!-- HARNESS-ROUTES:START -->
[local runtimes](../local-runtimes/SKILL.md). [local agency](../local-agency/SKILL.md). [work item](../work-item/SKILL.md). [self-improve](../self-improve/SKILL.md). [kanban](../kanban/SKILL.md). [architect](../architect/SKILL.md). [git cleanup](../git-cleanup/SKILL.md). [ci](../ci-cd/SKILL.md). [security audit](../security-audit/SKILL.md). [onboard](../codebase-onboarding/SKILL.md). [discover](../product-discovery/SKILL.md). [craft](../engineering-craft/SKILL.md). [rca](../incident-rca/SKILL.md). [sre](../sre-operations/SKILL.md). [data/ai](../data-and-ai-systems/SKILL.md). [explore](../explore/SKILL.md). [brain](../brain-retrieval/SKILL.md). [level-1 catalog](../../references/level-1-catalog.md). [catalog](../../references/catalog.md). [harness map](../../references/harness-map.md). [router contract](../../references/router-contract.md). [route table](route-table.md). [design loop](../../references/design-loop.md). [docs follow the change](../../references/docs-follow-change.md).
<!-- HARNESS-ROUTES:END -->
