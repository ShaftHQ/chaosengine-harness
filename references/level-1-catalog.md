---
description: Use when a task needs a secondary skill or tool beyond the core router. The list stays short and sorted.
---

# Level-1 progressive-disclosure catalog

Secondary ChaosEngine surfaces reachable from the core
[`chaos-engine` skill](../skills/chaos-engine/SKILL.md). Deterministic and
sorted. Each row is a name, ≤2-line Use-when, and a path — no workflow dumps.

| Name | Use when | Path |
| --- | --- | --- |
| Add-ons | Optional design/video/project-pack bundles; opt-in flags, never default | [`addons.md`](addons.md) |
| API integration testing | HTTP, event, or contract API tests; pack client syntax stays delegated | [`../skills/api-integration-testing/SKILL.md`](../skills/api-integration-testing/SKILL.md) |
| Appium driver npm recover | Appium npm null-package; uninstall then install --source=npm | [`appium-driver-npm-recover.md`](appium-driver-npm-recover.md) |
| CE brief | Locator-only system brief for local-agency design turns | [`../runtime/ce_brief.py`](../runtime/ce_brief.py) |
| CE brief eval fixtures | Unit/eval contracts for locator-only brief + byte caps | [`../evals/ce-brief-unit-fixtures.json`](../evals/ce-brief-unit-fixtures.json) |
| CI status economy | Babysit: digest-only CI status, one status channel, fingerprint-first logs, executor prompt schema | [`ci-status-economy.md`](ci-status-economy.md) |
| Coach loop | Host coach cadence for local openai-compat writers | [`../skills/local-agency/references/coach-loop.md`](../skills/local-agency/references/coach-loop.md) |
| Colibri | Optional frontier MoE multitier companion (`:8000`); never CE-installed; peer to FreeToken | [`../skills/local-runtimes/references/colibri.md`](../skills/local-runtimes/references/colibri.md) · guide (repo-only `chaos-engine/skills/local-runtimes/references/colibri.md`) |
| Complexity gate | Hot-spot dispatch PRs; Complexity ACTION_REQUIRED == unit red | [`complexity-gate.md`](complexity-gate.md) |
| Context economy | Bound reads/searches; prefer path+excerpt over dumps | [`context-economy.md`](context-economy.md) |
| Context firewall | Research / multi-file explore → isolated subagent; filepath:line distillate only | [`context-firewall.md`](context-firewall.md) |
| Context rot | Character budget check and keep-only compaction | [`context-rot.md`](context-rot.md) |
| Deep research | Plan, parallel research, independent verify, cited report | [`deep-research.md`](deep-research.md) |
| Delegation cycle | Shared instruction file, numbered board, proceed-by-id, one CE lessons PR | [`delegation-cycle.md`](delegation-cycle.md) |
| Delivery phase gates | Phase ledger / research-before-mutation enforcement | [`delivery-phase-gates.md`](delivery-phase-gates.md) |
| Design loop | Write-review-revise a design doc until reviewer reports 0 open issues | [`design-loop.md`](design-loop.md) |
| Design-turn contract | Verbatim CE_BRIEF_LOCATORS + host reject gates for local design/spec turns | [`../skills/local-agency/references/design-turn-contract.md`](../skills/local-agency/references/design-turn-contract.md) |
| Dispatch CE brief | `dispatch.py brief` / `--with-ce-brief` / chat system brief | [`../skills/local-agency/scripts/dispatch.py`](../skills/local-agency/scripts/dispatch.py) |
| Docs follow the change | A command, flag, default, or other reader-facing contract changed, including earlier in the session | [`docs-follow-change.md`](docs-follow-change.md) |
| Docs hygiene | Source-of-truth docs, status vocabulary, live hour formulas, full journeys, delete-guard upstream | [`../skills/docs-hygiene/SKILL.md`](../skills/docs-hygiene/SKILL.md) |
| Draft skill PR gate | Opt-in eval-gated draft skill PRs; default OFF | [`draft-skill-pr.md`](draft-skill-pr.md) |
| Durable jobs | Long work outlives the session; lease, heartbeat, one worker per job | [`durable-jobs.md`](durable-jobs.md) |
| Eliminate waste | A hop, retry, or duplicate tool does not change the next decision | [`eliminate-waste.md`](eliminate-waste.md) |
| Eval-parity fixtures | Cross-host CE policy fixture suite | [`eval-parity-fixtures.md`](eval-parity-fixtures.md) |
| Evolving playbook | Helpful/harmful counters and delta updates on heuristics | [`evolving-playbook.md`](evolving-playbook.md) |
| Explicit staging | `set -e`; stage named paths only; never `git commit -a` | [`explicit-staging.md`](explicit-staging.md) |
| Explore | Build a cited project knowledge base from repos, OpenAPI, docs, and connectors into the user-owned overlay | [`../skills/explore/SKILL.md`](../skills/explore/SKILL.md) |
| External reflection | Notes grounded only in tests, CI, or doctor | [`external-reflection.md`](external-reflection.md) |
| Fix bug class | Reporter names one path; repair owned-path class + version-hop matrix | [`fix-bug-class.md`](fix-bug-class.md) |
| FreeToken | Optional standalone local MoE companion (`:1919`); never CE-installed; not OmniRoute | [`../skills/local-runtimes/references/freetoken.md`](../skills/local-runtimes/references/freetoken.md) · guide (repo-only `chaos-engine/skills/local-runtimes/references/freetoken.md`) |
| Gemini quota wait | Gemini 429/UI grey-out; one-shot wait then resume | [`gemini-quota-wait.md`](gemini-quota-wait.md) |
| GenAI spans | Local OpenTelemetry GenAI invoke_agent and execute_tool spans | [`genai-spans.md`](genai-spans.md) |
| Harness eval suite | Capability + regression pass@k gate for chaos-engine changes | [`harness-eval-suite.md`](harness-eval-suite.md) |
| Harness learn | Tune git-tracked harness from traces; never user-home skill copies | [`harness-learn.md`](harness-learn.md) |
| Heal route | Install drifted, wiped runtime, missing core, or unhealthy doctor fix-next | [`heal-route.md`](heal-route.md) |
| Host parity / GAP-EXIT2 | Host deny fidelity differs (Grok, Copilot, Cursor, OpenCode). Antigravity denies with decision=deny; Stop is decision=continue on exit 0. | [`host-parity-matrix.md`](host-parity-matrix.md) |
| ICM Architect | Design/restructure ICM workspaces (advisory companion) | [`icm-architect.md`](icm-architect.md) |
| Insight extract | Success/failure pair insights with ExpeL vote lifecycle | [`insight-extract.md`](insight-extract.md) |
| Job applications | Channel routing for that same apply job: email, LinkedIn, and ATS. Same send authority | [`addons.md`](addons.md) |
| Job apply | Research, gate, and cover draft for one application. Send authority is outbound-send.md | [`addons.md`](addons.md) |
| Job search | Search for jobs: two-channel discovery, eligibility filter, End-key scroll, share-profile gate | [`addons.md`](addons.md) |
| Learn from external harnesses | Deep pass over one external harness: inventory the local registry, map each idea, and file a ticket | [`../skills/learn-from-external-harnesses/SKILL.md`](../skills/learn-from-external-harnesses/SKILL.md) |
| Learn traces | Portable /learn map-reduce-verify; host TUI optional | [`learn-traces.md`](learn-traces.md) |
| Local OpenAI-compat | Optional Ollama / LM Studio / llamacpp OpenAI-compat peers; never CE-installed; not OmniRoute/FreeToken plugins | [`../skills/local-runtimes/references/local-openai-compat.md`](../skills/local-runtimes/references/local-openai-compat.md) · guide (repo-only `chaos-engine/skills/local-runtimes/references/local-openai-compat.md`) |
| Memory provenance | Origin + trust on learned items; quarantine untrusted until verified | [`memory-provenance.md`](memory-provenance.md) |
| Meta-optimize | Periodic offline review of shared logs; not continuous | [`meta-optimize.md`](meta-optimize.md) |
| Mobile testing | Android or iOS UI tests: probe the host, then locators, deep links, permissions, and reset | [`../skills/mobile-testing/SKILL.md`](../skills/mobile-testing/SKILL.md) |
| No proxy | A task would install or wrap a traffic proxy; never install one | [`no-proxy.md`](no-proxy.md) |
| OmniRoute | Optional local transport; never required for canonical workflows | [`../skills/local-runtimes/references/omniroute.md`](../skills/local-runtimes/references/omniroute.md) |
| Outbound send | Draft only unless a recorded standing send permission names the channel and the shared gate passes | [`outbound-send.md`](outbound-send.md) |
| Pre-done self-review | Before Done, sign-off, or handoff: rules reconciled, gaps cite rule + alternative, views match the table | [`../skills/pre-done-self-review/SKILL.md`](../skills/pre-done-self-review/SKILL.md) |
| Prefer CLI over MCP | CLI when both exist; `gh` when configured; no default GitHub MCP | [`prefer-cli-over-mcp.md`](prefer-cli-over-mcp.md) |
| Profile slow installs | Install/upgrade times creep across dirs; profile_installs.py | [`profile-slow-installs.md`](profile-slow-installs.md) |
| Prompt evolution | Prompt or skill text accepted only after a passing harness eval report | [`prompt-evolution.md`](prompt-evolution.md) |
| Public landing | Calling card or product landing page for humans, search, and agents; not a second policy | [`public-landing.md`](public-landing.md) |
| Research receipt | Before implementation mutation; triage scales depth | [`research-receipt.md`](research-receipt.md) |
| Retrieve-first | A store can shorten discovery; one bounded attempt | [`retrieve-first.md`](retrieve-first.md) |
| Script-first | Multi-hop mechanical transforms belong in a script, not a tool chain | [`script-first.md`](script-first.md) |
| Security audit | Audit a repository we own; load the body on demand | [`../skills/security-audit/SKILL.md`](../skills/security-audit/SKILL.md) |
| Self-improve | Learning Session dual-track harness + product observations | [`../skills/self-improve/SKILL.md`](../skills/self-improve/SKILL.md) |
| Self-improve master plan | Next-wave self-improve roadmap + Top 10 (post-Learning Session Stop gate); profile may extend under `profiles/<product>/references/` | [`self-improve-master-plan.md`](self-improve-master-plan.md) |
| Self-modify | Replace a state-local harness body only after the eval suite, keeping an archive | [`self-modify.md`](self-modify.md) |
| Significance capture | Mid-session friction marks only; Learning Session drain | [`significance-capture.md`](significance-capture.md) |
| Silent verify | Check/Stop green must add zero context; fail with one line | [`silent-verify.md`](silent-verify.md) |
| Skill compress audit | Propose-only SKILL.md bloat audit; never auto-apply | [`skill-compress-audit.md`](skill-compress-audit.md) |
| Static-analysis ACTION_REQUIRED gate | Any ≥medium static-analysis ACTION_REQUIRED (any category) == unit red; never arm auto-merge on it | [`static-analysis-gate.md`](static-analysis-gate.md) |
| Technical presentations | Plan, build, refactor, or review a technical talk or training deck; never remove slide content | [`../skills/technical-presentations/SKILL.md`](../skills/technical-presentations/SKILL.md) |
| Test engineering | Test analysis, coverage evidence, flake triage, and ISO 29119 reports | [`../skills/test-engineering/SKILL.md`](../skills/test-engineering/SKILL.md) |
| Test environment setup | Web, grid, mobile, or API test host: read-only doctor, then ask before any install | [`../skills/test-env-setup/SKILL.md`](../skills/test-env-setup/SKILL.md) |
| Tip-churn preflight | Before push: B607, README inventory, Memory content_hash; batch micro-fixes | [`tip-churn-preflight.md`](tip-churn-preflight.md) |
| Token budget modes | Choose or override ultra-lean / balanced / deep context spend | [`token-budget-modes.md`](token-budget-modes.md) |
| UI delivery | User-visible UI change: red-then-green e2e, measured geometry, viewport x theme matrix, CI coverage gap | [`ui-delivery.md`](ui-delivery.md) |
| Web E2E automation | Web end-to-end tests: locators, network faults, Playwright, and Selenium BiDi | [`../skills/web-e2e-automation/SKILL.md`](../skills/web-e2e-automation/SKILL.md) |
| Windows mobile start | Windows emulator and Appium start: bounded checks, fail-loud Linux tools, per-command MSYS2 path conversion | [`windows-mobile-start.md`](windows-mobile-start.md) |
| Workflow induction | Repeated successful step windows; skill publish behind the eval suite | [`workflow-induction.md`](workflow-induction.md) |
| Zero-LLM catalog | Prefer doctor/repair/script paths before opening chat discovery | [`zero-llm-catalog.md`](zero-llm-catalog.md) |

Load **one** row when the core router points here; return to the core skill after
the deliverable.
