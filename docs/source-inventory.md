# Source inventory

Generated from the source tree. Do not hand-edit the delimited blocks. Refresh with `python3 scripts/ci/validate_chaos_engine_readme.py --write`.

## Reference: source-derived inventory

Repository validators parse the delimited blocks in this section. Keep each
block, and the heading directly above it, unchanged.

## OmniRoute decision-quality evidence

Transparent side-by-side results from the free OmniRoute walking skeleton
(#5522 / #5465). Values below are generated from the committed aggregate and
are published regardless of positive, neutral, negative, or inconclusive
outcome.

<!-- evidence:omniroute-calibration:start -->
This section is generated from
[`decision-quality-calibration.aggregate.json`](evidence/decision-quality-calibration.aggregate.json).
Do not hand-edit the numbers; refresh with
`python3 scripts/ci/validate_chaos_engine_readme.py --write`.

Label: **directional walking skeleton** (n=12/12 observed/planned trials).
This is not a Harbor 95% CI powered pilot.

| Field | Value |
| --- | --- |
| Gate verdict | NO |
| Gate reason | correctness did not beat control |
| Correctness delta (treatment - control) | 0.0 |
| Models used | nvidia/nemotron-3-ultra-550b-a55b |
| Preferred model | agy/gemini-3.7-flash-high |
| Tasks | diagnosis-failure-trace, repair-regression-test, delivery-focused-proof |
| Status | complete |

| Metric | control | chaos-engine |
| --- | --- | --- |
| `correctness` | 0.0 | 0.0 |
| `tokens` | 351.6666666666667 | 371.1666666666667 |
| `latency_seconds` | 24.54195623733055 | 36.893572025665584 |
| `external_run_minutes` | UNAVAILABLE | UNAVAILABLE |
| `actions` | 1.0 | 1.0 |
| `retries` | 0.0 | 0.0 |
| `cost_usd` | UNAVAILABLE | UNAVAILABLE |
| `variance` | 0.0 | 0.0 |

Methodology and final report:
[decision-quality-calibration.md](evidence/decision-quality-calibration.md),
[decision-quality-report.md](evidence/decision-quality-report.md).
Missing telemetry remains the literal `UNAVAILABLE` (never `0`).
<!-- evidence:omniroute-calibration:end -->

## Source-derived inventory

These tables are generated from the dependency manifest, Python imports, skill
catalogs, lifecycle event registry, and host capability map. Their text remains
usable without Mermaid; unknown source entries fail the inventory validator.

### Prerequisites

<!-- inventory:prerequisites:start -->
| Item | Purpose | Source of truth | Status | Platforms | Provisioner | Owner | Failure behavior |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Latest stable Python | Run bootstrap, installer, kernel, and tools without old-runtime defects. | install.ps1; install.sh; dependencies.json | managed | Windows, Linux, macOS | uv managed Python | user account | install stops before activation |
| PowerShell or POSIX shell | Launch the reviewed bootstrap wrapper. | install.ps1; install.sh | required | platform native | operating system | consumer environment | bootstrap does not start |
| curl or wget | Download immutable source on POSIX. | install.sh | required on POSIX | Linux, macOS | operator | consumer environment | download fails closed |
| Node.js, npm, and npx | Provision Memory, Context7 CLI, and plugin MCP runtimes. | dependencies.json; hooks/launch.js | managed | Windows, Linux, macOS | platform standard provider | user account | install stops before activation |
| network | Resolve source and provision a fresh or upgraded generation. | bootstrap.py; runtime/dependencies.py | required for fresh install or upgrade | Windows, Linux, macOS | operator | prior verified generation remains active |
| Git, managed Temurin JDK 25+, and managed Apache Maven | Build optional Maven Tools MCP cache when ambient JDK/Maven are missing. | dependencies.json; install.py; runtime/hosts.py | optional and managed with `--with-maven-tools` | Windows, Linux, macOS | managed Temurin/Maven cache plus upstream Maven wrapper | receipt-owned shared cache | optional component reports absent |
<!-- inventory:prerequisites:end -->

### Python Libraries

<!-- inventory:python-libraries:start -->
| Item | Purpose | Source of truth | Status | Platforms | Provisioner | Owner | Failure behavior |
| --- | --- | --- | --- | --- | --- | --- | --- |
| argparse | stdlib | 8,10,11,13,21,23,27,28,36,45,46,52,62,69,81,82,86,90,91,93,98,103,105,108,113,114,117,127,129,133,134,136,138,141,144,145,152,153,160,162,166,172,174,175,176,177,178,184,192,194,195,196,197,198,199,200,202,203,204,205,207,208,210,211 | required | all | python | runtime | fails closed |
| array | stdlib | 11 | required | all | python | runtime | fails closed |
| ast | stdlib | 38,74,96,114,202 | required | all | python | runtime | fails closed |
| atexit | stdlib | 27,28,52 | required | all | python | runtime | fails closed |
| base64 | stdlib | 27,28,52,121,171,190,200 | required | all | python | runtime | fails closed |
| binascii | stdlib | 171 | required | all | python | runtime | fails closed |
| bisect | stdlib | 214 | required | all | python | runtime | fails closed |
| calendar | stdlib | 154 | required | all | python | runtime | fails closed |
| collections | stdlib | 27,28,38,44,135,140,158,169,176,189,192 | required | all | python | runtime | fails closed |
| concurrent | stdlib | 17,27,28 | required | all | python | runtime | fails closed |
| contextlib | stdlib | 27,28,38,41,44,49,52,58,59,98,110,121,133,136,138,151,176,180,210 | required | all | python | runtime | fails closed |
| contextvars | stdlib | 96 | required | all | python | runtime | fails closed |
| copy | stdlib | 155 | required | all | python | runtime | fails closed |
| ctypes | stdlib | 27,28,83,98,121,133,159,181,207 | required | all | python | runtime | fails closed |
| dataclasses | stdlib | 41,69,128,129,146 | required | all | python | runtime | fails closed |
| datetime | stdlib | 27,28,46,50,52,65,93,98,115,121,130,134,135,161,170,210 | required | all | python | runtime | fails closed |
| difflib | stdlib | 9,11,20,74,195 | required | all | python | runtime | fails closed |
| email | stdlib | 27,28 | required | all | python | runtime | fails closed |
| errno | stdlib | 43,59,98,121 | required | all | python | runtime | fails closed |
| fcntl | stdlib | 42,53,59,98,101,110,136,180 | required | all | python | runtime | fails closed |
| fnmatch | stdlib | 11,27,28,96,171 | required | all | python | runtime | fails closed |
| functools | stdlib | 146,151 | required | all | python | runtime | fails closed |
| glob | stdlib | 11,96 | required | all | python | runtime | fails closed |
| grp | stdlib | 210 | required | all | python | runtime | fails closed |
| hashlib | stdlib | 7,8,10,11,19,27,28,36,38,41,46,50,52,59,62,65,69,79,81,87,88,91,96,98,105,108,115,117,121,127,130,136,138,149,154,155,162,172,175,180,183,185,187,188,190,194,195,202,210,211 | required | all | python | runtime | fails closed |
| hmac | stdlib | 46,96,121 | required | all | python | runtime | fails closed |
| html | stdlib | 14,18,20,156 | required | all | python | runtime | fails closed |
| importlib | stdlib | 9,11,22,24,25,27,28,29,30,31,36,38,41,42,43,44,46,49,52,54,56,59,61,64,65,70,72,76,80,83,92,98,100,103,117,121,122,123,124,125,127,134,136,138,140,143,144,145,148,149,151,158,159,166,167,173,176,181,183,184,185,195,198,200,201,202,206,211 | required | all | python | runtime | fails closed |
| inspect | stdlib | 44,52,143 | required | all | python | runtime | fails closed |
| io | stdlib | 27,28,38,43,44,149 | required | all | python | runtime | fails closed |
| json | stdlib | 8,9,10,11,13,17,18,19,20,21,22,23,27,28,33,36,38,41,43,44,45,46,47,49,50,52,58,59,60,61,62,65,69,70,71,79,80,81,82,84,88,91,92,93,96,98,102,103,105,107,108,110,113,114,115,117,118,119,121,127,128,130,131,133,134,135,136,137,138,140,141,142,145,146,148,149,150,152,153,154,155,156,157,158,159,160,162,166,171,172,174,175,177,178,180,182,184,185,187,189,190,192,194,195,196,197,198,199,200,201,202,204,205,207,208,210,211,212,213,215 | required | all | python | runtime | fails closed |
| math | stdlib | 9,11,14,20,98 | required | all | python | runtime | fails closed |
| msvcrt | stdlib | 42,53,59,98,101,110,136,180 | required | all | python | runtime | fails closed |
| multiprocessing | stdlib | 146 | required | all | python | runtime | fails closed |
| ntpath | stdlib | 96 | required | all | python | runtime | fails closed |
| os | stdlib | 9,11,17,26,27,28,32,36,38,41,43,44,45,46,49,50,52,58,59,60,61,79,81,83,85,86,87,89,96,98,103,109,110,111,115,116,119,121,128,129,130,133,134,136,138,139,140,143,146,148,149,154,159,161,163,166,168,171,173,174,175,176,180,182,184,187,188,190,191,192,193,195,196,200,207,210,211,213,215 | required | all | python | runtime | fails closed |
| pathlib | stdlib | 4,7,8,9,10,11,12,13,17,18,19,20,21,22,23,24,25,26,27,28,32,36,37,38,40,41,43,44,45,46,48,49,50,51,52,58,59,60,61,62,64,65,66,69,70,71,72,75,76,78,79,80,81,82,83,84,85,86,87,88,89,90,91,92,93,95,96,97,98,103,105,106,107,108,109,110,111,112,113,114,115,117,118,119,120,121,126,127,128,129,130,131,133,134,135,136,137,138,139,140,141,143,144,145,146,148,149,150,151,152,153,154,155,156,157,158,159,160,161,162,163,164,165,166,169,170,171,172,173,174,175,176,177,178,179,180,181,182,183,184,185,186,187,188,189,190,191,192,194,195,196,197,198,199,200,201,202,203,206,207,210,211,212,213,214,215 | required | all | python | runtime | fails closed |
| platform | stdlib | 27,28,83,98,119,121,192,207 | required | all | python | runtime | fails closed |
| posixpath | stdlib | 38,96,180 | required | all | python | runtime | fails closed |
| pwd | stdlib | 210 | required | all | python | runtime | fails closed |
| queue | stdlib | 59 | required | all | python | runtime | fails closed |
| random | stdlib | 34 | required | all | python | runtime | fails closed |
| re | stdlib | 5,9,11,14,17,18,19,20,21,22,23,26,27,28,33,34,36,38,41,43,44,46,49,50,52,58,59,60,61,63,64,66,68,69,70,73,74,75,77,78,79,80,83,84,86,87,88,90,91,92,94,96,98,102,104,105,108,110,111,114,115,117,118,121,127,130,131,132,133,134,135,136,138,139,140,141,144,149,152,155,157,158,159,162,164,166,168,169,170,171,172,174,175,177,178,180,183,184,187,189,192,193,194,197,199,202,203,210,211,212,213,214,215 | required | all | python | runtime | fails closed |
| runpy | stdlib | 27,28,32,39,43,52,55,99,166,186,211 | required | all | python | runtime | fails closed |
| secrets | stdlib | 46,52,59,96,98,121,149,154,180 | required | all | python | runtime | fails closed |
| shlex | stdlib | 11,27,28,36,38,46,49,96,98,121,186,190,210 | required | all | python | runtime | fails closed |
| shutil | stdlib | 11,17,18,23,27,28,32,38,52,56,58,59,61,62,81,83,86,98,102,103,109,110,115,121,128,133,139,146,148,158,159,171,180,184,190,195,198,202,204,205,208,210,211 | required | all | python | runtime | fails closed |
| signal | stdlib | 27,28,52,133,181,210 | required | all | python | runtime | fails closed |
| socket | stdlib | 27,28,83,133,196,200,201 | required | all | python | runtime | fails closed |
| sqlite3 | stdlib | 92,98,121,143,144,149,166,180,182,186 | required | all | python | runtime | fails closed |
| ssl | stdlib | 27,28,98 | required | all | python | runtime | fails closed |
| stat | stdlib | 58,59,96,98,109,115,121,190,210 | required | all | python | runtime | fails closed |
| statistics | stdlib | 9 | required | all | python | runtime | fails closed |
| struct | stdlib | 9,20 | required | all | python | runtime | fails closed |
| subprocess | stdlib | 9,11,17,18,27,28,32,36,38,49,50,52,56,57,58,59,62,70,75,81,83,85,86,89,92,96,98,102,103,106,109,110,115,121,130,133,136,138,139,140,146,149,155,157,158,159,166,171,176,178,180,184,193,195,201,202,207,210,211 | required | all | python | runtime | fails closed |
| sys | stdlib | 8,10,11,12,13,17,21,23,26,27,28,32,36,38,42,43,44,45,46,47,49,52,56,58,59,62,65,70,72,75,76,79,81,82,83,86,87,88,90,93,96,98,102,103,106,112,113,114,121,122,125,128,131,133,134,136,138,140,142,143,144,146,148,149,151,153,154,155,156,157,158,159,160,164,166,169,171,174,176,178,180,183,184,186,190,191,193,195,196,198,199,200,201,202,203,204,205,207,208,210,211,212,213,214,215 | required | all | python | runtime | fails closed |
| tarfile | stdlib | 27,28,98,149 | required | all | python | runtime | fails closed |
| tempfile | stdlib | 9,11,18,27,28,38,43,46,49,52,56,58,90,96,110,115,136,139,149,159,180,198,210,211 | required | all | python | runtime | fails closed |
| textwrap | stdlib | 27,28,74,83 | required | all | python | runtime | fails closed |
| threading | stdlib | 27,28,41,59,136,159,210 | required | all | python | runtime | fails closed |
| time | stdlib | 11,27,28,36,41,43,45,49,50,52,58,59,81,96,98,103,105,110,115,117,127,133,136,137,141,145,146,152,153,154,155,157,159,174,175,180,184,186,194,195,210,211 | required | all | python | runtime | fails closed |
| tomllib | stdlib | 88,110,128,139,140,149 | required | all | python | runtime | fails closed |
| traceback | stdlib | 27,28 | required | all | python | runtime | fails closed |
| types | stdlib | 27,28,41,52,151,198 | required | all | python | runtime | fails closed |
| typing | stdlib | 1,2,3,4,5,6,7,14,15,16,18,19,22,23,33,34,35,41,64,66,67,69,70,71,73,74,75,76,77,78,85,88,91,96,103,105,107,108,115,117,127,133,137,139,141,145,146,147,148,152,162,166,171,172,175,176,177,178,180,187,194,209,210 | required | all | python | runtime | fails closed |
| unicodedata | stdlib | 8,9,13 | required | all | python | runtime | fails closed |
| urllib | stdlib | 15,18,27,28,38,52,59,61,75,83,88,96,98,136,159,171,180,189,198,204,205,208,210,212,213,215 | required | all | python | runtime | fails closed |
| uuid | stdlib | 133 | required | all | python | runtime | fails closed |
| wave | stdlib | 9 | required | all | python | runtime | fails closed |
| winreg | stdlib | 58,98 | required | all | python | runtime | fails closed |
| xml | stdlib | 10,20 | required | all | python | runtime | fails closed |
| zipfile | stdlib | 9,10,20,27,31,52,98,130 | required | all | python | runtime | fails closed |
| files | path index for the rows above | 1=addons/design-skills/rules/avatar_likeness_gate.py 2=addons/design-skills/rules/cms_block_identity.py 3=addons/design-skills/rules/design_fix_loop.py 4=addons/design-skills/rules/no_probe_live.py 5=addons/design-skills/rules/orchestrator_pre_publish.py 6=addons/design-skills/rules/preview_at_real_width.py 7=addons/design-skills/rules/web_ui_gate.py 8=addons/design-skills/scripts/brief_contract.py 9=addons/design-skills/scripts/craft_qc.py 10=addons/design-skills/scripts/deck_audit.py 11=addons/design-skills/scripts/design_qc.py 12=addons/design-skills/scripts/design_round.py 13=addons/design-skills/scripts/glyph_coverage.py 14=addons/design-skills/scripts/hosted_cms_gates.py 15=addons/design-skills/scripts/hosted_cms_live.py 16=addons/design-skills/scripts/human_cue.py 17=addons/design-skills/scripts/linkcheck.py 18=addons/design-skills/scripts/liveseo_gates.py 19=addons/design-skills/scripts/motion_graphics_gate.py 20=addons/design-skills/scripts/surface_qc.py 21=addons/design-skills/scripts/title_scope_gate.py 22=addons/design-skills/scripts/uncaptioned_speech.py 23=addons/design-skills/scripts/watch_pack.py 24=addons/job-search/job-apply/scripts/check_abstraction.py 25=addons/job-search/job-search/scripts/check_abstraction.py 26=addons/job-search/scripts/check_abstraction.py 27=bootstrap.py 28=bootstrap_parts/00.py 29=bootstrap_parts/03.py 30=bootstrap_parts/05.py 31=bootstrap_parts/06.py 32=chaosengine_harness.py 33=evals/code_evaluators.py 34=evals/error_analysis.py 35=evals/guard_replay.py 36=hooks/delegation_gate.py 37=hooks/guard.py 38=hooks/guard_parts/00.py 39=hooks/guard_parts/02.py 40=hooks/kernel.py 41=hooks/kernel_parts/00.py 42=hooks/kernel_parts/01.py 43=hooks/launch.py 44=hooks/lifecycle.py 45=hooks/receipt_shim.py 46=hooks/reflection.py 47=hooks/repeat_reminder.py 48=hooks/retrieve_justification.py 49=hooks/retrieve_justification_parts/00.py 50=hooks/session_scratch.py 51=install.py 52=install_parts/00.py 53=install_parts/01.py 54=install_parts/02.py 55=install_parts/04.py 56=install_parts/05.py 57=install_parts/06.py 58=packs/java/installer.py 59=packs/java/maven_tools.py 60=packs/shaft/detect.py 61=packs/shaft/sync.py 62=references/details/likeness_record_train.py 63=rules/consent_stops.py 64=rules/delegation_cycle.py 65=rules/ethics_check.py 66=rules/evidence_compose.py 67=rules/gate_proven_red.py 68=rules/mega_pr.py 69=rules/memory_full_dump.py 70=rules/operation_boundary.py 71=rules/pdca_cap.py 72=rules/pre_done_bridge.py 73=rules/public_facts.py 74=rules/quality_gate_tests.py 75=rules/remote_credential_guard.py 76=rules/status_board.py 77=rules/verify_dropped.py 78=rules/worker_budget.py 79=runtime/addon_catalog.py 80=runtime/architect_intake.py 81=runtime/backups_watch.py 82=runtime/ce_brief.py 83=runtime/ce_ui.py 84=runtime/ceremony_tier.py 85=runtime/client_name_scrub.py 86=runtime/commit_identity.py 87=runtime/common.py 88=runtime/conformance.py 89=runtime/consumer_mode.py 90=runtime/content_scan_preflight.py 91=runtime/context_rot.py 92=runtime/corpus_split.py 93=runtime/deep_research.py 94=runtime/delegate_return.py 95=runtime/delete_guard.py 96=runtime/delete_guard_parts/00.py 97=runtime/dependencies.py 98=runtime/dependencies_parts/00.py 99=runtime/dependencies_parts/01.py 100=runtime/dependencies_parts/02.py 101=runtime/dependencies_parts/03.py 102=runtime/dod.py 103=runtime/draft_skill_pr.py 104=runtime/enhancement_disposition.py 105=runtime/external_reflection.py 106=runtime/force_push_approve.py 107=runtime/gate_fail_closed.py 108=runtime/genai_spans.py 109=runtime/git_hooks.py 110=runtime/grok_lean_config.py 111=runtime/grok_model_load.py 112=runtime/handoff_receipt.py 113=runtime/harness_index.py 114=runtime/harness_map.py 115=runtime/harness_mindset.py 116=runtime/headless_review.py 117=runtime/heuristics.py 118=runtime/honesty.py 119=runtime/hook_surfaces.py 120=runtime/hosts.py 121=runtime/hosts_parts/00.py 122=runtime/hosts_parts/02.py 123=runtime/hosts_parts/03.py 124=runtime/hosts_parts/05.py 125=runtime/hosts_parts/06.py 126=runtime/identity_md.py 127=runtime/insight_extract.py 128=runtime/install_config.py 129=runtime/install_options.py 130=runtime/instruction_mode.py 131=runtime/intent_converge.py 132=runtime/issue_repository.py 133=runtime/jobs.py 134=runtime/learn_traces.py 135=runtime/learn_traces_mrv.py 136=runtime/learning.py 137=runtime/learning_counters.py 138=runtime/learning_session.py 139=runtime/live_task.py 140=runtime/mcp_policy.py 141=runtime/memory_provenance.py 142=runtime/memory_save.py 143=runtime/mempalace_fast_mine.py 144=runtime/mempalace_privacy.py 145=runtime/meta_optimize.py 146=runtime/mobile_retro.py 147=runtime/moving_channel_pin.py 148=runtime/official_self_heal.py 149=runtime/overlay_match.py 150=runtime/owner_gate.py 151=runtime/pack_binding.py 152=runtime/phase_ledger.py 153=runtime/plan_cli.py 154=runtime/plan_gate.py 155=runtime/plan_model.py 156=runtime/plan_render.py 157=runtime/plan_sticky.py 158=runtime/pre_done_review.py 159=runtime/prerequisites.py 160=runtime/profile_installs.py 161=runtime/progress_log.py 162=runtime/prompt_evolve.py 163=runtime/radio_silence.py 164=runtime/requirements_file.py 165=runtime/retrieve.py 166=runtime/retrieve_parts/00.py 167=runtime/retrieve_parts/01.py 168=runtime/review_packet.py 169=runtime/rules_source.py 170=runtime/sdlc_flows.py 171=runtime/secret_guard.py 172=runtime/self_modify.py 173=runtime/session_logs.py 174=runtime/session_token_usage.py 175=runtime/significance.py 176=runtime/silent_verify.py 177=runtime/skill_compress_audit.py 178=runtime/state_bundle.py 179=runtime/stores.py 180=runtime/stores_parts/00.py 181=runtime/stores_parts/01.py 182=runtime/stores_parts/02.py 183=runtime/supply_chain.py 184=runtime/task_ledger.py 185=runtime/token_economy.py 186=runtime/tool_output_store.py 187=runtime/trace_recorder.py 188=runtime/unchanged_turns.py 189=runtime/update_check.py 190=runtime/user_layer.py 191=runtime/user_paths.py 192=runtime/wake_pack.py 193=runtime/windows_py_shim.py 194=runtime/workflow_induce.py 195=runtime/worktree_overlay.py 196=skills/local-agency/scripts/assert_parent_rog_shell.py 197=skills/local-agency/scripts/design_turn_gate.py 198=skills/local-agency/scripts/dispatch.py 199=skills/local-agency/scripts/executor_brief.py 200=skills/local-agency/scripts/require_rog_freetoken.py 201=skills/local-agency/scripts/tests/test_assert_parent_rog_shell.py 202=skills/local-agency/scripts/tip_preflight.py 203=skills/local-agency/scripts/worker_ce_entry.py 204=skills/local-runtimes/scripts/colibri/probe.py 205=skills/local-runtimes/scripts/freetoken/probe.py 206=skills/local-runtimes/scripts/local-coding-delegate/hardware_probe.py 207=skills/local-runtimes/scripts/local-coding-delegate/probe_hardware.py 208=skills/local-runtimes/scripts/local-openai-compat/probe.py 209=skills/local-runtimes/scripts/omniroute/proof.py 210=skills/local-runtimes/scripts/omniroute/runner.py 211=tool.py 212=vendor/icm-architect/skills/icm-architect/scripts/index.py 213=vendor/icm-architect/skills/icm-architect/scripts/links.py 214=vendor/icm-architect/skills/icm-architect/scripts/quotes.py 215=vendor/icm-architect/skills/icm-architect/scripts/viz.py | required | all | python | runtime | fails closed |
<!-- inventory:python-libraries:end -->

### Managed Dependencies

<!-- inventory:managed-dependencies:start -->
| Item | Purpose | Source of truth | Status | Platforms | Provisioner | Owner | Failure behavior |
| --- | --- | --- | --- | --- | --- | --- | --- |
| graphify | Managed commands: graphify; packages: graphifyy==0.9.123, tree-sitter-sql==0.3.13, anyio==4.16.0. | dependencies.json | required | Windows, Linux, macOS | immutable generation installer | installer receipt | repair full candidate or retain prior active generation |
| memory | Managed commands: memory, memory-mcp; packages: @aictx/memory@0.2.1. | dependencies.json | required | Windows, Linux, macOS | immutable generation installer | installer receipt | repair full candidate or retain prior active generation |
| mempalace | Managed commands: mempalace, mempalace-mcp; packages: mempalace==3.12.0, chromadb==1.5.9. | dependencies.json | required | Windows, Linux, macOS | immutable generation installer | installer receipt | repair full candidate or retain prior active generation |
| uv | Managed commands: uv; packages: uv==0.13.9. | dependencies.json | required | Windows, Linux, macOS | immutable generation installer | installer receipt | repair full candidate or retain prior active generation |
<!-- inventory:managed-dependencies:end -->

### Skills

<!-- inventory:skills:start -->
| Item | Purpose | Source of truth | Status | Platforms | Provisioner | Owner | Failure behavior |
| --- | --- | --- | --- | --- | --- | --- | --- |
| api-integration-testing | Use when testing an HTTP, event, or contract API. Delegate installed pack client syntax via route() and keep coverage, schema, and review gates here. | skills/api-integration-testing/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| architect | Use for design-level judgement: requirements, quality attributes, trade-offs, ADR, contracts, resilience, security, observability, refactor, debug, review, debt. | skills/architect/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| chaos-engine | Canonical provider-neutral skill router and working contract. Use at the start of every task, on every host, in every main thread and delegate, before discovery, planning, edits, or answering. | skills/chaos-engine/SKILL.md | required | all hosts | core or pinned vendor installer | canonical skill | required skill blocks routing; optional skill reports capability gap |
| ci-cd | Use when PR merge waits are long or CI/CD is being designed, audited, or sped up. | skills/ci-cd/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| docs-hygiene | Use when editing source-of-truth docs or status tables: three sources, Done / In progress / Not started, and live hour formulas. On demand only. | skills/docs-hygiene/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| git-cleanup | Use when a git worktree is dirty or another local branch or worktree exists. Ask before cleanup unless the session is unattended. | skills/git-cleanup/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| kanban | Use when work has several deliverables, tickets, or delegates: board, WIP 1 writer + 2 review, pull rule, Definition of Done, findings fixed or filed. | skills/kanban/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| learn-from-external-harnesses | Use when asked to scan, analyze, or learn from an external repository, skill set, or agent harness. | skills/learn-from-external-harnesses/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| local-agency | Free-first writer path. Use before a host session writer whenever a free or local model can do the item, including OpenCode on a READY local runtime. | skills/local-agency/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| local-runtimes | Use when the delegation ladder has already selected a local runtime. | skills/local-runtimes/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| mobile-testing | Use when authoring or running Android or iOS UI tests: probe the host, then apply locator, deep-link, permission, and reset patterns. | skills/mobile-testing/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| pre-done-self-review | Use before claiming Done, signing off, or handing off: reconcile every item. On demand only. | skills/pre-done-self-review/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| security-audit | Use when auditing a repository we own or designing executable security tests in that repository. An independent second pass confirms each finding. | skills/security-audit/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| self-improve | Use after final delivery for a Learning Session. Harness lessons are GitHub issues; product lessons may queue. | skills/self-improve/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| technical-presentations | Use when planning, building, or reviewing a technical talk or training deck. On demand only. | skills/technical-presentations/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| test-engineering | Use when you route test analysis, coverage evidence, flake triage, and an ISO 29119 report. | skills/test-engineering/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| test-env-setup | Use when a web, grid, mobile, or API test host needs tools: run the read-only doctor and ask before any install, pull, SDK download, or boot. | skills/test-env-setup/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| web-e2e-automation | Use when writing web end-to-end tests: locators, network faults, Playwright, and Selenium BiDi. Load one reference per turn. | skills/web-e2e-automation/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| work-item | Use when opening or rewriting a work item on any git-based SCM. Source-control agnostic; GitHub, GitLab, and Azure Boards are adapters only. | skills/work-item/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| caveman | Terse caveman voice: answer first, fluff gone, every technical fact kept. Use for /caveman, "caveman mode", "talk like caveman", "be brief", "less tokens". Stays on until "stop caveman" or "normal mode". | vendor/caveman/skills/caveman/SKILL.md | required | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| ultracave | Caveman at maximum compression: fragments, one word when one word is enough, each fact once. Invoke only with /ultracave or /caveman ultra. Stays on until "stop caveman" or "normal mode". | vendor/caveman/skills/ultracave/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| icm-architect | Design a process, idea or body of knowledge into an ICM (Interpretable Context Methodology) workspace, where folder structure is the agent architecture, or restructure an existing folder, repo or vault into one. Use for "make this an ICM", "ICM this", "build me a workspace", "structure this for agents", "map this repo", "audit this folder", "what would a change hit", a second brain, team brain or context map, or turning transcripts and research into material for lectures, scripts or docs. | vendor/icm-architect/skills/icm-architect/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| ponytail | Lazy senior dev mode: the smallest change that fully solves the task, and a reply a busy human understands in one read. Use on any coding task (writing, fixing, refactoring, reviewing, choosing dependencies) and when the user says "ponytail", "be lazy", "simplest solution", "yagni", or complains about over-engineering or bloat. Levels: lite, full (default), ultra. | vendor/ponytail/skills/ponytail/SKILL.md | required | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
<!-- inventory:skills:end -->

### Hosts

<!-- inventory:hosts:start -->
| Item | Purpose | Source of truth | Status | Platforms | Provisioner | Owner | Failure behavior |
| --- | --- | --- | --- | --- | --- | --- | --- |
| antigravity | Thin native event and JSON protocol adapter. | hooks/kernel.py; runtime/hosts.py | supported adapter | Windows, Linux, macOS | host installer | provider-neutral kernel | unsupported native events remain explicit capability gaps |
| claude | Thin native event and JSON protocol adapter. | hooks/kernel.py; runtime/hosts.py | supported adapter | Windows, Linux, macOS | host installer | provider-neutral kernel | unsupported native events remain explicit capability gaps |
| codex | Thin native event and JSON protocol adapter. | hooks/kernel.py; runtime/hosts.py | supported adapter | Windows, Linux, macOS | host installer | provider-neutral kernel | unsupported native events remain explicit capability gaps |
| copilot | Thin native event and JSON protocol adapter. | hooks/kernel.py; runtime/hosts.py | supported adapter | Windows, Linux, macOS | host installer | provider-neutral kernel | unsupported native events remain explicit capability gaps |
| cursor | Thin native event and JSON protocol adapter. | hooks/kernel.py; runtime/hosts.py | supported adapter | Windows, Linux, macOS | host installer | provider-neutral kernel | unsupported native events remain explicit capability gaps |
| gemini | Thin native event and JSON protocol adapter. | hooks/kernel.py; runtime/hosts.py | supported adapter | Windows, Linux, macOS | host installer | provider-neutral kernel | unsupported native events remain explicit capability gaps |
| grok | Thin native event and JSON protocol adapter. | hooks/kernel.py; runtime/hosts.py | supported adapter | Windows, Linux, macOS | host installer | provider-neutral kernel | unsupported native events remain explicit capability gaps |
| opencode | Thin native event and JSON protocol adapter. | hooks/kernel.py; runtime/hosts.py | supported adapter | Windows, Linux, macOS | host installer | provider-neutral kernel | unsupported native events remain explicit capability gaps |
<!-- inventory:hosts:end -->

### Lifecycle Events

<!-- inventory:lifecycle-events:start -->
| Item | Purpose | Source of truth | Status | Platforms | Provisioner | Owner | Failure behavior |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SessionStart | Normalize native input and evaluate one provider-neutral lifecycle event. | hooks/lifecycle.py; hooks/kernel.py | declared | capability-mapped hosts | generated host adapter | lifecycle kernel | missing mapping fails host parity validation |
| UserPromptSubmit | Normalize native input and evaluate one provider-neutral lifecycle event. | hooks/lifecycle.py; hooks/kernel.py | declared | capability-mapped hosts | generated host adapter | lifecycle kernel | missing mapping fails host parity validation |
| PreToolUse | Normalize native input and evaluate one provider-neutral lifecycle event. | hooks/lifecycle.py; hooks/kernel.py | declared | capability-mapped hosts | generated host adapter | lifecycle kernel | missing mapping fails host parity validation |
| PostToolUse | Normalize native input and evaluate one provider-neutral lifecycle event. | hooks/lifecycle.py; hooks/kernel.py | declared | capability-mapped hosts | generated host adapter | lifecycle kernel | missing mapping fails host parity validation |
| PostToolUseFailure | Normalize native input and evaluate one provider-neutral lifecycle event. | hooks/lifecycle.py; hooks/kernel.py | declared | capability-mapped hosts | generated host adapter | lifecycle kernel | missing mapping fails host parity validation |
| Stop | Normalize native input and evaluate one provider-neutral lifecycle event. | hooks/lifecycle.py; hooks/kernel.py | declared | capability-mapped hosts | generated host adapter | lifecycle kernel | missing mapping fails host parity validation |
| SubagentStop | Normalize native input and evaluate one provider-neutral lifecycle event. | hooks/lifecycle.py; hooks/kernel.py | declared | capability-mapped hosts | generated host adapter | lifecycle kernel | missing mapping fails host parity validation |
| PreCompact | Normalize native input and evaluate one provider-neutral lifecycle event. | hooks/lifecycle.py; hooks/kernel.py | declared | capability-mapped hosts | generated host adapter | lifecycle kernel | missing mapping fails host parity validation |
| PostCompact | Normalize native input and evaluate one provider-neutral lifecycle event. | hooks/lifecycle.py; hooks/kernel.py | declared | capability-mapped hosts | generated host adapter | lifecycle kernel | missing mapping fails host parity validation |
| SessionEnd | Normalize native input and evaluate one provider-neutral lifecycle event. | hooks/lifecycle.py; hooks/kernel.py | declared | capability-mapped hosts | generated host adapter | lifecycle kernel | missing mapping fails host parity validation |
| PreSkillShellCommand | Normalize native input and evaluate one provider-neutral lifecycle event. | hooks/lifecycle.py; hooks/kernel.py | declared | capability-mapped hosts | generated host adapter | lifecycle kernel | missing mapping fails host parity validation |
| UserPromptExpansion | Normalize native input and evaluate one provider-neutral lifecycle event. | hooks/lifecycle.py; hooks/kernel.py | declared | capability-mapped hosts | generated host adapter | lifecycle kernel | missing mapping fails host parity validation |
| PermissionRequest | Normalize native input and evaluate one provider-neutral lifecycle event. | hooks/lifecycle.py; hooks/kernel.py | declared | capability-mapped hosts | generated host adapter | lifecycle kernel | missing mapping fails host parity validation |
| Setup | Normalize native input and evaluate one provider-neutral lifecycle event. | hooks/lifecycle.py; hooks/kernel.py | declared | capability-mapped hosts | generated host adapter | lifecycle kernel | missing mapping fails host parity validation |
| InstructionsLoaded | Normalize native input and evaluate one provider-neutral lifecycle event. | hooks/lifecycle.py; hooks/kernel.py | declared | capability-mapped hosts | generated host adapter | lifecycle kernel | missing mapping fails host parity validation |
| MessageDisplay | Normalize native input and evaluate one provider-neutral lifecycle event. | hooks/lifecycle.py; hooks/kernel.py | declared | capability-mapped hosts | generated host adapter | lifecycle kernel | missing mapping fails host parity validation |
| PostToolBatch | Normalize native input and evaluate one provider-neutral lifecycle event. | hooks/lifecycle.py; hooks/kernel.py | declared | capability-mapped hosts | generated host adapter | lifecycle kernel | missing mapping fails host parity validation |
| PermissionDenied | Normalize native input and evaluate one provider-neutral lifecycle event. | hooks/lifecycle.py; hooks/kernel.py | declared | capability-mapped hosts | generated host adapter | lifecycle kernel | missing mapping fails host parity validation |
| Notification | Normalize native input and evaluate one provider-neutral lifecycle event. | hooks/lifecycle.py; hooks/kernel.py | declared | capability-mapped hosts | generated host adapter | lifecycle kernel | missing mapping fails host parity validation |
| TaskCreated | Normalize native input and evaluate one provider-neutral lifecycle event. | hooks/lifecycle.py; hooks/kernel.py | declared | capability-mapped hosts | generated host adapter | lifecycle kernel | missing mapping fails host parity validation |
| TaskCompleted | Normalize native input and evaluate one provider-neutral lifecycle event. | hooks/lifecycle.py; hooks/kernel.py | declared | capability-mapped hosts | generated host adapter | lifecycle kernel | missing mapping fails host parity validation |
| StopFailure | Normalize native input and evaluate one provider-neutral lifecycle event. | hooks/lifecycle.py; hooks/kernel.py | declared | capability-mapped hosts | generated host adapter | lifecycle kernel | missing mapping fails host parity validation |
| TeammateIdle | Normalize native input and evaluate one provider-neutral lifecycle event. | hooks/lifecycle.py; hooks/kernel.py | declared | capability-mapped hosts | generated host adapter | lifecycle kernel | missing mapping fails host parity validation |
| ConfigChange | Normalize native input and evaluate one provider-neutral lifecycle event. | hooks/lifecycle.py; hooks/kernel.py | declared | capability-mapped hosts | generated host adapter | lifecycle kernel | missing mapping fails host parity validation |
| CwdChanged | Normalize native input and evaluate one provider-neutral lifecycle event. | hooks/lifecycle.py; hooks/kernel.py | declared | capability-mapped hosts | generated host adapter | lifecycle kernel | missing mapping fails host parity validation |
| DirectoryAdded | Normalize native input and evaluate one provider-neutral lifecycle event. | hooks/lifecycle.py; hooks/kernel.py | declared | capability-mapped hosts | generated host adapter | lifecycle kernel | missing mapping fails host parity validation |
| FileChanged | Normalize native input and evaluate one provider-neutral lifecycle event. | hooks/lifecycle.py; hooks/kernel.py | declared | capability-mapped hosts | generated host adapter | lifecycle kernel | missing mapping fails host parity validation |
| WorktreeCreate | Normalize native input and evaluate one provider-neutral lifecycle event. | hooks/lifecycle.py; hooks/kernel.py | declared | capability-mapped hosts | generated host adapter | lifecycle kernel | missing mapping fails host parity validation |
| WorktreeRemove | Normalize native input and evaluate one provider-neutral lifecycle event. | hooks/lifecycle.py; hooks/kernel.py | declared | capability-mapped hosts | generated host adapter | lifecycle kernel | missing mapping fails host parity validation |
| PreModelSwitch | Normalize native input and evaluate one provider-neutral lifecycle event. | hooks/lifecycle.py; hooks/kernel.py | declared | capability-mapped hosts | generated host adapter | lifecycle kernel | missing mapping fails host parity validation |
| PostModelSwitch | Normalize native input and evaluate one provider-neutral lifecycle event. | hooks/lifecycle.py; hooks/kernel.py | declared | capability-mapped hosts | generated host adapter | lifecycle kernel | missing mapping fails host parity validation |
| Elicitation | Normalize native input and evaluate one provider-neutral lifecycle event. | hooks/lifecycle.py; hooks/kernel.py | declared | capability-mapped hosts | generated host adapter | lifecycle kernel | missing mapping fails host parity validation |
| ElicitationResult | Normalize native input and evaluate one provider-neutral lifecycle event. | hooks/lifecycle.py; hooks/kernel.py | declared | capability-mapped hosts | generated host adapter | lifecycle kernel | missing mapping fails host parity validation |
| Interrupt | Normalize native input and evaluate one provider-neutral lifecycle event. | hooks/lifecycle.py; hooks/kernel.py | declared | capability-mapped hosts | generated host adapter | lifecycle kernel | missing mapping fails host parity validation |
| PreModelRequest | Normalize native input and evaluate one provider-neutral lifecycle event. | hooks/lifecycle.py; hooks/kernel.py | declared | capability-mapped hosts | generated host adapter | lifecycle kernel | missing mapping fails host parity validation |
| PostModelRequest | Normalize native input and evaluate one provider-neutral lifecycle event. | hooks/lifecycle.py; hooks/kernel.py | declared | capability-mapped hosts | generated host adapter | lifecycle kernel | missing mapping fails host parity validation |
<!-- inventory:lifecycle-events:end -->

### External Services

<!-- inventory:external-services:start -->
| Item | Purpose | Source of truth | Status | Platforms | Provisioner | Owner | Failure behavior |
| --- | --- | --- | --- | --- | --- | --- | --- |
| GitHub API and raw content | Resolve immutable source and deliver pull requests. | bootstrap.py; work-github-playbook.md | required for remote install and delivery | network | operator credentials | GitHub and repository owner | install or delivery blocks |
| PyPI and uv package service | Provision uv, MemPalace, and Graphify packages. | dependencies.json | required when generation repair needs Python packages | network | uv | installer generation | candidate is discarded |
| npm registry | Provision project-local Memory commands. | dependencies.json | required when Memory is missing or stale | network | npm | installer generation | candidate is discarded |
| five host APIs | Run scheduled paired promotion trials. | scripts/ci/chaos_engine_promotion.py | required for promotion only | scheduled/manual CI | host credentials | promotion evaluator | promotion remains Blocked |
| ShaftHQ/shafthq.github.io | Publish companion functional documentation. | repository documentation policy | required in same delivery campaign | GitHub | documentation PR | documentation repository | campaign remains incomplete |
<!-- inventory:external-services:end -->

### Generated Assets

<!-- inventory:generated-assets:start -->
| Item | Purpose | Source of truth | Status | Platforms | Provisioner | Owner | Failure behavior |
| --- | --- | --- | --- | --- | --- | --- | --- |
| dependency generations | Immutable project-local tools and interpreters. | runtime/dependencies.py | generated | Windows, Linux, macOS | installer | receipt-owned | unselected candidate is removed; foreign content is preserved |
| active and previous pointers | Atomically select current and rollback generations. | runtime/dependencies.py | generated | Windows, Linux, macOS | installer | installer control plane | invalid pointer fails closed |
| host adapters and receipts | Install native hook, skill, plugin, and MCP projections. | runtime/hosts.py | generated and trackable | five hosts | host installer | receipt-owned | rollback restores exact prior bytes |
| Memory, MemPalace, and Graphify state | Persist canonical Memory/relations (tracked) plus derived indexes (`graphify-out/`, MemPalace palace data, `.memory` runtime). | .gitignore; runtime/hosts.py | durable Memory tracked; derived indexes untracked | project local | owned tools | project or derived single writer | doctor reports recovery-required |
| reports, caches, and evaluation receipts | Carry bounded diagnostics without transcripts or secrets. | .gitignore; chaos_engine_promotion.py | generated and never tracked | local and CI | requesting command | ephemeral evidence owner | missing evidence blocks promotion |
<!-- inventory:generated-assets:end -->

