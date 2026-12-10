---
name: sre-operations
description: Use for production readiness, safe rollouts, observability, and resilience.
license: MIT
permissions:
  - read
  - write
---

# SRE Operations

Production readiness and safe change. Load ONE card.

## Cards

| Need | Load |
| --- | --- |
| Progressive delivery | [progressive-delivery.md](references/progressive-delivery.md) |
| Observability and SLO | [observability-and-slo.md](references/observability-and-slo.md) |
| Resilience, DR, linger boot & GUI discovery | [resilience-and-dr.md](references/resilience-and-dr.md) |

## Rules

- No deploy without rollback.
- SLO before alerting; alert on symptoms.
- Game days for failure modes.
