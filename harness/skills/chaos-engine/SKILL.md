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

Sticky task tracker is enabled by default (`plan.pane_mode`: auto, split-only, window, off). 2+ steps/scoped/big: `tool.py plan new`, pin `.chaos-engine-state/active-checklist.md`.

Run `tool.py retrieve` before broad search; record `retrieve: used|skipped(<reason>)` ([retrieve-first](../../references/retrieve-first.md)). MemPalace: `tool.py retrieve --store mempalace`. Graphify: `tool.py brain explain`.

## Implement

Every agent and subagent runs with all 5 essential pillars active: caveman=ultra, ponytail=ultra, radio silence, mempalace, graphify, memory (off: `stop caveman`, `stop ponytail`, `normal mode`, `verbose mode`, `stop radio silence`).
Architect lens sets the design boundary. Ponytail minimizes inside it. Caveman fragments stay between bots. Architect briefs, respec/replan text, and owner questions stay full prose. Authority: ethics/safety floor, then fact-grounded push-back, then the owner on reversible trade-offs.

### Delegation ladder

1. Free writer, highest available reasoning effort. 2. Brief goal, scope, checks. 3. OpenCode install needs hardware-fit + owner yes (`free=unreachable-declined` if no). 4. `free=too-complex`: cheapest paid, low; writers/fixers start at lowest viable tier, escalate on fail. 5. `rung=direct` if brief>edit. Stall: no product-file change or delegate-log progress.

Epic/high-complexity briefs skip free (`skip_reason=epic-skips-free`; stall -> `free=too-complex`, `epic-no-second-free`). Adversarial-review/CI fixers use writer tier `high` (`follows-adv-or-ci-report`). Reviewers/CI analysts stay `high`, never `xhigh`; a quota miss stays at `high`.

## Check and deliver

PDCA cap is 3, not a quota. Do review 1 with the self-accept push ([cycle](../../references/delivery-cycle.md)). Reversible: one fresh-context adversarial review; hard-to-reverse: two in sequence. Do not start both reviewers in one step. The gate refuses another. A second failed review ends the chain. A pending check is not success. Stop at `blocking: unverifiable`. Learning Session after every final delivery. Do not read `.chaos-engine/hooks/*.py` or `runtime/*.py` to satisfy a gate; run the gate command or `--explain`. Two-Strike Architect Rule: 2 consecutive failed hotfix attempts lock edits until Architect RCA via Graphify/MemPalace/Memory plus `tool.py architect replan` and a fresh plan.

## Route

<!-- HARNESS-ROUTES:START -->
[local runtimes](../local-runtimes/SKILL.md). [local agency](../local-agency/SKILL.md). [work item](../work-item/SKILL.md). [self-improve](../self-improve/SKILL.md). [kanban](../kanban/SKILL.md). [architect](../architect/SKILL.md). [git cleanup](../git-cleanup/SKILL.md). [ci](../ci-cd/SKILL.md). [security audit](../security-audit/SKILL.md). [onboard](../codebase-onboarding/SKILL.md). [discover](../product-discovery/SKILL.md). [craft](../engineering-craft/SKILL.md). [rca](../incident-rca/SKILL.md). [sre](../sre-operations/SKILL.md). [data/ai](../data-and-ai-systems/SKILL.md). [explore](../explore/SKILL.md). [brain](../brain-retrieval/SKILL.md). [level-1 catalog](../../references/level-1-catalog.md). [catalog](../../references/catalog.md). [harness map](../../references/harness-map.md). [router contract](../../references/router-contract.md). [route table](route-table.md). [design loop](../../references/design-loop.md). [docs follow the change](../../references/docs-follow-change.md).
<!-- HARNESS-ROUTES:END -->
