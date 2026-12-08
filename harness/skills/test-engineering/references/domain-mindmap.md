# Testing & Engineering Skills Map (19 Domains)

Load when selecting one L2 domain card across runners, reporting, test data, Web/Mobile drivers, cloud grids, languages, IDEs, or CI/CD workflows.

## Ecosystem Mindmap

```mermaid
mindmap
  root["ChaosEngine Testing & Engineering Skills"]
    hub_test["test-engineering (Master Testing Hub)"]
      spoke_web["web-e2e-automation"]
        w_sel["Selenium WebDriver (4.x, BiDi, Grid 4)"]
        w_pw["Playwright (Test, CLI, Agents)"]
        w_loc["Element Identification (Web & Mobile Locators)"]
      spoke_mob["mobile-testing"]
        m_app["Appium 2/3/4 (Server, Drivers, Ports)"]
        m_dev["Android AVD & iOS Simulator (Headed/Headless)"]
        m_pat["Mobile Patterns & W3C Gestures"]
      spoke_env["test-env-setup (env_doctor.py)"]
        e_mat["Cross-OS Setup Matrix"]
        e_bs["BrowserStack (SDK, Automate, App Automate, Local)"]
        e_lt["LambdaTest (Web/App, Tunnel, HyperExecute)"]
      spoke_run["Runners, Build & Reporting"]
        r_tng["TestNG (Annotations, XML, Parallel, DataProvider)"]
        r_ju["JUnit 5/6 (junit-platform.properties, Parallel)"]
        r_sur["Maven Surefire (Forks, argLine, Reruns, Surefire-Watch)"]
        r_all["Allure 3 (Annotations, AspectJ, Properties, Trends)"]
      spoke_data["Test Data & Config"]
        d_json["JSON Externalization (Schemas, Env Overlays)"]
        d_prop["Properties Config (Layered Precedence, Secrets)"]
    hub_craft["engineering-craft (Construction Hub)"]
      c_oop["OOP Best Practices (SOLID, Composition, POM/Screenplay)"]
      c_java["Java Coding (17/21+ LTS, ThreadLocal, Records)"]
      c_ts["TypeScript (Strict Mode, Generics, Async, Zod)"]
      c_vsc["VS Code (tasks, launch, MCP, Extensions)"]
      c_ij["IntelliJ IDEA (Built-in MCP Server 2025.2+/2026)"]
    hub_cicd["ci-cd (Delivery & Workflows Hub)"]
      ci_gha["GitHub Actions (Matrices, Caching, OIDC, Artifacts)"]
```

## Runners, Build, Reporting & Data Cards (This Hub)

| Domain | Load |
| --- | --- |
| TestNG annotations, XML parallel modes, listeners, `SoftAssert` | [testng.md](testng.md) |
| JUnit 5/6 parallel properties, extensions, `@ParameterizedTest` | [junit.md](junit.md) |
| Maven Surefire/Failsafe, `forkCount`, `@{argLine}`, `surefire-watch` | [maven-surefire.md](maven-surefire.md) |
| Allure 3 BOM, AspectJ `-javaagent`, `categories.json`, CI trends | [allure-reporting.md](allure-reporting.md) |
| Layered JSON test data (`base` + `<env>`), schemas, parallel keys | [json-test-data.md](json-test-data.md) |
| Layered `.properties` precedence, typed facade, secret redaction | [properties-config.md](properties-config.md) |

## Peer Hub Cards

- **Web E2E (`web-e2e-automation`):** [locators-dom.md](../../web-e2e-automation/references/locators-dom.md), [playwright.md](../../web-e2e-automation/references/playwright.md), [selenium-bidi.md](../../web-e2e-automation/references/selenium-bidi.md), [selenium-grid.md](../../web-e2e-automation/references/selenium-grid.md)
- **Mobile (`mobile-testing`):** [appium-server-drivers.md](../../mobile-testing/references/appium-server-drivers.md), [mobile-devices-emulators.md](../../mobile-testing/references/mobile-devices-emulators.md), [mobile-automation-patterns.md](../../mobile-testing/references/mobile-automation-patterns.md)
- **Setup & Cloud Grids (`test-env-setup`):** [env-matrix.md](../../test-env-setup/references/env-matrix.md), [browserstack.md](../../test-env-setup/references/browserstack.md), [lambdatest.md](../../test-env-setup/references/lambdatest.md)
- **Languages & IDEs (`engineering-craft`):** [oop-principles.md](../../engineering-craft/references/oop-principles.md), [java-coding.md](../../engineering-craft/references/java-coding.md), [typescript-coding.md](../../engineering-craft/references/typescript-coding.md), [vscode.md](../../engineering-craft/references/vscode.md), [intellij-idea-mcp.md](../../engineering-craft/references/intellij-idea-mcp.md)
- **CI/CD (`ci-cd`):** [github-actions-workflows.md](../../ci-cd/references/github-actions-workflows.md)
