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
| Environment | [test-env-setup](../test-env-setup/SKILL.md) |

| Need | Load |
| --- | --- |
| New tests, a test plan, or AC, ADR, or diff analysis | [test-analysis-design.md](references/test-analysis-design.md) |
| Coverage, mutation, linters, type checks, or SARIF | [test-evidence-static.md](references/test-evidence-static.md) |
| Red CI, flake, CTRF, JUnit, Allure, ISO 29119 report | [test-report-flake.md](references/test-report-flake.md) |
| 19-domain map, TestNG/JUnit, Surefire, Allure, data | [domain-mindmap.md](references/domain-mindmap.md) |

## Already specified elsewhere

- Techniques: [test-design.md](../../references/test-design.md)
- RED-GREEN-REFACTOR: [tdd.md](../../references/execution-workflows.md#tdd) & [tdd-failure-modes.md](../../references/execution-workflows.md#tdd-failure-modes)
- Merge: [static-analysis](../../references/execution-workflows.md#static-analysis-action_required-gate) & [complexity](../../references/complexity-gate.md)
- AI SUT: `profiles/ai-sut/README.md` (source only)

## Rules

Run [sdlc_flows.py](../../runtime/sdlc_flows.py) before Done; skipped != Done. Report verdict (~150 tokens), counts, first failure, oracle, artifact paths (<=15 failure lines, no raw HTML/SARIF). Never weaken tests, thresholds, or analyzers.
