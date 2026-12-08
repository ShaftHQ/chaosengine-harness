---
name: non-functional-testing
description: Use when designing performance, load, WCAG accessibility, visual regression, or chaos engineering test suites.
license: MIT
---

# Non-functional testing

Covers quality attributes outside functional correctness. Hub: [test-engineering](../test-engineering/SKILL.md). Load ONE L2 card per turn.

| Attribute | Reference |
| --- | --- |
| Performance, k6, JMeter, p95/p99 SLIs, soak & spike testing | [performance-and-load.md](references/performance-and-load.md) |
| Accessibility, WCAG 2.2 AA, axe-core, keyboard & contrast | [accessibility-wcag.md](references/accessibility-wcag.md) |
| Visual regression, snapshot baselines, dynamic masking | [visual-regression.md](references/visual-regression.md) |
| Chaos engineering, fault injection, blast-radius guards | [chaos-and-fault-injection.md](references/chaos-and-fault-injection.md) |

## Rules

- Quantify pass/fail thresholds (e.g., `p95 < 250ms`, `error_rate < 0.5%`, zero critical axe violations) before running.
- Isolate load/chaos traffic to staging or ephemeral test targets; never target production without an owner-signed runbook.
- Record baseline hardware/dataset specs alongside latency numbers so regressions stay comparable across runs.
