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
| Red CI, flake quarantine, CTRF, JUnit, Allure, or an ISO 29119 completion or incident report | [test-report-flake.md](references/test-report-flake.md) |

## Already specified elsewhere

- Techniques: [test-design.md](../../references/test-design.md)
- RED-GREEN-REFACTOR: [tdd.md](../../references/execution-workflows.md#tdd) and [tdd-failure-modes.md](../../references/execution-workflows.md#tdd-failure-modes)
- Merge policy: [static-analysis-gate.md](../../references/execution-workflows.md#static-analysis-action_required-gate) and [complexity-gate.md](../../references/complexity-gate.md)
- AI system under test: `profiles/ai-sut/README.md` (source profile, not in the portable payload).

## Rules

Run the mechanical gate in [sdlc_flows.py](../../runtime/sdlc_flows.py) before claiming Done. A skipped gate is not Done.

Report the summary first (about 150 tokens): verdict, counts, first failure, oracle, artifact paths. At most 15 failure lines. No raw HTML or full SARIF.

Never weaken a test, a threshold, or an analyzer to go green.
