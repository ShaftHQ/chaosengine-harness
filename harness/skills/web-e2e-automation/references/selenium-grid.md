# Selenium WebDriver 4 & Selenium Grid 4 Topologies

Load when scaling Selenium 4.x runs across Selenium Manager, local/CI Docker Grid, Hub-Node, or Distributed topologies.

## 1. Selenium Manager & Drivers

- Selenium 4.x bundles **Selenium Manager**, eliminating manual `chromedriver` / `geckodriver` binary management on Linux, macOS, and Windows.
- Offline or air-gapped CI: pre-seed cache and set `SE_OFFLINE=true` and `SE_CACHE_PATH`.
- Never mix old `WebDriverManager` binaries with Selenium Manager on the same classpath unless air-gapped policy dictates.

## 2. Selenium Grid 4 Topologies

| Topology | Command / Setup | Use Case |
| --- | --- | --- |
| Standalone | `java -jar selenium-server-4.x.jar standalone` | Single workstation or simple single-container CI |
| Hub & Node | `selenium-server hub` + `selenium-server node --hub http://<host>:4444` | Fixed multi-browser worker pool |
| Distributed | Event Bus + Session Map + New Session Queue + Distributor + Router + Nodes | High-throughput enterprise grid |
| Dynamic Docker Grid | `docker-grid.toml` mounting Docker socket (`selenium/node-docker`) | Ephemeral clean container per session (trusted hosts only!) |

## 3. Remote Execution, Ports & File Uploads

- **Cap management:** set `SE_NODE_MAX_SESSIONS` + `SE_NODE_OVERRIDE_MAX_SESSIONS=true` cleanly on nodes matching CPU/RAM (`<= 1 browser session per vCPU`).
- **Uploads (`LocalFileDetector`):** always set `((RemoteWebDriver) driver).setFileDetector(new LocalFileDetector())` before `sendKeys(localPath)` on remote Grid nodes so local files stream to the container!
- **Telemetry:** poll `GET /status` (`value.ready == true`) or query active sessions/queues via `GET /graphql`.

## Linked Skills

- [selenium-bidi.md](selenium-bidi.md) | [env-matrix.md](../../test-env-setup/references/env-matrix.md) | [browserstack.md](../../test-env-setup/references/browserstack.md) | [lambdatest.md](../../test-env-setup/references/lambdatest.md)
