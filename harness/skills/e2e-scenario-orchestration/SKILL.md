---
name: e2e-scenario-orchestration
description: Use for one journey across web, mobile, API, and database with deterministic data.
license: MIT
---

# E2E scenario orchestration

On demand. Load this when one realistic journey crosses more than one surface: web, mobile, API, or database. Load a surface skill for that surface's locator or protocol rules. Do not paste those rules here.

Delegate pack syntax through `route(pack_kind, addon_present, denied)` in [route.py](../api-integration-testing/route.py).

## Load one

| Question | Load |
| --- | --- |
| Given/When/Then, hybrid seed, clocks, non-functional budgets | [journeys.md](references/journeys.md) |
| Web locators | [web-e2e-automation](../web-e2e-automation/SKILL.md) |
| Mobile lifecycle | [mobile-testing](../mobile-testing/SKILL.md) |
| API or contract | [api-integration-testing](../api-integration-testing/SKILL.md) |
| Database oracle | [database-testing](../database-testing/SKILL.md) |
| JSON data, `.properties` config, Allure 3 | [json](../test-engineering/references/json-test-data.md), [props](../test-engineering/references/properties-config.md), [allure](../test-engineering/references/allure-reporting.md) |
| Grid 4, BrowserStack, LambdaTest | [grid](../web-e2e-automation/references/selenium-grid.md), [browserstack](../test-env-setup/references/browserstack.md), [lambdatest](../test-env-setup/references/lambdatest.md) |

## Rules

- Write the journey as Given/When/Then. One behavior per scenario.
- Hybrid pattern: seed through the API or the database, act through the GUI, assert the UI and the API and the database.
- Test data is synthetic and free of PII. Clocks are injected. No wall clock and no production URL.
- Non-functional checks name the ISO/IEC 25010:2023 characteristic: interaction capability (WCAG 2.2), performance efficiency, reliability, or security (OWASP ASVS 5.0, API Top 10, MASVS). Name the bar. Do not turn it into an attack procedure.
