# BrowserStack Automate & App Automate Cloud Grid

Load when running Selenium, Playwright, Appium, or Espresso/XCUITest suites on BrowserStack cloud devices or behind a private network tunnel.

## 1. SDK Config & Capabilities (`browserstack.yml` / `bstack:options`)

Prefer the official **`browserstack.yml` SDK** for TestNG/JUnit/Playwright suites (zero invasive driver factory rewrites) or explicit W3C `bstack:options` capabilities:

```yaml
userName: ${BROWSERSTACK_USERNAME}
accessKey: ${BROWSERSTACK_ACCESS_KEY}
platforms:
  - os: Windows
    osVersion: 11
    browserName: Chrome
    browserVersion: latest
parallelsPerPlatform: 2
buildName: ${BUILD_NAME:-local-ci}
browserstackLocal: true
```

Always read `BROWSERSTACK_USERNAME` and `BROWSERSTACK_ACCESS_KEY` from CI secrets/environment—never commit credentials.

## 2. BrowserStack Local Tunnel (`BrowserStackLocal`)

When testing staging/localhost apps behind CI firewalls:
- Enable `local: true` in `bstack:options` **and** pass a unique per-job **`localIdentifier`** (`--local-identifier "$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT"`) so concurrent PR jobs never collide on one tunnel!
- Prefer SDK-managed local tunneling when supported, or start/stop the standalone `BrowserStackLocal` binary in a guaranteed CI `if: always()` cleanup block.

## 3. App Automate (`bs://` App Upload) & Status Marking

- Upload IPA/APK artifacts via REST (`POST /app-automate/upload`) to obtain a `bs://<app-hash>` URL; pass as `appium:app`.
- Always mark session status (`passed` / `failed` + reason) via JS executor or SDK listener at teardown so BrowserStack dashboards reflect exact assertions rather than timeouts.

## Linked Skills

- [lambdatest.md](lambdatest.md) | [env-matrix.md](env-matrix.md) | [selenium-grid.md](../../web-e2e-automation/references/selenium-grid.md) | [github-actions-workflows.md](../../ci-cd/references/github-actions-workflows.md)
