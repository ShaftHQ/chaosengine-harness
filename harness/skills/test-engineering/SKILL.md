---
name: test-engineering
description: Use when you route test analysis, coverage evidence, flake triage, and an ISO 29119 report.
license: MIT
---

# Test engineering

Hub. One spoke or one L2 reference.

| Level x interface | Load |
| --- | --- |
| Unit or component | [unit-and-component-testing](../unit-and-component-testing/SKILL.md) |
| API or contract | [api-integration-testing](../api-integration-testing/SKILL.md) |
| Database | [database-testing](../database-testing/SKILL.md) |
| Multi-surface E2E | [e2e-scenario-orchestration](../e2e-scenario-orchestration/SKILL.md) |
| Web E2E | [web-e2e-automation](../web-e2e-automation/SKILL.md) |
| Mobile E2E | [mobile-testing](../mobile-testing/SKILL.md) |
| Non-functional & security | [non-functional](../non-functional-testing/SKILL.md), [security](../security-audit/SKILL.md) |
| Environment | [test-env-setup](../test-env-setup/SKILL.md) |

| Need | Load |
| --- | --- |
| New tests, plan, AC/ADR/diff analysis | [test-analysis-design.md](references/test-analysis-design.md) |
| Coverage, mutation, lint, SARIF | [test-evidence-static.md](references/test-evidence-static.md) |
| Flake, CTRF, JUnit, Allure, 29119 | [test-report-flake.md](references/test-report-flake.md) |
| Builders, seeding & isolation | [test-data-builders-and-seeding.md](references/test-data-builders-and-seeding.md) |
| 19-domain map, TestNG, JUnit, data | [domain-mindmap.md](references/domain-mindmap.md) |
| Per-stage gates and layered checks for any workflow | [stage-gates.md](../../references/stage-gates.md) |

## Elsewhere

- [test-design.md](../../references/test-design.md) · [tdd.md](../../references/execution-workflows.md#tdd) · [tdd-failure-modes.md](../../references/execution-workflows.md#tdd-failure-modes) · [static-analysis](../../references/execution-workflows.md#static-analysis-action_required-gate) · [complexity](../../references/complexity-gate.md) · `profiles/ai-sut/README.md`

## Rules

Run [sdlc_flows.py](../../runtime/sdlc_flows.py) before Done; skipped != Done. Report verdict (~150 tokens), counts, first failure, oracle, artifact paths (<=15 failure lines, no raw HTML/SARIF). Never weaken tests, thresholds, or analyzers.
