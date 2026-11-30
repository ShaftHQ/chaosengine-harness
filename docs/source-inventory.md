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
| argparse | stdlib | 8,11,13,15,23,25,27,28,37,46,47,53,64,71,85,87,91,95,96,98,103,108,110,113,118,119,122,132,134,142,143,145,147,150,153,154,161,162,169,171,175,181,183,184,185,186,187,193,202,204,205,206,207,208,209,210,212,213,214,215,217,218,220,221 | required | all | python | runtime | fails closed |
| array | stdlib | 13 | required | all | python | runtime | fails closed |
| ast | stdlib | 39,78,101,119,212 | required | all | python | runtime | fails closed |
| atexit | stdlib | 27,28,53 | required | all | python | runtime | fails closed |
| base64 | stdlib | 27,28,53,126,180,199,210 | required | all | python | runtime | fails closed |
| binascii | stdlib | 180 | required | all | python | runtime | fails closed |
| bisect | stdlib | 224 | required | all | python | runtime | fails closed |
| calendar | stdlib | 163 | required | all | python | runtime | fails closed |
| collections | stdlib | 27,28,39,45,144,149,167,178,185,198,202 | required | all | python | runtime | fails closed |
| concurrent | stdlib | 19,27,28 | required | all | python | runtime | fails closed |
| contextlib | stdlib | 27,28,39,42,45,50,53,60,61,103,115,126,142,145,147,160,185,189,220 | required | all | python | runtime | fails closed |
| contextvars | stdlib | 101 | required | all | python | runtime | fails closed |
| copy | stdlib | 164 | required | all | python | runtime | fails closed |
| ctypes | stdlib | 27,28,88,103,126,142,168,190,217 | required | all | python | runtime | fails closed |
| dataclasses | stdlib | 42,71,133,134,155 | required | all | python | runtime | fails closed |
| datetime | stdlib | 27,28,47,51,53,67,98,103,120,126,139,143,144,170,179,220 | required | all | python | runtime | fails closed |
| difflib | stdlib | 10,13,22,78,205 | required | all | python | runtime | fails closed |
| email | stdlib | 27,28 | required | all | python | runtime | fails closed |
| errno | stdlib | 44,61,103,126 | required | all | python | runtime | fails closed |
| fcntl | stdlib | 43,54,61,103,106,115,145,189 | required | all | python | runtime | fails closed |
| fnmatch | stdlib | 13,27,28,101,180 | required | all | python | runtime | fails closed |
| functools | stdlib | 155,160 | required | all | python | runtime | fails closed |
| glob | stdlib | 13,101 | required | all | python | runtime | fails closed |
| grp | stdlib | 220 | required | all | python | runtime | fails closed |
| hashlib | stdlib | 7,8,11,13,21,27,28,37,39,42,47,51,53,61,64,67,71,83,85,92,93,96,101,103,110,113,120,122,126,132,139,145,147,158,163,164,171,181,184,189,192,194,196,197,199,204,205,212,220,221 | required | all | python | runtime | fails closed |
| hmac | stdlib | 47,101,126 | required | all | python | runtime | fails closed |
| html | stdlib | 16,20,22,165 | required | all | python | runtime | fails closed |
| importlib | stdlib | 9,10,12,13,24,27,28,29,30,31,36,37,38,39,41,42,43,44,45,47,49,50,52,53,55,57,61,63,66,67,72,74,76,80,84,88,97,100,102,103,105,108,122,125,126,127,128,129,130,132,143,145,147,149,152,153,154,157,158,160,167,168,174,175,176,182,185,188,190,192,193,194,205,208,210,211,212,216,221 | required | all | python | runtime | fails closed |
| inspect | stdlib | 45,53,152 | required | all | python | runtime | fails closed |
| io | stdlib | 27,28,39,41,44,45,158 | required | all | python | runtime | fails closed |
| json | stdlib | 8,10,11,13,15,19,20,21,22,23,24,25,27,28,33,37,39,42,44,45,46,47,48,50,51,53,60,61,62,63,64,67,71,74,75,83,84,85,87,89,93,96,97,98,101,103,107,108,110,112,113,115,118,119,120,122,123,124,126,132,133,136,139,140,142,143,144,145,146,147,149,150,151,154,155,157,158,159,161,162,163,164,165,166,167,168,169,171,175,180,181,183,184,186,187,189,191,193,194,196,198,199,201,202,204,205,206,207,208,209,210,211,212,214,215,217,218,220,221,222,223,225 | required | all | python | runtime | fails closed |
| math | stdlib | 10,13,16,22,103 | required | all | python | runtime | fails closed |
| msvcrt | stdlib | 43,54,61,103,106,115,145,189 | required | all | python | runtime | fails closed |
| multiprocessing | stdlib | 155 | required | all | python | runtime | fails closed |
| ntpath | stdlib | 101 | required | all | python | runtime | fails closed |
| os | stdlib | 10,13,19,26,27,28,32,37,39,42,44,45,46,47,50,51,53,59,60,61,62,63,83,85,88,90,91,92,94,101,103,108,114,115,116,120,121,124,126,133,134,135,136,138,139,142,143,145,147,148,149,152,155,157,158,163,168,170,172,175,177,180,182,183,184,185,189,191,193,196,197,199,200,202,203,205,206,210,217,220,221,223,225 | required | all | python | runtime | fails closed |
| pathlib | stdlib | 4,7,8,9,10,11,12,13,14,15,19,20,21,22,23,24,25,26,27,28,32,36,37,38,39,41,42,44,45,46,47,49,50,51,52,53,60,61,62,63,64,66,67,68,71,72,74,75,76,79,80,82,83,84,85,87,88,89,90,91,92,93,94,95,96,97,98,100,101,102,103,108,110,111,112,113,114,115,116,117,118,119,120,122,123,124,125,126,131,132,133,134,135,136,137,138,139,140,142,143,144,145,146,147,148,149,150,152,153,154,155,157,158,159,160,161,162,163,164,165,166,167,168,169,170,171,172,173,174,175,178,179,180,181,182,183,184,185,186,187,188,189,190,191,192,193,194,195,196,197,198,199,200,201,202,204,205,206,207,208,209,210,211,212,213,216,217,220,221,222,223,224,225 | required | all | python | runtime | fails closed |
| platform | stdlib | 27,28,88,103,124,126,202,217 | required | all | python | runtime | fails closed |
| posixpath | stdlib | 39,101,189 | required | all | python | runtime | fails closed |
| pwd | stdlib | 220 | required | all | python | runtime | fails closed |
| queue | stdlib | 61 | required | all | python | runtime | fails closed |
| random | stdlib | 34 | required | all | python | runtime | fails closed |
| re | stdlib | 5,10,13,16,19,20,21,22,23,24,25,26,27,28,33,34,37,39,42,44,45,47,50,51,53,60,61,62,63,65,66,68,70,71,73,74,77,78,79,81,82,83,84,88,89,91,92,93,95,96,97,99,101,103,107,109,110,113,115,116,119,120,122,123,126,132,139,140,141,142,143,144,145,147,148,149,150,153,158,161,164,166,167,168,171,173,175,177,178,179,180,181,183,184,186,187,189,192,193,196,198,202,203,204,207,209,212,213,220,221,222,223,224,225 | required | all | python | runtime | fails closed |
| runpy | stdlib | 27,28,32,40,44,53,56,104,175,195,221 | required | all | python | runtime | fails closed |
| secrets | stdlib | 47,53,61,101,103,126,158,163,189 | required | all | python | runtime | fails closed |
| shlex | stdlib | 13,27,28,37,39,47,50,101,103,126,195,199,220 | required | all | python | runtime | fails closed |
| shutil | stdlib | 13,19,20,25,27,28,32,39,53,57,60,61,63,64,85,88,91,103,107,108,114,115,120,126,133,138,142,148,155,157,167,168,180,189,193,199,205,208,212,214,215,218,220,221 | required | all | python | runtime | fails closed |
| signal | stdlib | 27,28,53,142,190,220 | required | all | python | runtime | fails closed |
| socket | stdlib | 27,28,88,142,206,210,211 | required | all | python | runtime | fails closed |
| sqlite3 | stdlib | 97,103,126,152,153,158,175,189,191,195 | required | all | python | runtime | fails closed |
| ssl | stdlib | 27,28,103 | required | all | python | runtime | fails closed |
| stat | stdlib | 60,61,101,103,114,120,126,199,220 | required | all | python | runtime | fails closed |
| statistics | stdlib | 10 | required | all | python | runtime | fails closed |
| struct | stdlib | 10,22 | required | all | python | runtime | fails closed |
| subprocess | stdlib | 10,13,19,20,27,28,32,37,39,50,51,53,57,58,60,61,64,74,79,85,88,90,91,94,97,101,103,107,108,111,114,115,120,126,139,142,145,147,148,149,155,158,164,166,167,168,175,180,185,187,189,193,203,205,211,212,217,220,221 | required | all | python | runtime | fails closed |
| sys | stdlib | 8,9,11,12,13,14,15,19,23,25,26,27,28,32,36,37,39,41,43,44,45,46,47,48,50,53,57,59,60,61,64,67,72,74,76,79,80,83,85,86,87,88,91,92,93,95,98,101,103,107,108,111,117,118,119,126,127,130,133,136,138,140,142,143,145,147,149,151,152,153,155,157,158,160,162,163,164,165,166,167,168,169,173,175,178,180,183,185,187,189,192,193,195,199,200,201,203,205,206,208,209,210,211,212,213,214,215,217,218,220,221,222,223,224,225 | required | all | python | runtime | fails closed |
| tarfile | stdlib | 27,28,103,158 | required | all | python | runtime | fails closed |
| tempfile | stdlib | 10,13,20,27,28,39,44,47,50,53,57,60,95,101,115,120,145,148,158,168,189,208,220,221 | required | all | python | runtime | fails closed |
| textwrap | stdlib | 27,28,78,88 | required | all | python | runtime | fails closed |
| threading | stdlib | 27,28,42,61,145,168,220 | required | all | python | runtime | fails closed |
| time | stdlib | 13,27,28,37,42,44,46,50,51,53,60,61,85,101,103,108,110,115,120,122,132,142,145,146,150,154,155,161,162,163,164,166,168,183,184,189,193,195,204,205,220,221 | required | all | python | runtime | fails closed |
| tomllib | stdlib | 93,115,133,148,149,158 | required | all | python | runtime | fails closed |
| traceback | stdlib | 27,28,136 | required | all | python | runtime | fails closed |
| types | stdlib | 27,28,42,53,160,208 | required | all | python | runtime | fails closed |
| typing | stdlib | 1,2,3,4,5,6,7,16,17,18,20,21,24,25,33,34,35,42,66,68,69,71,74,75,77,78,79,80,81,82,90,93,96,101,108,110,112,113,120,122,132,142,146,148,150,154,155,156,157,161,171,175,180,181,184,185,186,187,189,196,204,219,220 | required | all | python | runtime | fails closed |
| unicodedata | stdlib | 8,10,15 | required | all | python | runtime | fails closed |
| urllib | stdlib | 17,20,27,28,39,53,61,63,79,88,93,101,103,145,168,180,189,198,208,214,215,218,220,222,223,225 | required | all | python | runtime | fails closed |
| uuid | stdlib | 142 | required | all | python | runtime | fails closed |
| wave | stdlib | 10 | required | all | python | runtime | fails closed |
| winreg | stdlib | 60,103 | required | all | python | runtime | fails closed |
| xml | stdlib | 11,22 | required | all | python | runtime | fails closed |
| zipfile | stdlib | 10,11,22,27,31,53,103,139 | required | all | python | runtime | fails closed |
| files | path index for the rows above | 1=addons/design-skills/rules/avatar_likeness_gate.py 2=addons/design-skills/rules/cms_block_identity.py 3=addons/design-skills/rules/design_fix_loop.py 4=addons/design-skills/rules/no_probe_live.py 5=addons/design-skills/rules/orchestrator_pre_publish.py 6=addons/design-skills/rules/preview_at_real_width.py 7=addons/design-skills/rules/web_ui_gate.py 8=addons/design-skills/scripts/brief_contract.py 9=addons/design-skills/scripts/craft_qc.py 10=addons/design-skills/scripts/craft_qc_pkg/engine.py 11=addons/design-skills/scripts/deck_audit.py 12=addons/design-skills/scripts/design_qc.py 13=addons/design-skills/scripts/design_qc_pkg/engine.py 14=addons/design-skills/scripts/design_round.py 15=addons/design-skills/scripts/glyph_coverage.py 16=addons/design-skills/scripts/hosted_cms_gates.py 17=addons/design-skills/scripts/hosted_cms_live.py 18=addons/design-skills/scripts/human_cue.py 19=addons/design-skills/scripts/linkcheck.py 20=addons/design-skills/scripts/liveseo_gates.py 21=addons/design-skills/scripts/motion_graphics_gate.py 22=addons/design-skills/scripts/surface_qc.py 23=addons/design-skills/scripts/title_scope_gate.py 24=addons/design-skills/scripts/uncaptioned_speech.py 25=addons/design-skills/scripts/watch_pack.py 26=addons/job-search/scripts/check_abstraction.py 27=bootstrap.py 28=bootstrap_parts/00.py 29=bootstrap_parts/03.py 30=bootstrap_parts/05.py 31=bootstrap_parts/06.py 32=chaosengine_harness.py 33=evals/code_evaluators.py 34=evals/error_analysis.py 35=evals/guard_replay.py 36=hooks/_part_loader.py 37=hooks/delegation_gate.py 38=hooks/guard.py 39=hooks/guard_parts/00.py 40=hooks/guard_parts/02.py 41=hooks/kernel.py 42=hooks/kernel_parts/00.py 43=hooks/kernel_parts/01.py 44=hooks/launch.py 45=hooks/lifecycle.py 46=hooks/receipt_shim.py 47=hooks/reflection.py 48=hooks/repeat_reminder.py 49=hooks/retrieve_justification.py 50=hooks/retrieve_justification_parts/00.py 51=hooks/session_scratch.py 52=install.py 53=install_parts/00.py 54=install_parts/01.py 55=install_parts/02.py 56=install_parts/04.py 57=install_parts/05.py 58=install_parts/06.py 59=install_parts/08.py 60=packs/java/installer.py 61=packs/java/maven_tools.py 62=packs/shaft/detect.py 63=packs/shaft/sync.py 64=references/details/likeness_record_train.py 65=rules/consent_stops.py 66=rules/delegation_cycle.py 67=rules/ethics_check.py 68=rules/evidence_compose.py 69=rules/gate_proven_red.py 70=rules/mega_pr.py 71=rules/memory_full_dump.py 72=rules/operation_boundary.py 73=rules/operation_boundary_pkg/parser.py 74=rules/operation_boundary_pkg/policy.py 75=rules/pdca_cap.py 76=rules/pre_done_bridge.py 77=rules/public_facts.py 78=rules/quality_gate_tests.py 79=rules/remote_credential_guard.py 80=rules/status_board.py 81=rules/verify_dropped.py 82=rules/worker_budget.py 83=runtime/addon_catalog.py 84=runtime/architect_intake.py 85=runtime/backups_watch.py 86=runtime/bot_paste.py 87=runtime/ce_brief.py 88=runtime/ce_ui.py 89=runtime/ceremony_tier.py 90=runtime/client_name_scrub.py 91=runtime/commit_identity.py 92=runtime/common.py 93=runtime/conformance.py 94=runtime/consumer_mode.py 95=runtime/content_scan_preflight.py 96=runtime/context_rot.py 97=runtime/corpus_split.py 98=runtime/deep_research.py 99=runtime/delegate_return.py 100=runtime/delete_guard.py 101=runtime/delete_guard_parts/00.py 102=runtime/dependencies.py 103=runtime/dependencies_parts/00.py 104=runtime/dependencies_parts/01.py 105=runtime/dependencies_parts/02.py 106=runtime/dependencies_parts/03.py 107=runtime/dod.py 108=runtime/draft_skill_pr.py 109=runtime/enhancement_disposition.py 110=runtime/external_reflection.py 111=runtime/force_push_approve.py 112=runtime/gate_fail_closed.py 113=runtime/genai_spans.py 114=runtime/git_hooks.py 115=runtime/grok_lean_config.py 116=runtime/grok_model_load.py 117=runtime/handoff_receipt.py 118=runtime/harness_index.py 119=runtime/harness_map.py 120=runtime/harness_mindset.py 121=runtime/headless_review.py 122=runtime/heuristics.py 123=runtime/honesty.py 124=runtime/hook_surfaces.py 125=runtime/hosts.py 126=runtime/hosts_parts/00.py 127=runtime/hosts_parts/02.py 128=runtime/hosts_parts/03.py 129=runtime/hosts_parts/05.py 130=runtime/hosts_parts/06.py 131=runtime/identity_md.py 132=runtime/insight_extract.py 133=runtime/install_config.py 134=runtime/install_options.py 135=runtime/installer_ux/corners.py 136=runtime/installer_ux/errors.py 137=runtime/installer_ux/preview.py 138=runtime/installer_ux/wizard.py 139=runtime/instruction_mode.py 140=runtime/intent_converge.py 141=runtime/issue_repository.py 142=runtime/jobs.py 143=runtime/learn_traces.py 144=runtime/learn_traces_mrv.py 145=runtime/learning.py 146=runtime/learning_counters.py 147=runtime/learning_session.py 148=runtime/live_task.py 149=runtime/mcp_policy.py 150=runtime/memory_provenance.py 151=runtime/memory_save.py 152=runtime/mempalace_fast_mine.py 153=runtime/mempalace_privacy.py 154=runtime/meta_optimize.py 155=runtime/mobile_retro.py 156=runtime/moving_channel_pin.py 157=runtime/official_self_heal.py 158=runtime/overlay_match.py 159=runtime/owner_gate.py 160=runtime/pack_binding.py 161=runtime/phase_ledger.py 162=runtime/plan_cli.py 163=runtime/plan_gate.py 164=runtime/plan_model.py 165=runtime/plan_render.py 166=runtime/plan_sticky.py 167=runtime/pre_done_review.py 168=runtime/prerequisites.py 169=runtime/profile_installs.py 170=runtime/progress_log.py 171=runtime/prompt_evolve.py 172=runtime/radio_silence.py 173=runtime/requirements_file.py 174=runtime/retrieve.py 175=runtime/retrieve_parts/00.py 176=runtime/retrieve_parts/01.py 177=runtime/review_packet.py 178=runtime/rules_source.py 179=runtime/sdlc_flows.py 180=runtime/secret_guard.py 181=runtime/self_modify.py 182=runtime/session_logs.py 183=runtime/session_token_usage.py 184=runtime/significance.py 185=runtime/silent_verify.py 186=runtime/skill_compress_audit.py 187=runtime/state_bundle.py 188=runtime/stores.py 189=runtime/stores_parts/00.py 190=runtime/stores_parts/01.py 191=runtime/stores_parts/02.py 192=runtime/supply_chain.py 193=runtime/task_ledger.py 194=runtime/token_economy.py 195=runtime/tool_output_store.py 196=runtime/trace_recorder.py 197=runtime/unchanged_turns.py 198=runtime/update_check.py 199=runtime/user_layer.py 200=runtime/user_paths.py 201=runtime/verify_turn.py 202=runtime/wake_pack.py 203=runtime/windows_py_shim.py 204=runtime/workflow_induce.py 205=runtime/worktree_overlay.py 206=skills/local-agency/scripts/assert_parent_rog_shell.py 207=skills/local-agency/scripts/design_turn_gate.py 208=skills/local-agency/scripts/dispatch.py 209=skills/local-agency/scripts/executor_brief.py 210=skills/local-agency/scripts/require_rog_freetoken.py 211=skills/local-agency/scripts/tests/test_assert_parent_rog_shell.py 212=skills/local-agency/scripts/tip_preflight.py 213=skills/local-agency/scripts/worker_ce_entry.py 214=skills/local-runtimes/scripts/colibri/probe.py 215=skills/local-runtimes/scripts/freetoken/probe.py 216=skills/local-runtimes/scripts/local-coding-delegate/hardware_probe.py 217=skills/local-runtimes/scripts/local-coding-delegate/probe_hardware.py 218=skills/local-runtimes/scripts/local-openai-compat/probe.py 219=skills/local-runtimes/scripts/omniroute/proof.py 220=skills/local-runtimes/scripts/omniroute/runner.py 221=tool.py 222=vendor/icm-architect/skills/icm-architect/scripts/index.py 223=vendor/icm-architect/skills/icm-architect/scripts/links.py 224=vendor/icm-architect/skills/icm-architect/scripts/quotes.py 225=vendor/icm-architect/skills/icm-architect/scripts/viz.py | required | all | python | runtime | fails closed |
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

