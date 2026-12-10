# GitHub Actions CI/CD Workflows & Matrix Patterns

Load when writing, optimizing, or auditing `.github/workflows/*.yml` and composite actions under `.github/actions/`.

## 1. Speed & Cost Controls

- **Path filtering:** run heavy test/build workflows only when relevant paths change (`on.pull_request.paths` or changed-file gate job—careful not to skip required status checks needed for branch protection!).
- **Concurrency:** cancel obsolete PR runs (`group: ${{ github.workflow }}-${{ github.event.pull_request.number || github.ref }}`, `cancel-in-progress: true` on PRs; `false` on `main`!).
- **Matrices & Sharding:** use `strategy.fail-fast: false` for cross-OS/browser matrices (`ubuntu-latest`, `macos-latest`, `windows-latest`) so one OS error never hides another; shard E2E via `--shard` or test file partitions.
- **Caching & Composite Actions:** deduplicate repeated setup (`actions/setup-python` + pip, `setup-java` + Maven `.m2`, Node/npm, Playwright browser binaries keyed by lockfile + OS/version) into `.github/actions/<name>/action.yml`.

## 2. Security & Credential Hygiene

- Pin external actions to full 40-char commit SHAs in security-hardened repos (or current Node-24 major tracks `actions/checkout@v7`, `actions/setup-java@v6`, `actions/setup-node@v7`, `actions/upload-artifact@v7` to eliminate Node-20 deprecation warnings and day-0 Dependabot PR churn); in `.github/dependabot.yml` v2, use `package-ecosystem: "docker"` at `/` to cover `Dockerfile` and `docker-compose*.yml` files.
- **User-Space Standalone JDK Truststores:** when provisioning standalone JDK tarballs inside containers where `/etc/ssl/certs/java/cacerts` is absent, import `$SSL_CERT_FILE` PEM blocks into `$JAVA_HOME/lib/security/cacerts` via `keytool -importcert -noprompt` and configure proxy `httpHeaders` in `~/.m2/settings.xml` before running Maven.
- Default job permissions to least privilege (`permissions: contents: read`); use OIDC (`id-token: write`) for cloud deployments instead of static long-lived secrets.
- **`pull_request_target` / `workflow_run` iron rule:** never check out or execute untrusted PR head code inside a privileged workflow token context!

## 3. Test Evidence & Artifacts (`if: always()`)

Always upload test reports (`target/surefire-reports/`, `target/allure-results/`, `playwright-report/`) under `if: always()` with short `retention-days: 7` and write concise markdown summaries to `$GITHUB_STEP_SUMMARY`.

## Linked Skills

- [pr-ci-triage.md](pr-ci-triage.md) | [release-and-dependency-hygiene.md](release-and-dependency-hygiene.md) | [maven-surefire.md](../../test-engineering/references/maven-surefire.md)
