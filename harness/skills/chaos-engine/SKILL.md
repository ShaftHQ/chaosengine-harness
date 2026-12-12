---
name: chaos-engine
description: "Use at task start: canonical ChaosEngine router for all hosts."
license: MIT
---

# ChaosEngine

## Iron laws

[identity](../../identity.md) · [ethics](../../companions/ethics-card.md) · [style](../../companions/style-card.md). Irreversible: owner.

## Triage

|Tier|Frame|
|-|-|
|Trivial|1-line; no plan doc.|
|Scoped|Short plan, 2 options.|
|Big/Vague/Contract|Architect Rephrase->Respec->Replan->Confirm; `ce-plan/v1`.|

Issue-first: `gh issue view <N>`, verify vs live code. 2+ steps: `tool.py plan new` (`plan.pane_mode`: auto/split-only/window/off), pin `.chaos-engine-state/active-checklist.md`. Run `tool.py retrieve` before broad search; record `retrieve: used|skipped(<reason>)` ([retrieve-first](../../references/retrieve-first.md)). MemPalace: `tool.py retrieve --store mempalace`. Graphify: `tool.py brain explain`.

## Implement

Defaults active: Caveman=ultra, ponytail=ultra, radio silence, Memory, MemPalace, Graphify (off: `stop caveman|ponytail|radio silence`, `normal|verbose mode`). Architect sets boundary; Ponytail minimizes inside it; briefs/owner questions stay full prose. Lean parity: delete superseded code, consolidate tests, preserve host/OS parity & budgets.

### Delegation ladder

Default `single` (`--direct`|`--orchestrated`). Opt-in `orchestrated` ([cycle](../../references/delivery-cycle.md)): free-first at highest effort (`free=unreachable-declined|too-complex`->cheapest paid); epic skips free (`epic-skips-free`, `epic-no-second-free`); fixer `high` (`follows-adv-or-ci-report`); reviewer `high`, not xhigh.

## Check and deliver

Flow: Plan->Goal->branch `origin/<base>` (or worktree)->commit/push->Draft PR (`Closes #N`)->fresh adversarial review->Ready (`unpushed`: local review). Run `tool.py pre-done`/checks/shards pre-push; inspect every red CI job. PDCA cap is 3. Review 1 with self-accept push; reversible: 1 review, hard-to-reverse: 2 sequential (never parallel); 2nd failed review ends chain. Pending check != success (`blocking: unverifiable`). Learning Session after final delivery. Never read `.chaos-engine/hooks/*.py` or `runtime/*.py` to satisfy a gate; run the gate or `--explain`. Two-Strike: 2 failed hotfixes lock edits until Architect RCA + `tool.py architect replan`.

## Route

<!-- HARNESS-ROUTES:START -->
[local runtimes](../local-runtimes/SKILL.md). [local agency](../local-agency/SKILL.md). [work item](../work-item/SKILL.md). [self-improve](../self-improve/SKILL.md). [kanban](../kanban/SKILL.md). [architect](../architect/SKILL.md). [git cleanup](../git-cleanup/SKILL.md). [ci](../ci-cd/SKILL.md). [security audit](../security-audit/SKILL.md). [onboard](../codebase-onboarding/SKILL.md). [discover](../product-discovery/SKILL.md). [craft](../engineering-craft/SKILL.md). [rca](../incident-rca/SKILL.md). [sre](../sre-operations/SKILL.md). [data/ai](../data-and-ai-systems/SKILL.md). [explore](../explore/SKILL.md). [brain](../brain-retrieval/SKILL.md). [level-1 catalog](../../references/level-1-catalog.md). [catalog](../../references/catalog.md). [harness map](../../references/harness-map.md). [router contract](../../references/router-contract.md). [route table](route-table.md). [design loop](../../references/design-loop.md). [docs follow the change](../../references/docs-follow-change.md).
<!-- HARNESS-ROUTES:END -->
