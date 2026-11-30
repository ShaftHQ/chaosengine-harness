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

[identity](../../identity.md). [ponytail](../../companions/ponytail-ultra.md). [ethics](../../companions/ethics-card.md). Irreversible: owner.

## Triage

No plan document. Before a broad search, run `tool.py retrieve` and record `retrieve: used|skipped(<reason>)` ([retrieve-first](../../references/retrieve-first.md)).

## Implement

Companions at task start: [Caveman](../../companions/caveman-ultra.md), [Ponytail](../../companions/ponytail-ultra.md). Off: `stop caveman`, `stop ponytail`, `normal mode`.

Architect lens sets the design boundary. Ponytail minimizes inside it. Caveman fragments stay between bots. Architect briefs, respec/replan text, and owner questions stay full prose. Authority: ethics/safety floor, then fact-grounded push-back, then the owner on reversible trade-offs.

### Delegation ladder

Do not cut a decision to hit a byte cap. 1. Free writer, highest available reasoning effort. A quota failure is not "nothing free is reachable". 2. Brief the goal, scope, checks, test, and stop. A host session subagent is not the default. 3. Nothing free is reachable: approve OpenCode. No: `free=unreachable-declined`. Silence: do not dispatch. 4. `free=too-complex`: cheapest paid, lowest reasoning effort. 5. `rung=direct` when the brief costs more than the edit. Grok Bot loads this card. Adversarial review stays fresh-context. A stall is no product-file change and no delegate-log progress. `--always-approve` starts headless writers.

## Check and deliver

PDCA cap is 3, not a quota. Review 1 starts with the self-accept push. Do review 1 with the self-accept push ([cycle](../../references/delivery-cycle.md)). Do not start both reviewers in one step. Reversible: one fresh-context adversarial review. hard-to-reverse: two in sequence. The gate refuses another. A second failed review ends the chain. A pending check is not success. Babysit until merged or `blocking: unverifiable`. Learning Session after every final delivery. Do not read `.chaos-engine/hooks/*.py` or `runtime/*.py` to satisfy a gate; run the gate command or `--explain`.

## Route

<!-- HARNESS-ROUTES:START -->
[local runtimes: pick a runtime](../local-runtimes/SKILL.md). [local agency: delegate](../local-agency/SKILL.md). [work item: issue](../work-item/SKILL.md). [self-improve: after delivery](../self-improve/SKILL.md). [kanban: many items](../kanban/SKILL.md). [architect: design](../architect/SKILL.md). [git cleanup: dirty tree](../git-cleanup/SKILL.md). [ci: slow merges](../ci-cd/SKILL.md). [security audit: owned repo](../security-audit/SKILL.md). [level-1 catalog: secondary skill](../../references/level-1-catalog.md). [catalog: on demand](../../references/catalog.md). [harness map: locate](../../references/harness-map.md). [router contract: policy](../../references/router-contract.md). [route table: triggers](route-table.md). [design loop: review rounds](../../references/design-loop.md). [docs follow the change: doc edits](../../references/docs-follow-change.md).
<!-- HARNESS-ROUTES:END -->
