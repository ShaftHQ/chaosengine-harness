# Delivery loop

Source of truth: [router](../../harness/skills/chaos-engine/SKILL.md#check-and-deliver), [overview](../guides/overview.md).

Work defaults to **single mode**: an autonomous solo engineer plans, researches, implements on a fresh branch from `origin/main`, pushes regularly, opens one **Draft PR**, runs one **fresh-context adversarial review** beside CI, fixes findings, and promotes to **Ready for Review** once checks pass. A pending check is never done. Multi-agent orchestration is opt-in (`--orchestrated`, `CHAOS_ENGINE_EXECUTION_MODE=orchestrated`, or `[execution] mode = "orchestrated"`).

![5-Layer Portable Hook Pipeline](../assets/chaosengine-hook-pipeline.svg)

```mermaid
flowchart LR
    accTitle: Delivery loop
    accDescr: A task moves from research and planning through solo branch implementation, Draft PR, fresh-context adversarial review, and a learning record.
    Research[Research & Recall] --> Plan[Plan & Fresh Branch]
    Plan --> Implement[Solo Implement & Push]
    Implement --> Verify[Verify Budgets & Shards]
    Verify --> Review[Draft PR & Adversarial Review]
    Review --> Learn[Ready & Learn]
```

Hook hosts enforce the 5-layer pipeline from `SessionStart` through `PreToolUse`, `PostToolUse`, and `Stop`. Hookless hosts run `tool.py entry` and record the same signed session receipts.

## Next steps

- [How ChaosEngine thinks](how-chaosengine-thinks.md)
- [Architecture & Trust Boundaries](../guides/architecture.md)
- [Choose a workflow](../how-to/choose-a-workflow.md)
