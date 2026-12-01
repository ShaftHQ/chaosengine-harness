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
| argparse | stdlib | 8,11,13,15,23,25,27,28,37,48,49,55,66,73,87,89,94,98,99,101,106,111,113,114,117,122,123,126,136,138,146,147,149,151,154,157,158,162,178,179,186,188,192,198,200,201,202,203,204,210,220,222,223,224,225,226,227,228,230,231,232,233,235,236,239,240 | required | all | python | runtime | fails closed |
| array | stdlib | 13 | required | all | python | runtime | fails closed |
| ast | stdlib | 40,80,104,123,230 | required | all | python | runtime | fails closed |
| atexit | stdlib | 27,28,55 | required | all | python | runtime | fails closed |
| base64 | stdlib | 27,28,55,130,197,216,228 | required | all | python | runtime | fails closed |
| binascii | stdlib | 197 | required | all | python | runtime | fails closed |
| bisect | stdlib | 243 | required | all | python | runtime | fails closed |
| calendar | stdlib | 180 | required | all | python | runtime | fails closed |
| collections | stdlib | 27,28,40,42,47,106,113,148,153,184,195,202,215,220 | required | all | python | runtime | fails closed |
| concurrent | stdlib | 19,27,28 | required | all | python | runtime | fails closed |
| contextlib | stdlib | 27,28,40,44,47,52,55,62,63,106,119,130,146,149,151,177,202,206,239 | required | all | python | runtime | fails closed |
| contextvars | stdlib | 104 | required | all | python | runtime | fails closed |
| copy | stdlib | 181 | required | all | python | runtime | fails closed |
| ctypes | stdlib | 27,28,90,106,130,146,185,207,235 | required | all | python | runtime | fails closed |
| dataclasses | stdlib | 44,73,137,138,159,163,169 | required | all | python | runtime | fails closed |
| datetime | stdlib | 27,28,49,53,55,69,101,106,113,124,130,143,147,148,166,172,187,196,239 | required | all | python | runtime | fails closed |
| difflib | stdlib | 10,13,22,80,223 | required | all | python | runtime | fails closed |
| email | stdlib | 27,28 | required | all | python | runtime | fails closed |
| errno | stdlib | 46,63,106,130 | required | all | python | runtime | fails closed |
| fcntl | stdlib | 45,56,63,106,109,119,149,206 | required | all | python | runtime | fails closed |
| fnmatch | stdlib | 13,27,28,104,197 | required | all | python | runtime | fails closed |
| functools | stdlib | 159,177 | required | all | python | runtime | fails closed |
| glob | stdlib | 13,104 | required | all | python | runtime | fails closed |
| grp | stdlib | 239 | required | all | python | runtime | fails closed |
| hashlib | stdlib | 7,8,11,13,21,27,28,37,40,44,49,53,55,63,66,69,73,85,87,95,96,99,104,106,113,114,117,124,126,130,136,143,149,151,165,167,172,173,174,180,181,188,198,201,206,209,211,213,214,216,217,222,223,230,239,240 | required | all | python | runtime | fails closed |
| hmac | stdlib | 49,104,130 | required | all | python | runtime | fails closed |
| html | stdlib | 16,20,22,113,182 | required | all | python | runtime | fails closed |
| importlib | stdlib | 9,10,12,13,24,27,28,29,30,31,36,37,39,40,43,44,45,46,47,49,51,52,54,55,57,59,63,65,68,69,74,76,78,82,86,90,100,103,105,106,108,111,126,129,130,131,132,133,134,136,147,149,151,153,156,157,158,161,174,177,184,185,191,192,193,199,202,205,207,209,210,211,223,226,228,229,230,234,238,240 | required | all | python | runtime | fails closed |
| inspect | stdlib | 47,55,156 | required | all | python | runtime | fails closed |
| io | stdlib | 27,28,40,43,46,47,174 | required | all | python | runtime | fails closed |
| json | stdlib | 8,10,11,13,15,19,20,21,22,23,24,25,27,28,33,37,38,40,44,46,47,48,49,50,52,53,55,62,63,64,65,66,69,73,76,77,85,86,87,89,91,96,99,100,101,104,106,110,111,113,114,116,117,119,122,123,124,126,127,128,130,136,137,140,143,144,146,147,148,149,150,151,153,154,155,158,159,161,162,163,166,167,168,170,171,172,173,174,175,178,179,180,181,182,183,184,185,186,188,192,197,198,200,201,203,204,206,208,210,211,213,215,216,217,219,220,222,223,224,225,226,227,228,229,230,232,233,235,236,239,240,241,242,244 | required | all | python | runtime | fails closed |
| math | stdlib | 10,13,16,22,106 | required | all | python | runtime | fails closed |
| msvcrt | stdlib | 45,56,63,106,109,119,149,206 | required | all | python | runtime | fails closed |
| multiprocessing | stdlib | 159 | required | all | python | runtime | fails closed |
| ntpath | stdlib | 104 | required | all | python | runtime | fails closed |
| os | stdlib | 10,13,19,26,27,28,32,37,40,42,44,46,47,48,49,52,53,55,61,62,63,64,65,85,87,90,93,94,95,97,104,106,111,118,119,120,124,125,128,130,137,138,139,140,142,143,146,147,149,151,152,153,156,159,161,163,165,174,180,185,187,189,192,194,197,199,200,201,202,206,208,210,211,213,214,216,217,218,220,221,223,224,228,235,239,240,242,244 | required | all | python | runtime | fails closed |
| pathlib | stdlib | 4,7,8,9,10,11,12,13,14,15,19,20,21,22,23,24,25,26,27,28,32,36,37,38,39,40,42,43,44,46,47,48,49,51,52,53,54,55,62,63,64,65,66,68,69,70,73,74,76,77,78,81,82,84,85,86,87,89,90,91,92,93,94,95,96,97,98,99,100,101,103,104,105,106,111,113,114,115,116,117,118,119,120,121,122,123,124,126,127,128,129,130,135,136,137,138,139,140,141,142,143,144,146,147,148,149,150,151,152,153,154,156,157,158,159,161,162,163,165,166,167,168,169,170,171,172,173,174,175,177,178,179,180,181,182,183,184,185,186,187,188,189,190,191,192,195,196,197,198,199,200,201,202,203,204,205,206,207,208,209,210,211,212,213,214,215,216,217,218,219,220,222,223,224,225,226,227,228,229,230,231,234,235,238,239,240,241,242,243,244 | required | all | python | runtime | fails closed |
| platform | stdlib | 27,28,90,106,128,130,220,235 | required | all | python | runtime | fails closed |
| posixpath | stdlib | 40,104,206 | required | all | python | runtime | fails closed |
| pwd | stdlib | 61,239 | required | all | python | runtime | fails closed |
| queue | stdlib | 63 | required | all | python | runtime | fails closed |
| random | stdlib | 34 | required | all | python | runtime | fails closed |
| re | stdlib | 5,10,13,16,19,20,21,22,23,24,25,26,27,28,33,34,37,40,44,46,47,49,52,53,55,62,63,64,65,67,68,70,72,73,75,76,79,80,81,83,84,85,86,90,91,94,95,96,98,99,100,102,104,106,110,112,113,114,117,119,120,123,124,126,127,130,136,143,144,145,146,147,148,149,151,152,153,154,157,163,164,169,171,172,174,176,178,181,183,184,185,188,190,192,194,195,196,197,198,200,201,203,204,206,209,210,213,215,220,221,222,225,227,230,231,239,240,241,242,243,244 | required | all | python | runtime | fails closed |
| runpy | stdlib | 27,28,32,41,46,55,58,107,192,212,240 | required | all | python | runtime | fails closed |
| secrets | stdlib | 49,55,63,104,106,130,165,174,180,206 | required | all | python | runtime | fails closed |
| shlex | stdlib | 13,27,28,37,40,49,52,104,106,130,212,216,239 | required | all | python | runtime | fails closed |
| shutil | stdlib | 13,19,20,25,27,28,32,40,55,59,62,63,65,66,87,90,94,106,110,111,118,119,124,130,137,142,146,152,159,161,165,168,173,184,185,197,206,210,216,223,226,230,232,233,236,239,240 | required | all | python | runtime | fails closed |
| signal | stdlib | 27,28,55,146,207,239 | required | all | python | runtime | fails closed |
| socket | stdlib | 27,28,42,90,146,224,228,229 | required | all | python | runtime | fails closed |
| sqlite3 | stdlib | 100,106,130,156,157,174,192,206,208,211,212 | required | all | python | runtime | fails closed |
| ssl | stdlib | 27,28,106 | required | all | python | runtime | fails closed |
| stat | stdlib | 62,63,104,106,118,124,130,216,239 | required | all | python | runtime | fails closed |
| statistics | stdlib | 10 | required | all | python | runtime | fails closed |
| struct | stdlib | 10,22 | required | all | python | runtime | fails closed |
| subprocess | stdlib | 10,13,19,20,27,28,32,37,40,52,53,55,59,60,62,63,66,76,81,87,90,92,93,94,97,100,104,106,110,111,115,118,119,124,130,143,146,149,151,152,153,159,165,168,174,181,183,184,185,192,197,202,204,206,210,221,223,229,230,235,239,240 | required | all | python | runtime | fails closed |
| sys | stdlib | 8,9,11,12,13,14,15,19,23,25,26,27,28,32,36,37,40,42,43,45,46,47,48,49,50,52,55,59,61,62,63,66,69,74,76,78,81,82,85,87,88,89,90,94,95,96,98,101,104,106,110,111,115,121,122,123,130,131,134,137,140,142,144,146,147,149,151,153,155,156,157,159,161,162,168,169,174,177,179,180,181,182,183,184,185,186,190,192,195,197,200,202,204,206,209,210,212,216,218,219,221,223,224,226,227,228,229,230,231,232,233,235,236,239,240,241,242,243,244 | required | all | python | runtime | fails closed |
| tarfile | stdlib | 27,28,106,174 | required | all | python | runtime | fails closed |
| tempfile | stdlib | 10,13,20,27,28,40,46,49,52,55,59,62,98,104,119,124,149,152,174,185,206,226,239,240 | required | all | python | runtime | fails closed |
| textwrap | stdlib | 27,28,80,90 | required | all | python | runtime | fails closed |
| threading | stdlib | 27,28,44,63,149,185,239 | required | all | python | runtime | fails closed |
| time | stdlib | 13,27,28,37,42,44,46,48,52,53,55,62,63,87,104,106,111,113,114,119,124,126,136,146,149,150,154,158,159,162,165,173,178,179,180,181,183,185,200,201,206,210,212,222,223,239,240 | required | all | python | runtime | fails closed |
| tomllib | stdlib | 96,119,137,152,153,174 | required | all | python | runtime | fails closed |
| traceback | stdlib | 27,28,140 | required | all | python | runtime | fails closed |
| types | stdlib | 27,28,44,55,177,226 | required | all | python | runtime | fails closed |
| typing | stdlib | 1,2,3,4,5,6,7,16,17,18,20,21,24,25,33,34,35,44,68,70,71,73,76,77,79,80,81,82,83,84,93,96,99,104,111,113,114,116,117,124,126,136,146,150,152,154,158,159,160,161,164,166,168,169,170,171,172,173,178,188,192,197,198,201,202,203,204,206,213,222,237,239 | required | all | python | runtime | fails closed |
| unicodedata | stdlib | 8,10,15 | required | all | python | runtime | fails closed |
| urllib | stdlib | 17,20,27,28,40,55,63,65,81,90,96,104,106,113,149,169,185,197,206,215,226,232,233,236,239,241,242,244 | required | all | python | runtime | fails closed |
| uuid | stdlib | 146 | required | all | python | runtime | fails closed |
| wave | stdlib | 10 | required | all | python | runtime | fails closed |
| winreg | stdlib | 62,106,107 | required | all | python | runtime | fails closed |
| xml | stdlib | 11,22 | required | all | python | runtime | fails closed |
| zipfile | stdlib | 10,11,22,27,31,55,106,143 | required | all | python | runtime | fails closed |
| files | path index for the rows above | 1=addons/design-skills/rules/avatar_likeness_gate.py 2=addons/design-skills/rules/cms_block_identity.py 3=addons/design-skills/rules/design_fix_loop.py 4=addons/design-skills/rules/no_probe_live.py 5=addons/design-skills/rules/orchestrator_pre_publish.py 6=addons/design-skills/rules/preview_at_real_width.py 7=addons/design-skills/rules/web_ui_gate.py 8=addons/design-skills/scripts/brief_contract.py 9=addons/design-skills/scripts/craft_qc.py 10=addons/design-skills/scripts/craft_qc_pkg/engine.py 11=addons/design-skills/scripts/deck_audit.py 12=addons/design-skills/scripts/design_qc.py 13=addons/design-skills/scripts/design_qc_pkg/engine.py 14=addons/design-skills/scripts/design_round.py 15=addons/design-skills/scripts/glyph_coverage.py 16=addons/design-skills/scripts/hosted_cms_gates.py 17=addons/design-skills/scripts/hosted_cms_live.py 18=addons/design-skills/scripts/human_cue.py 19=addons/design-skills/scripts/linkcheck.py 20=addons/design-skills/scripts/liveseo_gates.py 21=addons/design-skills/scripts/motion_graphics_gate.py 22=addons/design-skills/scripts/surface_qc.py 23=addons/design-skills/scripts/title_scope_gate.py 24=addons/design-skills/scripts/uncaptioned_speech.py 25=addons/design-skills/scripts/watch_pack.py 26=addons/job-search/scripts/check_abstraction.py 27=bootstrap.py 28=bootstrap_parts/00.py 29=bootstrap_parts/03.py 30=bootstrap_parts/05.py 31=bootstrap_parts/06.py 32=chaosengine_harness.py 33=evals/code_evaluators.py 34=evals/error_analysis.py 35=evals/guard_replay.py 36=hooks/_part_loader.py 37=hooks/delegation_gate.py 38=hooks/fast_path.py 39=hooks/guard.py 40=hooks/guard_parts/00.py 41=hooks/guard_parts/02.py 42=hooks/hook_daemon.py 43=hooks/kernel.py 44=hooks/kernel_parts/00.py 45=hooks/kernel_parts/01.py 46=hooks/launch.py 47=hooks/lifecycle.py 48=hooks/receipt_shim.py 49=hooks/reflection.py 50=hooks/repeat_reminder.py 51=hooks/retrieve_justification.py 52=hooks/retrieve_justification_parts/00.py 53=hooks/session_scratch.py 54=install.py 55=install_parts/00.py 56=install_parts/01.py 57=install_parts/02.py 58=install_parts/04.py 59=install_parts/05.py 60=install_parts/06.py 61=install_parts/08.py 62=packs/java/installer.py 63=packs/java/maven_tools.py 64=packs/shaft/detect.py 65=packs/shaft/sync.py 66=references/details/likeness_record_train.py 67=rules/consent_stops.py 68=rules/delegation_cycle.py 69=rules/ethics_check.py 70=rules/evidence_compose.py 71=rules/gate_proven_red.py 72=rules/mega_pr.py 73=rules/memory_full_dump.py 74=rules/operation_boundary.py 75=rules/operation_boundary_pkg/parser.py 76=rules/operation_boundary_pkg/policy.py 77=rules/pdca_cap.py 78=rules/pre_done_bridge.py 79=rules/public_facts.py 80=rules/quality_gate_tests.py 81=rules/remote_credential_guard.py 82=rules/status_board.py 83=rules/verify_dropped.py 84=rules/worker_budget.py 85=runtime/addon_catalog.py 86=runtime/architect_intake.py 87=runtime/backups_watch.py 88=runtime/bot_paste.py 89=runtime/ce_brief.py 90=runtime/ce_ui.py 91=runtime/ceremony_tier.py 92=runtime/clean_evidence.py 93=runtime/client_name_scrub.py 94=runtime/commit_identity.py 95=runtime/common.py 96=runtime/conformance.py 97=runtime/consumer_mode.py 98=runtime/content_scan_preflight.py 99=runtime/context_rot.py 100=runtime/corpus_split.py 101=runtime/deep_research.py 102=runtime/delegate_return.py 103=runtime/delete_guard.py 104=runtime/delete_guard_parts/00.py 105=runtime/dependencies.py 106=runtime/dependencies_parts/00.py 107=runtime/dependencies_parts/01.py 108=runtime/dependencies_parts/02.py 109=runtime/dependencies_parts/03.py 110=runtime/dod.py 111=runtime/draft_skill_pr.py 112=runtime/enhancement_disposition.py 113=runtime/explore.py 114=runtime/external_reflection.py 115=runtime/force_push_approve.py 116=runtime/gate_fail_closed.py 117=runtime/genai_spans.py 118=runtime/git_hooks.py 119=runtime/grok_lean_config.py 120=runtime/grok_model_load.py 121=runtime/handoff_receipt.py 122=runtime/harness_index.py 123=runtime/harness_map.py 124=runtime/harness_mindset.py 125=runtime/headless_review.py 126=runtime/heuristics.py 127=runtime/honesty.py 128=runtime/hook_surfaces.py 129=runtime/hosts.py 130=runtime/hosts_parts/00.py 131=runtime/hosts_parts/02.py 132=runtime/hosts_parts/03.py 133=runtime/hosts_parts/05.py 134=runtime/hosts_parts/06.py 135=runtime/identity_md.py 136=runtime/insight_extract.py 137=runtime/install_config.py 138=runtime/install_options.py 139=runtime/installer_ux/corners.py 140=runtime/installer_ux/errors.py 141=runtime/installer_ux/preview.py 142=runtime/installer_ux/wizard.py 143=runtime/instruction_mode.py 144=runtime/intent_converge.py 145=runtime/issue_repository.py 146=runtime/jobs.py 147=runtime/learn_traces.py 148=runtime/learn_traces_mrv.py 149=runtime/learning.py 150=runtime/learning_counters.py 151=runtime/learning_session.py 152=runtime/live_task.py 153=runtime/mcp_policy.py 154=runtime/memory_provenance.py 155=runtime/memory_save.py 156=runtime/mempalace_fast_mine.py 157=runtime/mempalace_privacy.py 158=runtime/meta_optimize.py 159=runtime/mobile_retro.py 160=runtime/moving_channel_pin.py 161=runtime/official_self_heal.py 162=runtime/org_lessons.py 163=runtime/org_lessons_parts/config.py 164=runtime/org_lessons_parts/gates.py 165=runtime/org_lessons_parts/hub_git.py 166=runtime/org_lessons_parts/learning.py 167=runtime/org_lessons_parts/pack.py 168=runtime/org_lessons_parts/propose.py 169=runtime/org_lessons_parts/redact.py 170=runtime/org_lessons_parts/retrieval.py 171=runtime/org_lessons_parts/review.py 172=runtime/org_lessons_parts/schema.py 173=runtime/org_lessons_parts/sync.py 174=runtime/overlay_match.py 175=runtime/owner_gate.py 176=runtime/owner_stop.py 177=runtime/pack_binding.py 178=runtime/phase_ledger.py 179=runtime/plan_cli.py 180=runtime/plan_gate.py 181=runtime/plan_model.py 182=runtime/plan_render.py 183=runtime/plan_sticky.py 184=runtime/pre_done_review.py 185=runtime/prerequisites.py 186=runtime/profile_installs.py 187=runtime/progress_log.py 188=runtime/prompt_evolve.py 189=runtime/radio_silence.py 190=runtime/requirements_file.py 191=runtime/retrieve.py 192=runtime/retrieve_parts/00.py 193=runtime/retrieve_parts/01.py 194=runtime/review_packet.py 195=runtime/rules_source.py 196=runtime/sdlc_flows.py 197=runtime/secret_guard.py 198=runtime/self_modify.py 199=runtime/session_logs.py 200=runtime/session_token_usage.py 201=runtime/significance.py 202=runtime/silent_verify.py 203=runtime/skill_compress_audit.py 204=runtime/state_bundle.py 205=runtime/stores.py 206=runtime/stores_parts/00.py 207=runtime/stores_parts/01.py 208=runtime/stores_parts/02.py 209=runtime/supply_chain.py 210=runtime/task_ledger.py 211=runtime/token_economy.py 212=runtime/tool_output_store.py 213=runtime/trace_recorder.py 214=runtime/unchanged_turns.py 215=runtime/update_check.py 216=runtime/user_layer.py 217=runtime/user_overlay.py 218=runtime/user_paths.py 219=runtime/verify_turn.py 220=runtime/wake_pack.py 221=runtime/windows_py_shim.py 222=runtime/workflow_induce.py 223=runtime/worktree_overlay.py 224=skills/local-agency/scripts/assert_parent_rog_shell.py 225=skills/local-agency/scripts/design_turn_gate.py 226=skills/local-agency/scripts/dispatch.py 227=skills/local-agency/scripts/executor_brief.py 228=skills/local-agency/scripts/require_rog_freetoken.py 229=skills/local-agency/scripts/tests/test_assert_parent_rog_shell.py 230=skills/local-agency/scripts/tip_preflight.py 231=skills/local-agency/scripts/worker_ce_entry.py 232=skills/local-runtimes/scripts/colibri/probe.py 233=skills/local-runtimes/scripts/freetoken/probe.py 234=skills/local-runtimes/scripts/local-coding-delegate/hardware_probe.py 235=skills/local-runtimes/scripts/local-coding-delegate/probe_hardware.py 236=skills/local-runtimes/scripts/local-openai-compat/probe.py 237=skills/local-runtimes/scripts/omniroute/proof.py 238=skills/local-runtimes/scripts/omniroute/runner.py 239=skills/local-runtimes/scripts/omniroute/runner_pkg/engine.py 240=tool.py 241=vendor/icm-architect/skills/icm-architect/scripts/index.py 242=vendor/icm-architect/skills/icm-architect/scripts/links.py 243=vendor/icm-architect/skills/icm-architect/scripts/quotes.py 244=vendor/icm-architect/skills/icm-architect/scripts/viz.py | required | all | python | runtime | fails closed |
<!-- inventory:python-libraries:end -->

### Managed Dependencies

<!-- inventory:managed-dependencies:start -->
| Item | Purpose | Source of truth | Status | Platforms | Provisioner | Owner | Failure behavior |
| --- | --- | --- | --- | --- | --- | --- | --- |
| graphify | Managed commands: graphify; packages: graphifyy==0.9.124, tree-sitter-sql==0.3.13, anyio==4.16.0. | dependencies.json | required | Windows, Linux, macOS | immutable generation installer | installer receipt | repair full candidate or retain prior active generation |
| memory | Managed commands: memory, memory-mcp; packages: @aictx/memory@0.2.1. | dependencies.json | required | Windows, Linux, macOS | immutable generation installer | installer receipt | repair full candidate or retain prior active generation |
| mempalace | Managed commands: mempalace, mempalace-mcp; packages: mempalace==3.12.0, chromadb==1.5.9. | dependencies.json | required | Windows, Linux, macOS | immutable generation installer | installer receipt | repair full candidate or retain prior active generation |
| uv | Managed commands: uv; packages: uv==0.13.10. | dependencies.json | required | Windows, Linux, macOS | immutable generation installer | installer receipt | repair full candidate or retain prior active generation |
<!-- inventory:managed-dependencies:end -->

### Skills

<!-- inventory:skills:start -->
| Item | Purpose | Source of truth | Status | Platforms | Provisioner | Owner | Failure behavior |
| --- | --- | --- | --- | --- | --- | --- | --- |
| api-integration-testing | Use when testing an HTTP, event, or contract API. Delegate installed pack client syntax via route() and keep coverage, schema, and review gates here. | skills/api-integration-testing/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| architect | Use for design-level judgement: requirements, quality attributes, trade-offs, ADR, contracts, resilience, security, observability, refactor, debug, review, debt. | skills/architect/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| chaos-engine | Canonical provider-neutral skill router and working contract. Use at the start of every task, on every host, in every main thread and delegate, before discovery, planning, edits, or answering. | skills/chaos-engine/SKILL.md | required | all hosts | core or pinned vendor installer | canonical skill | required skill blocks routing; optional skill reports capability gap |
| ci-cd | Use when PR merge waits are long or CI/CD is being designed, audited, or sped up. | skills/ci-cd/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| codebase-onboarding | Use when entering an unfamiliar repository to map topology, domain, invariants, verification, and risk before edits. | skills/codebase-onboarding/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| data-and-ai-systems | Use for data pipelines, contracts, and production AI/LLM/agent systems. | skills/data-and-ai-systems/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| docs-hygiene | Use when editing source-of-truth docs or status tables: three sources, Done / In progress / Not started, and live hour formulas. On demand only. | skills/docs-hygiene/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| engineering-craft | Use for language-agnostic construction standards: clarity, explicit invariants, minimal surface. | skills/engineering-craft/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| explore | Use when building or refreshing a cited project knowledge base from repos, OpenAPI, docs, and connectors. Run tool.py explore. Output stays in the user-owned overlay. | skills/explore/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| git-cleanup | Use when a git worktree is dirty or another local branch or worktree exists. Ask before cleanup unless the session is unattended. | skills/git-cleanup/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| incident-rca | Use for scientific debugging: reproduce, isolate, hypothesize, prove root cause, regression-proof. | skills/incident-rca/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| kanban | Use when work has several deliverables, tickets, or delegates: board, WIP 1 writer + 2 review, pull rule, Definition of Done, findings fixed or filed. | skills/kanban/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| learn-from-external-harnesses | Use when asked to scan, analyze, or learn from an external repository, skill set, or agent harness. | skills/learn-from-external-harnesses/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| local-agency | Free-first writer path. Use before a host session writer whenever a free or local model can do the item, including OpenCode on a READY local runtime. | skills/local-agency/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| local-runtimes | Use when the delegation ladder has already selected a local runtime. | skills/local-runtimes/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| mobile-testing | Use when authoring or running Android or iOS UI tests: probe the host, then apply locator, deep-link, permission, and reset patterns. | skills/mobile-testing/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| pre-done-self-review | Use before claiming Done, signing off, or handing off: reconcile every item. On demand only. | skills/pre-done-self-review/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| product-discovery | Use when turning ambiguous asks into decision-ready specs, vertical slices, and measurable outcomes. | skills/product-discovery/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| security-audit | Use when auditing a repository we own or designing executable security tests in that repository. An independent second pass confirms each finding. | skills/security-audit/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| self-improve | Use after final delivery for a Learning Session. Harness lessons are GitHub issues; product lessons may queue. | skills/self-improve/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| sre-operations | Use for production readiness, safe rollouts, observability, and resilience. | skills/sre-operations/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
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

