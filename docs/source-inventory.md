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
| argparse | stdlib | 8,10,11,13,21,23,26,27,35,44,45,51,61,68,79,80,84,88,89,91,96,101,103,106,111,112,115,125,127,131,132,134,136,139,142,143,150,151,158,160,164,170,172,173,174,175,176,182,190,192,193,194,195,196,197,198,200,201,202,203,205,206,208,209 | required | all | python | runtime | fails closed |
| array | stdlib | 11 | required | all | python | runtime | fails closed |
| ast | stdlib | 37,73,94,112,200 | required | all | python | runtime | fails closed |
| atexit | stdlib | 26,27,51 | required | all | python | runtime | fails closed |
| base64 | stdlib | 26,27,51,119,169,188,198 | required | all | python | runtime | fails closed |
| binascii | stdlib | 169 | required | all | python | runtime | fails closed |
| bisect | stdlib | 212 | required | all | python | runtime | fails closed |
| calendar | stdlib | 152 | required | all | python | runtime | fails closed |
| collections | stdlib | 26,27,37,43,133,138,156,167,174,187,190 | required | all | python | runtime | fails closed |
| concurrent | stdlib | 17,26,27 | required | all | python | runtime | fails closed |
| contextlib | stdlib | 26,27,37,40,43,48,51,57,58,96,108,119,131,134,136,149,174,178,208 | required | all | python | runtime | fails closed |
| contextvars | stdlib | 94 | required | all | python | runtime | fails closed |
| copy | stdlib | 153 | required | all | python | runtime | fails closed |
| ctypes | stdlib | 26,27,81,96,119,131,157,179,205 | required | all | python | runtime | fails closed |
| dataclasses | stdlib | 40,68,126,127,144 | required | all | python | runtime | fails closed |
| datetime | stdlib | 26,27,45,49,51,64,91,96,113,119,128,132,133,159,168,208 | required | all | python | runtime | fails closed |
| difflib | stdlib | 9,11,20,73,193 | required | all | python | runtime | fails closed |
| email | stdlib | 26,27 | required | all | python | runtime | fails closed |
| errno | stdlib | 42,58,96,119 | required | all | python | runtime | fails closed |
| fcntl | stdlib | 41,52,58,96,99,108,134,178 | required | all | python | runtime | fails closed |
| fnmatch | stdlib | 11,26,27,94,169 | required | all | python | runtime | fails closed |
| functools | stdlib | 144,149 | required | all | python | runtime | fails closed |
| glob | stdlib | 11,94 | required | all | python | runtime | fails closed |
| grp | stdlib | 208 | required | all | python | runtime | fails closed |
| hashlib | stdlib | 7,8,10,11,19,26,27,35,37,40,45,49,51,58,61,64,68,78,79,85,86,89,94,96,103,106,113,115,119,125,128,134,136,147,152,153,160,170,173,178,181,183,185,186,188,192,193,200,208,209 | required | all | python | runtime | fails closed |
| hmac | stdlib | 45,94,119 | required | all | python | runtime | fails closed |
| html | stdlib | 14,18,20,154 | required | all | python | runtime | fails closed |
| importlib | stdlib | 9,11,22,26,27,28,29,30,35,37,40,41,42,43,45,48,51,53,55,58,60,63,64,69,71,75,81,90,96,98,101,115,119,120,121,122,123,125,132,134,136,138,141,142,143,146,147,149,156,157,164,165,171,174,179,181,182,183,193,196,198,199,200,204,209 | required | all | python | runtime | fails closed |
| inspect | stdlib | 43,51,141 | required | all | python | runtime | fails closed |
| io | stdlib | 26,27,37,42,43,147 | required | all | python | runtime | fails closed |
| json | stdlib | 8,9,10,11,13,17,18,19,20,21,22,23,26,27,32,35,37,40,42,43,44,45,46,48,49,51,57,58,59,60,61,64,68,69,70,78,79,80,82,86,89,90,91,94,96,100,101,103,105,106,108,111,112,113,115,116,117,119,125,126,128,129,131,132,133,134,135,136,138,139,140,143,144,146,147,148,150,151,152,153,154,155,156,157,158,160,164,169,170,172,173,175,176,178,180,182,183,185,187,188,190,192,193,194,195,196,197,198,199,200,202,203,205,206,208,209,210,211,213 | required | all | python | runtime | fails closed |
| math | stdlib | 9,11,14,20,96 | required | all | python | runtime | fails closed |
| msvcrt | stdlib | 41,52,58,96,99,108,134,178 | required | all | python | runtime | fails closed |
| multiprocessing | stdlib | 144 | required | all | python | runtime | fails closed |
| ntpath | stdlib | 94 | required | all | python | runtime | fails closed |
| os | stdlib | 9,11,17,24,25,26,27,31,35,37,40,42,43,44,45,48,49,51,57,58,59,60,78,79,81,83,84,85,87,94,96,101,107,108,109,113,114,117,119,126,127,128,131,132,134,136,137,138,141,144,146,147,152,157,159,161,164,166,169,171,172,173,174,178,180,182,185,186,188,189,190,191,193,194,198,205,208,209,211,213 | required | all | python | runtime | fails closed |
| pathlib | stdlib | 4,7,8,9,10,11,12,13,17,18,19,20,21,22,23,24,25,26,27,31,35,36,37,39,40,42,43,44,45,47,48,49,50,51,57,58,59,60,61,63,64,65,68,69,70,71,74,75,77,78,79,80,81,82,83,84,85,86,87,88,89,90,91,93,94,95,96,101,103,104,105,106,107,108,109,110,111,112,113,115,116,117,118,119,124,125,126,127,128,129,131,132,133,134,135,136,137,138,139,141,142,143,144,146,147,148,149,150,151,152,153,154,155,156,157,158,159,160,161,162,163,164,167,168,169,170,171,172,173,174,175,176,177,178,179,180,181,182,183,184,185,186,187,188,189,190,192,193,194,195,196,197,198,199,200,201,204,205,208,209,210,211,212,213 | required | all | python | runtime | fails closed |
| platform | stdlib | 26,27,81,96,117,119,190,205 | required | all | python | runtime | fails closed |
| posixpath | stdlib | 37,94,178 | required | all | python | runtime | fails closed |
| pwd | stdlib | 208 | required | all | python | runtime | fails closed |
| queue | stdlib | 58 | required | all | python | runtime | fails closed |
| random | stdlib | 33 | required | all | python | runtime | fails closed |
| re | stdlib | 5,9,11,14,17,18,19,20,21,22,23,24,25,26,27,32,33,35,37,40,42,43,45,48,49,51,57,58,59,60,62,63,65,67,68,69,72,73,74,76,77,78,81,82,84,85,86,88,89,90,92,94,96,100,102,103,106,108,109,112,113,115,116,119,125,128,129,130,131,132,133,134,136,137,138,139,142,147,150,153,155,156,157,160,162,164,166,167,168,169,170,172,173,175,176,178,181,182,185,187,190,191,192,195,197,200,201,208,209,210,211,212,213 | required | all | python | runtime | fails closed |
| runpy | stdlib | 26,27,31,38,42,51,54,97,164,184,209 | required | all | python | runtime | fails closed |
| secrets | stdlib | 45,51,58,94,96,119,147,152,178 | required | all | python | runtime | fails closed |
| shlex | stdlib | 11,26,27,35,37,45,48,94,96,119,184,188,208 | required | all | python | runtime | fails closed |
| shutil | stdlib | 11,17,18,23,26,27,31,37,51,55,57,58,60,61,79,81,84,96,100,101,107,108,113,119,126,131,137,144,146,156,157,169,178,182,188,193,196,200,202,203,206,208,209 | required | all | python | runtime | fails closed |
| signal | stdlib | 26,27,51,131,179,208 | required | all | python | runtime | fails closed |
| socket | stdlib | 26,27,81,131,194,198,199 | required | all | python | runtime | fails closed |
| sqlite3 | stdlib | 90,96,119,141,142,147,164,178,180,184 | required | all | python | runtime | fails closed |
| ssl | stdlib | 26,27,96 | required | all | python | runtime | fails closed |
| stat | stdlib | 57,58,94,96,107,113,119,188,208 | required | all | python | runtime | fails closed |
| statistics | stdlib | 9 | required | all | python | runtime | fails closed |
| struct | stdlib | 9,20 | required | all | python | runtime | fails closed |
| subprocess | stdlib | 9,11,17,18,26,27,31,35,37,48,49,51,55,56,57,58,61,69,74,79,81,83,84,87,90,94,96,100,101,104,107,108,113,119,128,131,134,136,137,138,144,147,153,155,156,157,164,169,174,176,178,182,191,193,199,200,205,208,209 | required | all | python | runtime | fails closed |
| sys | stdlib | 8,10,11,12,13,17,21,23,24,25,26,27,31,35,37,41,42,43,44,45,46,48,51,55,57,58,61,64,69,71,74,75,78,79,80,81,84,85,86,88,91,94,96,100,101,104,110,111,112,119,120,123,126,129,131,132,134,136,138,140,141,142,144,146,147,149,151,152,153,154,155,156,157,158,162,164,167,169,172,174,176,178,181,182,184,188,189,191,193,194,196,197,198,199,200,201,202,203,205,206,208,209,210,211,212,213 | required | all | python | runtime | fails closed |
| tarfile | stdlib | 26,27,96,147 | required | all | python | runtime | fails closed |
| tempfile | stdlib | 9,11,18,26,27,37,42,45,48,51,55,57,88,94,108,113,134,137,147,157,178,196,208,209 | required | all | python | runtime | fails closed |
| textwrap | stdlib | 26,27,73,81 | required | all | python | runtime | fails closed |
| threading | stdlib | 26,27,40,58,134,157,208 | required | all | python | runtime | fails closed |
| time | stdlib | 11,26,27,35,40,42,44,48,49,51,57,58,79,94,96,101,103,108,113,115,125,131,134,135,139,143,144,150,151,152,153,155,157,172,173,178,182,184,192,193,208,209 | required | all | python | runtime | fails closed |
| tomllib | stdlib | 86,108,126,137,138,147 | required | all | python | runtime | fails closed |
| traceback | stdlib | 26,27 | required | all | python | runtime | fails closed |
| types | stdlib | 26,27,40,51,149,196 | required | all | python | runtime | fails closed |
| typing | stdlib | 1,2,3,4,5,6,7,14,15,16,18,19,22,23,32,33,34,40,63,65,66,68,69,70,72,73,74,75,76,77,83,86,89,94,101,103,105,106,113,115,125,131,135,137,139,143,144,145,146,150,160,164,169,170,173,174,175,176,178,185,192,207,208 | required | all | python | runtime | fails closed |
| unicodedata | stdlib | 8,9,13 | required | all | python | runtime | fails closed |
| urllib | stdlib | 15,18,26,27,37,51,58,60,74,81,86,94,96,134,157,169,178,187,196,202,203,206,208,210,211,213 | required | all | python | runtime | fails closed |
| uuid | stdlib | 131 | required | all | python | runtime | fails closed |
| wave | stdlib | 9 | required | all | python | runtime | fails closed |
| winreg | stdlib | 57,96 | required | all | python | runtime | fails closed |
| xml | stdlib | 10,20 | required | all | python | runtime | fails closed |
| zipfile | stdlib | 9,10,20,26,30,51,96,128 | required | all | python | runtime | fails closed |
| files | path index for the rows above | 1=addons/design-skills/rules/avatar_likeness_gate.py 2=addons/design-skills/rules/cms_block_identity.py 3=addons/design-skills/rules/design_fix_loop.py 4=addons/design-skills/rules/no_probe_live.py 5=addons/design-skills/rules/orchestrator_pre_publish.py 6=addons/design-skills/rules/preview_at_real_width.py 7=addons/design-skills/rules/web_ui_gate.py 8=addons/design-skills/scripts/brief_contract.py 9=addons/design-skills/scripts/craft_qc.py 10=addons/design-skills/scripts/deck_audit.py 11=addons/design-skills/scripts/design_qc.py 12=addons/design-skills/scripts/design_round.py 13=addons/design-skills/scripts/glyph_coverage.py 14=addons/design-skills/scripts/hosted_cms_gates.py 15=addons/design-skills/scripts/hosted_cms_live.py 16=addons/design-skills/scripts/human_cue.py 17=addons/design-skills/scripts/linkcheck.py 18=addons/design-skills/scripts/liveseo_gates.py 19=addons/design-skills/scripts/motion_graphics_gate.py 20=addons/design-skills/scripts/surface_qc.py 21=addons/design-skills/scripts/title_scope_gate.py 22=addons/design-skills/scripts/uncaptioned_speech.py 23=addons/design-skills/scripts/watch_pack.py 24=addons/job-search/job-apply/scripts/check_abstraction.py 25=addons/job-search/job-search/scripts/check_abstraction.py 26=bootstrap.py 27=bootstrap_parts/00.py 28=bootstrap_parts/03.py 29=bootstrap_parts/05.py 30=bootstrap_parts/06.py 31=chaosengine_harness.py 32=evals/code_evaluators.py 33=evals/error_analysis.py 34=evals/guard_replay.py 35=hooks/delegation_gate.py 36=hooks/guard.py 37=hooks/guard_parts/00.py 38=hooks/guard_parts/02.py 39=hooks/kernel.py 40=hooks/kernel_parts/00.py 41=hooks/kernel_parts/01.py 42=hooks/launch.py 43=hooks/lifecycle.py 44=hooks/receipt_shim.py 45=hooks/reflection.py 46=hooks/repeat_reminder.py 47=hooks/retrieve_justification.py 48=hooks/retrieve_justification_parts/00.py 49=hooks/session_scratch.py 50=install.py 51=install_parts/00.py 52=install_parts/01.py 53=install_parts/02.py 54=install_parts/04.py 55=install_parts/05.py 56=install_parts/06.py 57=packs/java/installer.py 58=packs/java/maven_tools.py 59=packs/shaft/detect.py 60=packs/shaft/sync.py 61=references/details/likeness_record_train.py 62=rules/consent_stops.py 63=rules/delegation_cycle.py 64=rules/ethics_check.py 65=rules/evidence_compose.py 66=rules/gate_proven_red.py 67=rules/mega_pr.py 68=rules/memory_full_dump.py 69=rules/operation_boundary.py 70=rules/pdca_cap.py 71=rules/pre_done_bridge.py 72=rules/public_facts.py 73=rules/quality_gate_tests.py 74=rules/remote_credential_guard.py 75=rules/status_board.py 76=rules/verify_dropped.py 77=rules/worker_budget.py 78=runtime/addon_catalog.py 79=runtime/backups_watch.py 80=runtime/ce_brief.py 81=runtime/ce_ui.py 82=runtime/ceremony_tier.py 83=runtime/client_name_scrub.py 84=runtime/commit_identity.py 85=runtime/common.py 86=runtime/conformance.py 87=runtime/consumer_mode.py 88=runtime/content_scan_preflight.py 89=runtime/context_rot.py 90=runtime/corpus_split.py 91=runtime/deep_research.py 92=runtime/delegate_return.py 93=runtime/delete_guard.py 94=runtime/delete_guard_parts/00.py 95=runtime/dependencies.py 96=runtime/dependencies_parts/00.py 97=runtime/dependencies_parts/01.py 98=runtime/dependencies_parts/02.py 99=runtime/dependencies_parts/03.py 100=runtime/dod.py 101=runtime/draft_skill_pr.py 102=runtime/enhancement_disposition.py 103=runtime/external_reflection.py 104=runtime/force_push_approve.py 105=runtime/gate_fail_closed.py 106=runtime/genai_spans.py 107=runtime/git_hooks.py 108=runtime/grok_lean_config.py 109=runtime/grok_model_load.py 110=runtime/handoff_receipt.py 111=runtime/harness_index.py 112=runtime/harness_map.py 113=runtime/harness_mindset.py 114=runtime/headless_review.py 115=runtime/heuristics.py 116=runtime/honesty.py 117=runtime/hook_surfaces.py 118=runtime/hosts.py 119=runtime/hosts_parts/00.py 120=runtime/hosts_parts/02.py 121=runtime/hosts_parts/03.py 122=runtime/hosts_parts/05.py 123=runtime/hosts_parts/06.py 124=runtime/identity_md.py 125=runtime/insight_extract.py 126=runtime/install_config.py 127=runtime/install_options.py 128=runtime/instruction_mode.py 129=runtime/intent_converge.py 130=runtime/issue_repository.py 131=runtime/jobs.py 132=runtime/learn_traces.py 133=runtime/learn_traces_mrv.py 134=runtime/learning.py 135=runtime/learning_counters.py 136=runtime/learning_session.py 137=runtime/live_task.py 138=runtime/mcp_policy.py 139=runtime/memory_provenance.py 140=runtime/memory_save.py 141=runtime/mempalace_fast_mine.py 142=runtime/mempalace_privacy.py 143=runtime/meta_optimize.py 144=runtime/mobile_retro.py 145=runtime/moving_channel_pin.py 146=runtime/official_self_heal.py 147=runtime/overlay_match.py 148=runtime/owner_gate.py 149=runtime/pack_binding.py 150=runtime/phase_ledger.py 151=runtime/plan_cli.py 152=runtime/plan_gate.py 153=runtime/plan_model.py 154=runtime/plan_render.py 155=runtime/plan_sticky.py 156=runtime/pre_done_review.py 157=runtime/prerequisites.py 158=runtime/profile_installs.py 159=runtime/progress_log.py 160=runtime/prompt_evolve.py 161=runtime/radio_silence.py 162=runtime/requirements_file.py 163=runtime/retrieve.py 164=runtime/retrieve_parts/00.py 165=runtime/retrieve_parts/01.py 166=runtime/review_packet.py 167=runtime/rules_source.py 168=runtime/sdlc_flows.py 169=runtime/secret_guard.py 170=runtime/self_modify.py 171=runtime/session_logs.py 172=runtime/session_token_usage.py 173=runtime/significance.py 174=runtime/silent_verify.py 175=runtime/skill_compress_audit.py 176=runtime/state_bundle.py 177=runtime/stores.py 178=runtime/stores_parts/00.py 179=runtime/stores_parts/01.py 180=runtime/stores_parts/02.py 181=runtime/supply_chain.py 182=runtime/task_ledger.py 183=runtime/token_economy.py 184=runtime/tool_output_store.py 185=runtime/trace_recorder.py 186=runtime/unchanged_turns.py 187=runtime/update_check.py 188=runtime/user_layer.py 189=runtime/user_paths.py 190=runtime/wake_pack.py 191=runtime/windows_py_shim.py 192=runtime/workflow_induce.py 193=runtime/worktree_overlay.py 194=skills/local-agency/scripts/assert_parent_rog_shell.py 195=skills/local-agency/scripts/design_turn_gate.py 196=skills/local-agency/scripts/dispatch.py 197=skills/local-agency/scripts/executor_brief.py 198=skills/local-agency/scripts/require_rog_freetoken.py 199=skills/local-agency/scripts/tests/test_assert_parent_rog_shell.py 200=skills/local-agency/scripts/tip_preflight.py 201=skills/local-agency/scripts/worker_ce_entry.py 202=skills/local-runtimes/scripts/colibri/probe.py 203=skills/local-runtimes/scripts/freetoken/probe.py 204=skills/local-runtimes/scripts/local-coding-delegate/hardware_probe.py 205=skills/local-runtimes/scripts/local-coding-delegate/probe_hardware.py 206=skills/local-runtimes/scripts/local-openai-compat/probe.py 207=skills/local-runtimes/scripts/omniroute/proof.py 208=skills/local-runtimes/scripts/omniroute/runner.py 209=tool.py 210=vendor/icm-architect/skills/icm-architect/scripts/index.py 211=vendor/icm-architect/skills/icm-architect/scripts/links.py 212=vendor/icm-architect/skills/icm-architect/scripts/quotes.py 213=vendor/icm-architect/skills/icm-architect/scripts/viz.py | required | all | python | runtime | fails closed |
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

