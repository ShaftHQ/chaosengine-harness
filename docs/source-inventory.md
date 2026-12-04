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
| argparse | stdlib | 8,11,13,15,23,25,27,32,40,44,57,58,67,74,88,90,95,99,101,103,108,113,115,116,119,124,125,128,138,140,148,149,151,153,155,157,160,161,163,166,182,183,190,192,197,198,203,205,206,207,208,209,215,225,227,228,229,230,231,232,233,234,236,237,238,239,241,242,243,244,245,248,249,255,256,262 | required | all | python | runtime | fails closed |
| array | stdlib | 13 | required | all | python | runtime | fails closed |
| ast | stdlib | 47,81,106,125,236 | required | all | python | runtime | fails closed |
| atexit | stdlib | 255,256,262 | required | all | python | runtime | fails closed |
| base64 | stdlib | 132,202,221,234,255,256,262 | required | all | python | runtime | fails closed |
| binascii | stdlib | 202 | required | all | python | runtime | fails closed |
| bisect | stdlib | 252 | required | all | python | runtime | fails closed |
| calendar | stdlib | 184 | required | all | python | runtime | fails closed |
| collections | stdlib | 47,51,56,100,108,115,150,156,188,200,207,220,225,255,256 | required | all | python | runtime | fails closed |
| concurrent | stdlib | 19,255,256 | required | all | python | runtime | fails closed |
| contextlib | stdlib | 47,53,56,61,63,64,108,121,132,148,151,153,181,207,211,248,255,256,262 | required | all | python | runtime | fails closed |
| contextvars | stdlib | 106 | required | all | python | runtime | fails closed |
| copy | stdlib | 185 | required | all | python | runtime | fails closed |
| csv | stdlib | 32 | required | all | python | runtime | fails closed |
| ctypes | stdlib | 91,108,132,148,189,212,241,255,256 | required | all | python | runtime | fails closed |
| dataclasses | stdlib | 36,53,74,139,140,162,167,173 | required | all | python | runtime | fails closed |
| datetime | stdlib | 58,62,70,103,108,115,126,132,145,149,150,170,176,191,201,248,255,256,262 | required | all | python | runtime | fails closed |
| difflib | stdlib | 10,13,22,81,228 | required | all | python | runtime | fails closed |
| email | stdlib | 255,256 | required | all | python | runtime | fails closed |
| errno | stdlib | 55,64,108,132 | required | all | python | runtime | fails closed |
| fcntl | stdlib | 54,64,108,111,121,151,211,263 | required | all | python | runtime | fails closed |
| fnmatch | stdlib | 13,106,202,255,256 | required | all | python | runtime | fails closed |
| functools | stdlib | 162,181 | required | all | python | runtime | fails closed |
| glob | stdlib | 13,106 | required | all | python | runtime | fails closed |
| grp | stdlib | 248 | required | all | python | runtime | fails closed |
| hashlib | stdlib | 7,8,11,13,21,40,43,44,47,53,58,62,64,67,70,74,86,88,96,97,101,106,108,115,116,119,126,128,132,138,145,151,153,163,169,171,176,177,178,184,185,192,203,206,211,214,215,216,218,219,221,222,227,228,236,248,249,255,256,262 | required | all | python | runtime | fails closed |
| hmac | stdlib | 58,106,132 | required | all | python | runtime | fails closed |
| html | stdlib | 16,20,22,115,186 | required | all | python | runtime | fails closed |
| importlib | stdlib | 9,10,12,13,24,34,35,40,42,43,44,46,47,52,53,54,55,56,58,60,61,64,66,69,70,75,77,79,83,87,91,102,105,107,108,110,113,128,131,132,133,134,135,136,138,149,151,153,155,156,159,160,161,165,178,181,188,189,196,197,198,204,207,210,212,214,215,216,228,230,232,234,235,236,240,247,249,255,256,257,258,259,261,262,264,266 | required | all | python | runtime | fails closed |
| inspect | stdlib | 56,159,262 | required | all | python | runtime | fails closed |
| io | stdlib | 47,52,55,56,178,255,256 | required | all | python | runtime | fails closed |
| json | stdlib | 8,10,11,13,15,19,20,21,22,23,24,25,27,29,31,32,34,35,40,43,44,45,47,53,55,56,57,58,59,61,62,63,64,65,66,67,70,74,77,78,86,87,88,90,92,97,100,101,102,103,106,108,112,113,115,116,118,119,121,124,125,126,128,129,130,132,138,139,142,145,146,148,149,150,151,152,153,156,157,158,161,162,163,165,166,167,170,171,172,174,175,176,177,178,179,182,183,184,185,186,187,188,189,190,192,197,198,202,203,205,206,208,209,211,213,215,216,218,220,221,222,224,225,227,228,229,230,231,232,233,234,235,236,238,239,241,242,243,244,245,248,249,250,251,253,255,256,262 | required | all | python | runtime | fails closed |
| math | stdlib | 10,13,16,22,108,242 | required | all | python | runtime | fails closed |
| msvcrt | stdlib | 54,64,108,111,121,151,211,263 | required | all | python | runtime | fails closed |
| multiprocessing | stdlib | 162 | required | all | python | runtime | fails closed |
| ntpath | stdlib | 106 | required | all | python | runtime | fails closed |
| os | stdlib | 10,13,19,26,40,43,44,47,51,53,55,56,57,58,61,62,63,64,65,66,86,88,91,94,95,96,98,100,106,108,113,120,121,122,126,127,130,132,139,140,141,142,144,145,148,149,151,153,154,155,156,159,162,163,165,167,169,178,184,189,191,193,197,198,199,202,204,205,206,207,211,213,215,216,218,219,221,222,223,225,226,228,229,230,234,241,242,245,248,249,251,253,255,256,260,262,268 | required | all | python | runtime | fails closed |
| pathlib | stdlib | 4,7,8,9,10,11,12,13,14,15,19,20,21,22,23,24,25,26,27,28,31,32,33,34,35,40,42,43,44,45,46,47,51,52,53,55,56,57,58,60,61,62,63,64,65,66,67,69,70,71,74,75,77,78,79,82,83,85,86,87,88,90,91,92,93,94,95,96,97,98,99,100,101,102,103,105,106,107,108,113,115,116,117,118,119,120,121,122,123,124,125,126,128,129,130,131,132,137,138,139,140,141,142,143,144,145,146,148,149,150,151,152,153,154,155,156,157,159,160,161,162,163,165,166,167,169,170,171,172,173,174,175,176,177,178,179,181,182,183,184,185,186,187,188,189,190,191,192,193,194,195,196,197,198,200,201,202,203,204,205,206,207,208,209,210,211,212,213,214,215,216,217,218,219,220,221,222,223,224,225,227,228,229,230,231,232,233,234,235,236,237,240,241,242,245,247,248,249,250,251,252,253,254,255,256,260,261,262,269 | required | all | python | runtime | fails closed |
| platform | stdlib | 91,108,130,132,225,241,255,256 | required | all | python | runtime | fails closed |
| posixpath | stdlib | 47,106,211 | required | all | python | runtime | fails closed |
| pwd | stdlib | 248,268 | required | all | python | runtime | fails closed |
| queue | stdlib | 64 | required | all | python | runtime | fails closed |
| random | stdlib | 30 | required | all | python | runtime | fails closed |
| re | stdlib | 5,10,13,16,19,20,21,22,23,24,25,26,27,29,30,32,35,40,44,47,48,53,55,56,58,61,62,63,64,65,66,68,69,71,73,74,76,77,80,81,82,84,85,86,87,91,92,95,96,97,99,100,101,102,104,106,108,112,114,115,116,119,121,122,125,126,128,129,132,138,145,146,147,148,149,150,151,153,154,156,157,160,163,167,168,173,175,176,178,180,182,185,187,188,189,192,195,197,198,199,200,201,202,203,205,206,208,209,211,214,215,218,220,225,226,227,230,231,232,233,236,237,242,248,249,250,251,252,253,255,256,262 | required | all | python | runtime | fails closed |
| runpy | stdlib | 28,49,55,109,197,217,254,255,256,260,262,265,269 | required | all | python | runtime | fails closed |
| secrets | stdlib | 58,64,106,108,132,169,178,184,211,262 | required | all | python | runtime | fails closed |
| shlex | stdlib | 13,44,47,58,61,106,108,132,155,217,221,248,255,256 | required | all | python | runtime | fails closed |
| shutil | stdlib | 13,19,20,25,32,40,47,63,64,66,67,88,91,95,108,112,113,120,121,126,132,139,144,148,154,155,162,165,169,172,177,188,189,202,211,215,221,228,230,232,236,238,239,242,244,248,249,255,256,260,262,266 | required | all | python | runtime | fails closed |
| signal | stdlib | 148,212,230,248,255,256,262 | required | all | python | runtime | fails closed |
| socket | stdlib | 51,91,148,229,234,235,255,256 | required | all | python | runtime | fails closed |
| sqlite3 | stdlib | 102,108,132,159,160,178,197,211,213,216,217 | required | all | python | runtime | fails closed |
| ssl | stdlib | 108,255,256 | required | all | python | runtime | fails closed |
| stat | stdlib | 63,64,106,108,120,126,132,155,221,248 | required | all | python | runtime | fails closed |
| statistics | stdlib | 10,32,40 | required | all | python | runtime | fails closed |
| struct | stdlib | 10,22 | required | all | python | runtime | fails closed |
| subprocess | stdlib | 10,13,19,20,32,34,40,43,44,47,61,62,63,64,67,77,82,88,91,93,94,95,98,102,106,108,112,113,117,120,121,126,132,145,148,151,153,154,155,156,162,169,172,178,185,187,188,189,197,202,207,209,211,215,226,228,230,232,235,236,241,242,248,249,255,256,260,262,266,267 | required | all | python | runtime | fails closed |
| sys | stdlib | 8,9,11,12,13,14,15,19,23,25,26,27,34,35,40,42,44,47,51,52,54,55,56,57,58,59,61,63,64,67,70,75,77,79,82,83,86,88,89,90,91,95,96,97,99,103,106,108,112,113,117,123,124,125,132,133,136,139,142,144,146,148,149,151,153,155,156,158,159,160,162,165,166,172,173,178,181,183,184,185,186,187,188,189,190,194,195,197,198,200,202,205,207,209,211,214,215,217,221,223,224,226,228,229,230,232,233,234,235,236,237,238,239,241,242,243,244,245,248,249,250,251,252,253,255,256,260,262,266,268,269 | required | all | python | runtime | fails closed |
| tarfile | stdlib | 108,178,255,256 | required | all | python | runtime | fails closed |
| tempfile | stdlib | 10,13,20,32,35,40,47,55,58,61,63,99,106,121,126,151,154,155,178,189,211,230,232,248,249,255,256,262,266 | required | all | python | runtime | fails closed |
| textwrap | stdlib | 32,81,91,255,256 | required | all | python | runtime | fails closed |
| threading | stdlib | 53,64,151,189,230,248,255,256 | required | all | python | runtime | fails closed |
| time | stdlib | 13,35,40,44,47,50,51,53,55,57,61,62,63,64,77,88,106,108,113,115,116,121,126,128,138,148,151,152,157,161,162,163,166,169,177,182,183,184,185,187,189,202,205,206,211,215,217,227,228,230,245,248,249,255,256,262 | required | all | python | runtime | fails closed |
| tomllib | stdlib | 97,121,139,154,156,178 | required | all | python | runtime | fails closed |
| traceback | stdlib | 142,255,256 | required | all | python | runtime | fails closed |
| types | stdlib | 53,181,232,255,256,262 | required | all | python | runtime | fails closed |
| typing | stdlib | 1,2,3,4,5,6,7,16,17,18,20,21,24,25,27,29,30,37,38,40,41,43,53,69,71,72,74,77,78,80,81,82,83,84,85,94,97,100,101,106,113,115,116,118,119,126,128,138,148,152,154,155,157,161,162,163,164,165,168,170,172,173,174,175,176,177,182,192,197,202,203,206,207,208,209,211,218,227,230,242,243,245,246,248 | required | all | python | runtime | fails closed |
| unicodedata | stdlib | 8,10,15 | required | all | python | runtime | fails closed |
| unittest | stdlib | 35,39 | required | all | python | runtime | fails closed |
| urllib | stdlib | 17,20,40,47,64,66,82,91,97,100,106,108,115,151,173,189,202,211,220,230,232,238,239,242,243,244,245,248,250,251,253,255,256,262 | required | all | python | runtime | fails closed |
| uuid | stdlib | 32,148 | required | all | python | runtime | fails closed |
| wave | stdlib | 10 | required | all | python | runtime | fails closed |
| winreg | stdlib | 63,108,109 | required | all | python | runtime | fails closed |
| xml | stdlib | 11,22,32 | required | all | python | runtime | fails closed |
| zipfile | stdlib | 10,11,22,108,145,249,255,259,262 | required | all | python | runtime | fails closed |
| files | path index for the rows above | 1=addons/design-skills/rules/avatar_likeness_gate.py 2=addons/design-skills/rules/cms_block_identity.py 3=addons/design-skills/rules/design_fix_loop.py 4=addons/design-skills/rules/no_probe_live.py 5=addons/design-skills/rules/orchestrator_pre_publish.py 6=addons/design-skills/rules/preview_at_real_width.py 7=addons/design-skills/rules/web_ui_gate.py 8=addons/design-skills/scripts/brief_contract.py 9=addons/design-skills/scripts/craft_qc.py 10=addons/design-skills/scripts/craft_qc_pkg/engine.py 11=addons/design-skills/scripts/deck_audit.py 12=addons/design-skills/scripts/design_qc.py 13=addons/design-skills/scripts/design_qc_pkg/engine.py 14=addons/design-skills/scripts/design_round.py 15=addons/design-skills/scripts/glyph_coverage.py 16=addons/design-skills/scripts/hosted_cms_gates.py 17=addons/design-skills/scripts/hosted_cms_live.py 18=addons/design-skills/scripts/human_cue.py 19=addons/design-skills/scripts/linkcheck.py 20=addons/design-skills/scripts/liveseo_gates.py 21=addons/design-skills/scripts/motion_graphics_gate.py 22=addons/design-skills/scripts/surface_qc.py 23=addons/design-skills/scripts/title_scope_gate.py 24=addons/design-skills/scripts/uncaptioned_speech.py 25=addons/design-skills/scripts/watch_pack.py 26=addons/job-search/scripts/check_abstraction.py 27=addons/owned-channel-comms/scripts/preflight.py 28=bootstrap.py 29=evals/code_evaluators.py 30=evals/error_analysis.py 31=evals/experiments/agentic-graders/grade.py 32=evals/experiments/harness-ab/score.py 33=evals/experiments/harness-uplift-55/bundle.py 34=evals/experiments/installer-url-cap/measure.py 35=evals/experiments/retrieve-router/score.py 36=evals/experiments/small-window-ab/fixture/pkg/catalog/items.py 37=evals/experiments/small-window-ab/fixture/pkg/pricing/discounts.py 38=evals/experiments/small-window-ab/fixture/pkg/reporting/summary.py 39=evals/experiments/small-window-ab/fixture/tests/test_order_pipeline.py 40=evals/experiments/small-window-ab/run_experiment.py 41=evals/guard_replay.py 42=harness/hooks/_part_loader.py 43=harness/hooks/continuation_gate.py 44=harness/hooks/delegation_gate.py 45=harness/hooks/fast_path.py 46=harness/hooks/guard.py 47=harness/hooks/guard_parts/00.py 48=harness/hooks/guard_parts/01.py 49=harness/hooks/guard_parts/02.py 50=harness/hooks/guard_parts/03.py 51=harness/hooks/hook_daemon.py 52=harness/hooks/kernel.py 53=harness/hooks/kernel_parts/00.py 54=harness/hooks/kernel_parts/01.py 55=harness/hooks/launch.py 56=harness/hooks/lifecycle.py 57=harness/hooks/receipt_shim.py 58=harness/hooks/reflection.py 59=harness/hooks/repeat_reminder.py 60=harness/hooks/retrieve_justification.py 61=harness/hooks/retrieve_justification_parts/00.py 62=harness/hooks/session_scratch.py 63=harness/packs/java/installer.py 64=harness/packs/java/maven_tools.py 65=harness/packs/shaft/detect.py 66=harness/packs/shaft/sync.py 67=harness/references/details/likeness_record_train.py 68=harness/rules/consent_stops.py 69=harness/rules/delegation_cycle.py 70=harness/rules/ethics_check.py 71=harness/rules/evidence_compose.py 72=harness/rules/gate_proven_red.py 73=harness/rules/mega_pr.py 74=harness/rules/memory_full_dump.py 75=harness/rules/operation_boundary.py 76=harness/rules/operation_boundary_pkg/parser.py 77=harness/rules/operation_boundary_pkg/policy.py 78=harness/rules/pdca_cap.py 79=harness/rules/pre_done_bridge.py 80=harness/rules/public_facts.py 81=harness/rules/quality_gate_tests.py 82=harness/rules/remote_credential_guard.py 83=harness/rules/status_board.py 84=harness/rules/verify_dropped.py 85=harness/rules/worker_budget.py 86=harness/runtime/addon_catalog.py 87=harness/runtime/architect_intake.py 88=harness/runtime/backups_watch.py 89=harness/runtime/bot_paste.py 90=harness/runtime/ce_brief.py 91=harness/runtime/ce_ui.py 92=harness/runtime/ceremony_tier.py 93=harness/runtime/clean_evidence.py 94=harness/runtime/client_name_scrub.py 95=harness/runtime/commit_identity.py 96=harness/runtime/common.py 97=harness/runtime/conformance.py 98=harness/runtime/consumer_mode.py 99=harness/runtime/content_scan_preflight.py 100=harness/runtime/context_budget.py 101=harness/runtime/context_rot.py 102=harness/runtime/corpus_split.py 103=harness/runtime/deep_research.py 104=harness/runtime/delegate_return.py 105=harness/runtime/delete_guard.py 106=harness/runtime/delete_guard_parts/00.py 107=harness/runtime/dependencies.py 108=harness/runtime/dependencies_parts/00.py 109=harness/runtime/dependencies_parts/01.py 110=harness/runtime/dependencies_parts/02.py 111=harness/runtime/dependencies_parts/03.py 112=harness/runtime/dod.py 113=harness/runtime/draft_skill_pr.py 114=harness/runtime/enhancement_disposition.py 115=harness/runtime/explore.py 116=harness/runtime/external_reflection.py 117=harness/runtime/force_push_approve.py 118=harness/runtime/gate_fail_closed.py 119=harness/runtime/genai_spans.py 120=harness/runtime/git_hooks.py 121=harness/runtime/grok_lean_config.py 122=harness/runtime/grok_model_load.py 123=harness/runtime/handoff_receipt.py 124=harness/runtime/harness_index.py 125=harness/runtime/harness_map.py 126=harness/runtime/harness_mindset.py 127=harness/runtime/headless_review.py 128=harness/runtime/heuristics.py 129=harness/runtime/honesty.py 130=harness/runtime/hook_surfaces.py 131=harness/runtime/hosts.py 132=harness/runtime/hosts_parts/00.py 133=harness/runtime/hosts_parts/02.py 134=harness/runtime/hosts_parts/03.py 135=harness/runtime/hosts_parts/05.py 136=harness/runtime/hosts_parts/06.py 137=harness/runtime/identity_md.py 138=harness/runtime/insight_extract.py 139=harness/runtime/install_config.py 140=harness/runtime/install_options.py 141=harness/runtime/installer_ux/corners.py 142=harness/runtime/installer_ux/errors.py 143=harness/runtime/installer_ux/preview.py 144=harness/runtime/installer_ux/wizard.py 145=harness/runtime/instruction_mode.py 146=harness/runtime/intent_converge.py 147=harness/runtime/issue_repository.py 148=harness/runtime/jobs.py 149=harness/runtime/learn_traces.py 150=harness/runtime/learn_traces_mrv.py 151=harness/runtime/learning.py 152=harness/runtime/learning_counters.py 153=harness/runtime/learning_session.py 154=harness/runtime/live_task.py 155=harness/runtime/loop_runner.py 156=harness/runtime/mcp_policy.py 157=harness/runtime/memory_provenance.py 158=harness/runtime/memory_save.py 159=harness/runtime/mempalace_fast_mine.py 160=harness/runtime/mempalace_privacy.py 161=harness/runtime/meta_optimize.py 162=harness/runtime/mobile_retro.py 163=harness/runtime/model_routing.py 164=harness/runtime/moving_channel_pin.py 165=harness/runtime/official_self_heal.py 166=harness/runtime/org_lessons.py 167=harness/runtime/org_lessons_parts/config.py 168=harness/runtime/org_lessons_parts/gates.py 169=harness/runtime/org_lessons_parts/hub_git.py 170=harness/runtime/org_lessons_parts/learning.py 171=harness/runtime/org_lessons_parts/pack.py 172=harness/runtime/org_lessons_parts/propose.py 173=harness/runtime/org_lessons_parts/redact.py 174=harness/runtime/org_lessons_parts/retrieval.py 175=harness/runtime/org_lessons_parts/review.py 176=harness/runtime/org_lessons_parts/schema.py 177=harness/runtime/org_lessons_parts/sync.py 178=harness/runtime/overlay_match.py 179=harness/runtime/owner_gate.py 180=harness/runtime/owner_stop.py 181=harness/runtime/pack_binding.py 182=harness/runtime/phase_ledger.py 183=harness/runtime/plan_cli.py 184=harness/runtime/plan_gate.py 185=harness/runtime/plan_model.py 186=harness/runtime/plan_render.py 187=harness/runtime/plan_sticky.py 188=harness/runtime/pre_done_review.py 189=harness/runtime/prerequisites.py 190=harness/runtime/profile_installs.py 191=harness/runtime/progress_log.py 192=harness/runtime/prompt_evolve.py 193=harness/runtime/radio_silence.py 194=harness/runtime/repo_layout.py 195=harness/runtime/requirements_file.py 196=harness/runtime/retrieve.py 197=harness/runtime/retrieve_parts/00.py 198=harness/runtime/retrieve_parts/01.py 199=harness/runtime/review_packet.py 200=harness/runtime/rules_source.py 201=harness/runtime/sdlc_flows.py 202=harness/runtime/secret_guard.py 203=harness/runtime/self_modify.py 204=harness/runtime/session_logs.py 205=harness/runtime/session_token_usage.py 206=harness/runtime/significance.py 207=harness/runtime/silent_verify.py 208=harness/runtime/skill_compress_audit.py 209=harness/runtime/state_bundle.py 210=harness/runtime/stores.py 211=harness/runtime/stores_parts/00.py 212=harness/runtime/stores_parts/01.py 213=harness/runtime/stores_parts/02.py 214=harness/runtime/supply_chain.py 215=harness/runtime/task_ledger.py 216=harness/runtime/token_economy.py 217=harness/runtime/tool_output_store.py 218=harness/runtime/trace_recorder.py 219=harness/runtime/unchanged_turns.py 220=harness/runtime/update_check.py 221=harness/runtime/user_layer.py 222=harness/runtime/user_overlay.py 223=harness/runtime/user_paths.py 224=harness/runtime/verify_turn.py 225=harness/runtime/wake_pack.py 226=harness/runtime/windows_py_shim.py 227=harness/runtime/workflow_induce.py 228=harness/runtime/worktree_overlay.py 229=harness/skills/local-agency/scripts/assert_parent_rog_shell.py 230=harness/skills/local-agency/scripts/delegate.py 231=harness/skills/local-agency/scripts/design_turn_gate.py 232=harness/skills/local-agency/scripts/dispatch.py 233=harness/skills/local-agency/scripts/executor_brief.py 234=harness/skills/local-agency/scripts/require_rog_freetoken.py 235=harness/skills/local-agency/scripts/tests/test_assert_parent_rog_shell.py 236=harness/skills/local-agency/scripts/tip_preflight.py 237=harness/skills/local-agency/scripts/worker_ce_entry.py 238=harness/skills/local-runtimes/scripts/colibri/probe.py 239=harness/skills/local-runtimes/scripts/freetoken/probe.py 240=harness/skills/local-runtimes/scripts/local-coding-delegate/hardware_probe.py 241=harness/skills/local-runtimes/scripts/local-coding-delegate/probe_hardware.py 242=harness/skills/local-runtimes/scripts/local-openai-compat/budget.py 243=harness/skills/local-runtimes/scripts/local-openai-compat/kv_probe.py 244=harness/skills/local-runtimes/scripts/local-openai-compat/probe.py 245=harness/skills/local-runtimes/scripts/local-openai-compat/verify.py 246=harness/skills/local-runtimes/scripts/omniroute/proof.py 247=harness/skills/local-runtimes/scripts/omniroute/runner.py 248=harness/skills/local-runtimes/scripts/omniroute/runner_pkg/engine.py 249=harness/tool.py 250=harness/vendor/icm-architect/skills/icm-architect/scripts/index.py 251=harness/vendor/icm-architect/skills/icm-architect/scripts/links.py 252=harness/vendor/icm-architect/skills/icm-architect/scripts/quotes.py 253=harness/vendor/icm-architect/skills/icm-architect/scripts/viz.py 254=install.py 255=installer/bootstrap.py 256=installer/bootstrap_parts/00.py 257=installer/bootstrap_parts/03.py 258=installer/bootstrap_parts/05.py 259=installer/bootstrap_parts/06.py 260=installer/cli.py 261=installer/install.py 262=installer/install_parts/00.py 263=installer/install_parts/01.py 264=installer/install_parts/02.py 265=installer/install_parts/04.py 266=installer/install_parts/05.py 267=installer/install_parts/06.py 268=installer/install_parts/08.py 269=tool.py | required | all | python | runtime | fails closed |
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
| api-integration-testing | Use when testing an HTTP, event, or contract API. Delegate installed pack client syntax via route() and keep coverage, schema, and review gates here. | harness/skills/api-integration-testing/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| architect | Use for design-level judgement: requirements, quality attributes, trade-offs, ADR, contracts, resilience, security, observability, refactor, debug, review, debt. | harness/skills/architect/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| chaos-engine | Canonical provider-neutral skill router and working contract. Use at the start of every task, on every host, in every main thread and delegate, before discovery, planning, edits, or answering. | harness/skills/chaos-engine/SKILL.md | required | all hosts | core or pinned vendor installer | canonical skill | required skill blocks routing; optional skill reports capability gap |
| ci-cd | Use when PR merge waits are long or CI/CD is being designed, audited, or sped up. | harness/skills/ci-cd/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| codebase-onboarding | Use when entering an unfamiliar repository to map topology, domain, invariants, verification, and risk before edits. | harness/skills/codebase-onboarding/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| data-and-ai-systems | Use for data pipelines, contracts, and production AI/LLM/agent systems. | harness/skills/data-and-ai-systems/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| docs-hygiene | Use when editing source-of-truth docs or status tables: three sources, Done / In progress / Not started, and live hour formulas. On demand only. | harness/skills/docs-hygiene/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| engineering-craft | Use for language-agnostic construction standards: clarity, explicit invariants, minimal surface. | harness/skills/engineering-craft/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| explore | Use when building or refreshing a cited project knowledge base from repos, OpenAPI, docs, and connectors. Run tool.py explore. Output stays in the user-owned overlay. | harness/skills/explore/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| git-cleanup | Use when a git worktree is dirty or another local branch or worktree exists. Ask before cleanup unless the session is unattended. | harness/skills/git-cleanup/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| incident-rca | Use for scientific debugging: reproduce, isolate, hypothesize, prove root cause, regression-proof. | harness/skills/incident-rca/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| kanban | Use when work has several deliverables, tickets, or delegates: board, WIP 1 writer + 2 review, pull rule, Definition of Done, findings fixed or filed. | harness/skills/kanban/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| learn-from-external-harnesses | Use when asked to scan, analyze, or learn from an external repository, skill set, or agent harness. | harness/skills/learn-from-external-harnesses/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| local-agency | Free-first writer path. Use before a host session writer whenever a free or local model can do the item, including OpenCode on a READY local runtime. | harness/skills/local-agency/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| local-runtimes | Use when the delegation ladder has already selected a local runtime. | harness/skills/local-runtimes/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| mobile-testing | Use when authoring or running Android or iOS UI tests: probe the host, then apply locator, deep-link, permission, and reset patterns. | harness/skills/mobile-testing/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| pre-done-self-review | Use before claiming Done, signing off, or handing off: reconcile every item. On demand only. | harness/skills/pre-done-self-review/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| product-discovery | Use when turning ambiguous asks into decision-ready specs, vertical slices, and measurable outcomes. | harness/skills/product-discovery/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| security-audit | Use when auditing a repository we own or designing executable security tests in that repository. An independent second pass confirms each finding. | harness/skills/security-audit/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| self-improve | Use after final delivery for a Learning Session. Harness lessons are GitHub issues; product lessons may queue. | harness/skills/self-improve/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| sre-operations | Use for production readiness, safe rollouts, observability, and resilience. | harness/skills/sre-operations/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| technical-presentations | Use when planning, building, or reviewing a technical talk or training deck. On demand only. | harness/skills/technical-presentations/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| test-engineering | Use when you route test analysis, coverage evidence, flake triage, and an ISO 29119 report. | harness/skills/test-engineering/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| test-env-setup | Use when a web, grid, mobile, or API test host needs tools: run the read-only doctor and ask before any install, pull, SDK download, or boot. | harness/skills/test-env-setup/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| web-e2e-automation | Use when writing web end-to-end tests: locators, network faults, Playwright, and Selenium BiDi. Load one reference per turn. | harness/skills/web-e2e-automation/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| work-item | Use when opening or rewriting a work item on any git-based SCM. Source-control agnostic; GitHub, GitLab, and Azure Boards are adapters only. | harness/skills/work-item/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| caveman | Terse caveman voice: answer first, fluff gone, every technical fact kept. Use for /caveman, "caveman mode", "talk like caveman", "be brief", "less tokens". Stays on until "stop caveman" or "normal mode". | harness/vendor/caveman/skills/caveman/SKILL.md | required | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| ultracave | Caveman at maximum compression: fragments, one word when one word is enough, each fact once. Invoke only with /ultracave or /caveman ultra. Stays on until "stop caveman" or "normal mode". | harness/vendor/caveman/skills/ultracave/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| icm-architect | Design a process, idea or body of knowledge into an ICM (Interpretable Context Methodology) workspace, where folder structure is the agent architecture, or restructure an existing folder, repo or vault into one. Use for "make this an ICM", "ICM this", "build me a workspace", "structure this for agents", "map this repo", "audit this folder", "what would a change hit", a second brain, team brain or context map, or turning transcripts and research into material for lectures, scripts or docs. | harness/vendor/icm-architect/skills/icm-architect/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| ponytail | Lazy senior dev mode: the smallest change that fully solves the task, and a reply a busy human understands in one read. Use on any coding task (writing, fixing, refactoring, reviewing, choosing dependencies) and when the user says "ponytail", "be lazy", "simplest solution", "yagni", or complains about over-engineering or bloat. Levels: lite, full (default), ultra. | harness/vendor/ponytail/skills/ponytail/SKILL.md | required | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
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

