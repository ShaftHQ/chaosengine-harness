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
| argparse | stdlib | 8,11,13,15,23,25,27,33,41,45,59,60,71,78,92,95,100,104,106,108,110,114,119,121,122,125,130,131,134,145,147,155,156,158,160,162,164,167,168,170,174,190,191,196,199,201,206,207,212,214,215,216,217,218,225,235,237,238,239,240,241,242,243,244,246,247,248,249,251,252,253,254,255,258,259,265,266,272 | required | all | python | runtime | fails closed |
| array | stdlib | 13 | required | all | python | runtime | fails closed |
| ast | stdlib | 85,112,131,246 | required | all | python | runtime | fails closed |
| atexit | stdlib | 56,265,266,272 | required | all | python | runtime | fails closed |
| base64 | stdlib | 50,139,211,231,244,265,266,272 | required | all | python | runtime | fails closed |
| binascii | stdlib | 211 | required | all | python | runtime | fails closed |
| bisect | stdlib | 262 | required | all | python | runtime | fails closed |
| calendar | stdlib | 192 | required | all | python | runtime | fails closed |
| collections | stdlib | 48,52,57,105,114,121,157,163,196,197,209,216,230,235,265,266 | required | all | python | runtime | fails closed |
| concurrent | stdlib | 19,265,266 | required | all | python | runtime | fails closed |
| contextlib | stdlib | 48,54,57,63,67,68,114,127,139,155,158,160,189,216,220,242,258,265,266,272 | required | all | python | runtime | fails closed |
| contextvars | stdlib | 112 | required | all | python | runtime | fails closed |
| copy | stdlib | 193 | required | all | python | runtime | fails closed |
| csv | stdlib | 33 | required | all | python | runtime | fails closed |
| ctypes | stdlib | 96,114,139,155,198,221,251,265,266 | required | all | python | runtime | fails closed |
| dataclasses | stdlib | 37,54,78,146,147,169,175,181 | required | all | python | runtime | fails closed |
| datetime | stdlib | 60,64,74,108,114,121,132,139,152,156,157,178,184,200,210,258,265,266,272 | required | all | python | runtime | fails closed |
| difflib | stdlib | 10,13,22,85,238 | required | all | python | runtime | fails closed |
| email | stdlib | 265,266 | required | all | python | runtime | fails closed |
| errno | stdlib | 56,68,114,139 | required | all | python | runtime | fails closed |
| fcntl | stdlib | 55,68,114,117,127,158,220,273 | required | all | python | runtime | fails closed |
| fnmatch | stdlib | 13,112,211,265,266 | required | all | python | runtime | fails closed |
| functools | stdlib | 169,189 | required | all | python | runtime | fails closed |
| glob | stdlib | 13,112 | required | all | python | runtime | fails closed |
| grp | stdlib | 258 | required | all | python | runtime | fails closed |
| hashlib | stdlib | 7,8,11,13,21,41,44,45,48,54,60,64,68,71,74,78,90,92,101,102,105,106,112,114,121,122,125,132,134,139,145,152,158,160,170,177,179,184,185,186,192,193,201,212,215,220,223,225,226,228,229,231,232,237,238,246,258,259,265,266,272 | required | all | python | runtime | fails closed |
| hmac | stdlib | 60,112,139 | required | all | python | runtime | fails closed |
| html | stdlib | 16,20,22,121,194 | required | all | python | runtime | fails closed |
| importlib | stdlib | 9,10,12,13,24,35,36,41,43,44,45,47,48,53,54,55,56,57,59,60,62,63,66,68,70,73,74,79,81,83,87,91,96,107,111,113,114,116,119,134,138,139,140,141,142,143,145,156,158,160,162,163,166,167,168,172,186,189,197,198,205,206,207,213,216,219,221,223,225,226,238,240,242,244,245,246,250,257,259,265,266,267,268,269,271,272,274,276 | required | all | python | runtime | fails closed |
| inspect | stdlib | 57,166,272 | required | all | python | runtime | fails closed |
| io | stdlib | 48,53,56,57,186,242,265,266 | required | all | python | runtime | fails closed |
| json | stdlib | 8,10,11,13,15,19,20,21,22,23,24,25,27,30,32,33,35,36,41,44,45,46,48,54,56,57,58,59,60,61,63,64,65,66,67,68,69,70,71,74,78,81,82,90,91,92,95,97,102,105,106,107,108,110,112,114,118,119,121,122,124,125,127,130,131,132,134,135,136,137,139,145,146,149,152,153,155,156,157,158,159,160,163,164,165,168,169,170,172,173,174,175,178,179,180,182,183,184,185,186,187,190,191,192,193,194,195,196,197,198,199,201,206,207,211,212,214,215,217,218,220,222,224,225,226,228,230,231,232,234,235,237,238,239,240,241,242,243,244,245,246,248,249,251,252,253,254,255,258,259,260,261,263,265,266,272 | required | all | python | runtime | fails closed |
| math | stdlib | 10,13,16,22,45,114,252 | required | all | python | runtime | fails closed |
| msvcrt | stdlib | 55,68,114,117,127,158,220,273 | required | all | python | runtime | fails closed |
| multiprocessing | stdlib | 169 | required | all | python | runtime | fails closed |
| ntpath | stdlib | 112 | required | all | python | runtime | fails closed |
| os | stdlib | 10,13,19,26,29,41,44,45,48,52,54,56,57,59,60,63,64,67,68,69,70,90,92,96,99,100,101,103,105,112,114,119,126,127,128,132,133,136,139,146,147,148,149,151,152,155,156,158,160,161,162,163,166,169,170,172,175,177,186,192,198,200,202,206,207,208,211,213,214,215,216,220,222,225,226,228,229,231,232,233,235,236,238,239,240,242,244,251,252,255,258,259,261,263,265,266,270,272,278 | required | all | python | runtime | fails closed |
| pathlib | stdlib | 4,7,8,9,10,11,12,13,14,15,19,20,21,22,23,24,25,26,27,28,29,32,33,34,35,36,41,43,44,45,46,47,48,52,53,54,56,57,58,59,60,62,63,64,66,67,68,69,70,71,73,74,75,78,79,81,82,83,86,87,89,90,91,92,94,95,96,97,98,99,100,101,102,103,104,105,106,107,108,110,111,112,113,114,119,121,122,123,124,125,126,127,128,129,130,131,132,134,135,136,137,138,139,144,145,146,147,148,149,150,151,152,153,155,156,157,158,159,160,161,162,163,164,166,167,168,169,170,172,173,174,175,177,178,179,180,181,182,183,184,185,186,187,189,190,191,192,193,194,195,197,198,199,200,201,202,203,204,205,206,207,208,209,210,211,212,213,214,215,216,217,218,219,220,221,222,223,224,225,226,227,228,229,230,231,232,233,234,235,237,238,239,240,241,242,243,244,245,246,247,250,251,252,255,257,258,259,260,261,262,263,264,265,266,270,271,272,279 | required | all | python | runtime | fails closed |
| platform | stdlib | 96,114,136,139,235,251,265,266 | required | all | python | runtime | fails closed |
| posixpath | stdlib | 48,112,220 | required | all | python | runtime | fails closed |
| pwd | stdlib | 258,278 | required | all | python | runtime | fails closed |
| py_compile | stdlib | 275 | required | all | python | runtime | fails closed |
| queue | stdlib | 68 | required | all | python | runtime | fails closed |
| random | stdlib | 31 | required | all | python | runtime | fails closed |
| re | stdlib | 5,10,13,16,19,20,21,22,23,24,25,26,27,30,31,33,36,41,45,48,49,54,56,57,58,60,63,64,65,66,67,68,69,70,72,73,75,77,78,80,81,84,85,86,88,89,90,91,96,97,100,101,102,104,105,106,107,109,112,114,118,120,121,122,125,127,128,131,132,134,135,139,145,152,153,154,155,156,157,158,160,161,163,164,167,170,175,176,181,183,184,186,188,190,193,195,197,198,201,204,206,207,208,209,210,211,212,214,215,217,218,220,223,225,228,230,235,236,237,240,241,242,243,246,247,252,258,259,260,261,262,263,265,266,272 | required | all | python | runtime | fails closed |
| runpy | stdlib | 28,29,50,115,206,227,264,265,266,270,272,275,279 | required | all | python | runtime | fails closed |
| secrets | stdlib | 60,68,112,114,139,177,186,192,220,242,272 | required | all | python | runtime | fails closed |
| shlex | stdlib | 13,45,48,60,63,112,114,139,162,221,227,231,242,258,265,266 | required | all | python | runtime | fails closed |
| shutil | stdlib | 13,19,20,25,29,33,41,48,67,68,70,71,92,96,100,114,118,119,126,127,132,139,146,151,155,161,162,169,172,177,180,185,197,198,211,220,225,231,238,240,242,246,248,249,252,254,258,259,265,266,270,272,276 | required | all | python | runtime | fails closed |
| signal | stdlib | 155,221,240,242,258,265,266,272 | required | all | python | runtime | fails closed |
| socket | stdlib | 52,96,155,222,239,244,245,265,266 | required | all | python | runtime | fails closed |
| sqlite3 | stdlib | 107,114,139,166,167,186,206,220,222,226,227 | required | all | python | runtime | fails closed |
| ssl | stdlib | 114,265,266 | required | all | python | runtime | fails closed |
| stat | stdlib | 67,68,112,114,126,132,139,162,208,231,258 | required | all | python | runtime | fails closed |
| statistics | stdlib | 10,33,41,110 | required | all | python | runtime | fails closed |
| struct | stdlib | 10,22 | required | all | python | runtime | fails closed |
| subprocess | stdlib | 10,13,19,20,29,33,35,41,44,45,48,60,63,64,67,68,71,81,86,92,96,98,99,100,103,107,112,114,118,119,123,126,127,132,139,152,155,158,160,161,162,163,169,177,180,186,193,195,196,197,198,206,208,211,216,218,220,225,236,238,240,242,245,246,251,252,258,259,265,266,270,272,276,277 | required | all | python | runtime | fails closed |
| sys | stdlib | 8,9,11,12,13,14,15,19,23,25,26,27,29,35,36,41,43,45,48,52,53,54,55,56,57,59,60,61,63,65,67,68,71,74,79,81,83,86,87,90,92,93,94,95,96,100,101,102,104,108,110,112,114,118,119,123,129,130,131,139,140,143,146,149,151,153,155,156,158,160,162,163,165,166,167,169,172,174,180,181,186,189,191,192,193,194,195,197,198,199,203,204,206,207,209,211,214,216,218,220,223,225,227,231,233,234,236,238,239,240,242,243,244,245,246,247,248,249,251,252,253,254,255,258,259,260,261,262,263,265,266,270,272,276,278,279 | required | all | python | runtime | fails closed |
| tarfile | stdlib | 114,186,265,266 | required | all | python | runtime | fails closed |
| tempfile | stdlib | 10,13,20,33,36,41,49,56,60,63,67,104,105,112,127,132,158,161,162,186,191,198,220,240,242,258,259,265,266,272,276 | required | all | python | runtime | fails closed |
| textwrap | stdlib | 33,85,96,265,266 | required | all | python | runtime | fails closed |
| threading | stdlib | 54,68,158,198,222,240,258,265,266 | required | all | python | runtime | fails closed |
| time | stdlib | 13,36,41,45,48,51,52,54,56,59,63,64,66,67,68,81,92,112,114,119,121,122,127,132,134,145,155,158,159,164,168,169,170,174,177,185,190,191,192,193,195,196,198,211,214,215,220,225,227,237,238,240,242,255,258,259,265,266,272 | required | all | python | runtime | fails closed |
| tomllib | stdlib | 102,127,146,161,163,186 | required | all | python | runtime | fails closed |
| traceback | stdlib | 149,265,266 | required | all | python | runtime | fails closed |
| types | stdlib | 54,189,242,265,266,272 | required | all | python | runtime | fails closed |
| typing | stdlib | 1,2,3,4,5,6,7,16,17,18,20,21,24,25,27,30,31,38,39,41,42,44,54,73,75,76,78,81,82,84,85,86,87,88,89,99,102,105,106,112,119,121,122,124,125,132,134,145,155,159,161,162,164,168,169,170,171,172,176,178,180,181,182,183,184,185,190,201,206,211,212,215,216,217,218,220,228,237,240,252,253,255,256,258 | required | all | python | runtime | fails closed |
| unicodedata | stdlib | 8,10,15 | required | all | python | runtime | fails closed |
| unittest | stdlib | 36,40 | required | all | python | runtime | fails closed |
| urllib | stdlib | 17,20,41,49,68,70,86,96,102,105,112,114,121,158,181,198,211,220,230,240,242,248,249,252,253,254,255,258,260,261,263,265,266,272 | required | all | python | runtime | fails closed |
| uuid | stdlib | 33,155 | required | all | python | runtime | fails closed |
| wave | stdlib | 10 | required | all | python | runtime | fails closed |
| winreg | stdlib | 67,114,115 | required | all | python | runtime | fails closed |
| xml | stdlib | 11,22,33,66 | required | all | python | runtime | fails closed |
| zipfile | stdlib | 10,11,22,114,152,259,265,269,272 | required | all | python | runtime | fails closed |
| files | path index for the rows above | 1=addons/design-skills/rules/avatar_likeness_gate.py 2=addons/design-skills/rules/cms_block_identity.py 3=addons/design-skills/rules/design_fix_loop.py 4=addons/design-skills/rules/no_probe_live.py 5=addons/design-skills/rules/orchestrator_pre_publish.py 6=addons/design-skills/rules/preview_at_real_width.py 7=addons/design-skills/rules/web_ui_gate.py 8=addons/design-skills/scripts/brief_contract.py 9=addons/design-skills/scripts/craft_qc.py 10=addons/design-skills/scripts/craft_qc_pkg/engine.py 11=addons/design-skills/scripts/deck_audit.py 12=addons/design-skills/scripts/design_qc.py 13=addons/design-skills/scripts/design_qc_pkg/engine.py 14=addons/design-skills/scripts/design_round.py 15=addons/design-skills/scripts/glyph_coverage.py 16=addons/design-skills/scripts/hosted_cms_gates.py 17=addons/design-skills/scripts/hosted_cms_live.py 18=addons/design-skills/scripts/human_cue.py 19=addons/design-skills/scripts/linkcheck.py 20=addons/design-skills/scripts/liveseo_gates.py 21=addons/design-skills/scripts/motion_graphics_gate.py 22=addons/design-skills/scripts/surface_qc.py 23=addons/design-skills/scripts/title_scope_gate.py 24=addons/design-skills/scripts/uncaptioned_speech.py 25=addons/design-skills/scripts/watch_pack.py 26=addons/job-search/scripts/check_abstraction.py 27=addons/owned-channel-comms/scripts/preflight.py 28=bootstrap.py 29=chaosengine_harness.py 30=evals/code_evaluators.py 31=evals/error_analysis.py 32=evals/experiments/agentic-graders/grade.py 33=evals/experiments/harness-ab/score.py 34=evals/experiments/harness-uplift-55/bundle.py 35=evals/experiments/installer-url-cap/measure.py 36=evals/experiments/retrieve-router/score.py 37=evals/experiments/small-window-ab/fixture/pkg/catalog/items.py 38=evals/experiments/small-window-ab/fixture/pkg/pricing/discounts.py 39=evals/experiments/small-window-ab/fixture/pkg/reporting/summary.py 40=evals/experiments/small-window-ab/fixture/tests/test_order_pipeline.py 41=evals/experiments/small-window-ab/run_experiment.py 42=evals/guard_replay.py 43=harness/hooks/_part_loader.py 44=harness/hooks/continuation_gate.py 45=harness/hooks/delegation_gate.py 46=harness/hooks/fast_path.py 47=harness/hooks/guard.py 48=harness/hooks/guard_parts/00.py 49=harness/hooks/guard_parts/01.py 50=harness/hooks/guard_parts/02.py 51=harness/hooks/guard_parts/03.py 52=harness/hooks/hook_daemon.py 53=harness/hooks/kernel.py 54=harness/hooks/kernel_parts/00.py 55=harness/hooks/kernel_parts/01.py 56=harness/hooks/launch.py 57=harness/hooks/lifecycle.py 58=harness/hooks/read_dedupe.py 59=harness/hooks/receipt_shim.py 60=harness/hooks/reflection.py 61=harness/hooks/repeat_reminder.py 62=harness/hooks/retrieve_justification.py 63=harness/hooks/retrieve_justification_parts/00.py 64=harness/hooks/session_scratch.py 65=harness/hooks/test_router.py 66=harness/hooks/test_run_recorder.py 67=harness/packs/java/installer.py 68=harness/packs/java/maven_tools.py 69=harness/packs/shaft/detect.py 70=harness/packs/shaft/sync.py 71=harness/references/details/likeness_record_train.py 72=harness/rules/consent_stops.py 73=harness/rules/delegation_cycle.py 74=harness/rules/ethics_check.py 75=harness/rules/evidence_compose.py 76=harness/rules/gate_proven_red.py 77=harness/rules/mega_pr.py 78=harness/rules/memory_full_dump.py 79=harness/rules/operation_boundary.py 80=harness/rules/operation_boundary_pkg/parser.py 81=harness/rules/operation_boundary_pkg/policy.py 82=harness/rules/pdca_cap.py 83=harness/rules/pre_done_bridge.py 84=harness/rules/public_facts.py 85=harness/rules/quality_gate_tests.py 86=harness/rules/remote_credential_guard.py 87=harness/rules/status_board.py 88=harness/rules/verify_dropped.py 89=harness/rules/worker_budget.py 90=harness/runtime/addon_catalog.py 91=harness/runtime/architect_intake.py 92=harness/runtime/backups_watch.py 93=harness/runtime/bot_paste.py 94=harness/runtime/brain_cli.py 95=harness/runtime/ce_brief.py 96=harness/runtime/ce_ui.py 97=harness/runtime/ceremony_tier.py 98=harness/runtime/clean_evidence.py 99=harness/runtime/client_name_scrub.py 100=harness/runtime/commit_identity.py 101=harness/runtime/common.py 102=harness/runtime/conformance.py 103=harness/runtime/consumer_mode.py 104=harness/runtime/content_scan_preflight.py 105=harness/runtime/context_budget.py 106=harness/runtime/context_rot.py 107=harness/runtime/corpus_split.py 108=harness/runtime/deep_research.py 109=harness/runtime/delegate_return.py 110=harness/runtime/delegation_receipt.py 111=harness/runtime/delete_guard.py 112=harness/runtime/delete_guard_parts/00.py 113=harness/runtime/dependencies.py 114=harness/runtime/dependencies_parts/00.py 115=harness/runtime/dependencies_parts/01.py 116=harness/runtime/dependencies_parts/02.py 117=harness/runtime/dependencies_parts/03.py 118=harness/runtime/dod.py 119=harness/runtime/draft_skill_pr.py 120=harness/runtime/enhancement_disposition.py 121=harness/runtime/explore.py 122=harness/runtime/external_reflection.py 123=harness/runtime/force_push_approve.py 124=harness/runtime/gate_fail_closed.py 125=harness/runtime/genai_spans.py 126=harness/runtime/git_hooks.py 127=harness/runtime/grok_lean_config.py 128=harness/runtime/grok_model_load.py 129=harness/runtime/handoff_receipt.py 130=harness/runtime/harness_index.py 131=harness/runtime/harness_map.py 132=harness/runtime/harness_mindset.py 133=harness/runtime/headless_review.py 134=harness/runtime/heuristics.py 135=harness/runtime/honesty.py 136=harness/runtime/hook_surfaces.py 137=harness/runtime/hook_timing.py 138=harness/runtime/hosts.py 139=harness/runtime/hosts_parts/00.py 140=harness/runtime/hosts_parts/02.py 141=harness/runtime/hosts_parts/03.py 142=harness/runtime/hosts_parts/05.py 143=harness/runtime/hosts_parts/06.py 144=harness/runtime/identity_md.py 145=harness/runtime/insight_extract.py 146=harness/runtime/install_config.py 147=harness/runtime/install_options.py 148=harness/runtime/installer_ux/corners.py 149=harness/runtime/installer_ux/errors.py 150=harness/runtime/installer_ux/preview.py 151=harness/runtime/installer_ux/wizard.py 152=harness/runtime/instruction_mode.py 153=harness/runtime/intent_converge.py 154=harness/runtime/issue_repository.py 155=harness/runtime/jobs.py 156=harness/runtime/learn_traces.py 157=harness/runtime/learn_traces_mrv.py 158=harness/runtime/learning.py 159=harness/runtime/learning_counters.py 160=harness/runtime/learning_session.py 161=harness/runtime/live_task.py 162=harness/runtime/loop_runner.py 163=harness/runtime/mcp_policy.py 164=harness/runtime/memory_provenance.py 165=harness/runtime/memory_save.py 166=harness/runtime/mempalace_fast_mine.py 167=harness/runtime/mempalace_privacy.py 168=harness/runtime/meta_optimize.py 169=harness/runtime/mobile_retro.py 170=harness/runtime/model_routing.py 171=harness/runtime/moving_channel_pin.py 172=harness/runtime/official_self_heal.py 173=harness/runtime/orchestrator_state.py 174=harness/runtime/org_lessons.py 175=harness/runtime/org_lessons_parts/config.py 176=harness/runtime/org_lessons_parts/gates.py 177=harness/runtime/org_lessons_parts/hub_git.py 178=harness/runtime/org_lessons_parts/learning.py 179=harness/runtime/org_lessons_parts/pack.py 180=harness/runtime/org_lessons_parts/propose.py 181=harness/runtime/org_lessons_parts/redact.py 182=harness/runtime/org_lessons_parts/retrieval.py 183=harness/runtime/org_lessons_parts/review.py 184=harness/runtime/org_lessons_parts/schema.py 185=harness/runtime/org_lessons_parts/sync.py 186=harness/runtime/overlay_match.py 187=harness/runtime/owner_gate.py 188=harness/runtime/owner_stop.py 189=harness/runtime/pack_binding.py 190=harness/runtime/phase_ledger.py 191=harness/runtime/plan_cli.py 192=harness/runtime/plan_gate.py 193=harness/runtime/plan_model.py 194=harness/runtime/plan_render.py 195=harness/runtime/plan_sticky.py 196=harness/runtime/pr_watch.py 197=harness/runtime/pre_done_review.py 198=harness/runtime/prerequisites.py 199=harness/runtime/profile_installs.py 200=harness/runtime/progress_log.py 201=harness/runtime/prompt_evolve.py 202=harness/runtime/radio_silence.py 203=harness/runtime/repo_layout.py 204=harness/runtime/requirements_file.py 205=harness/runtime/retrieve.py 206=harness/runtime/retrieve_parts/00.py 207=harness/runtime/retrieve_parts/01.py 208=harness/runtime/review_packet.py 209=harness/runtime/rules_source.py 210=harness/runtime/sdlc_flows.py 211=harness/runtime/secret_guard.py 212=harness/runtime/self_modify.py 213=harness/runtime/session_logs.py 214=harness/runtime/session_token_usage.py 215=harness/runtime/significance.py 216=harness/runtime/silent_verify.py 217=harness/runtime/skill_compress_audit.py 218=harness/runtime/state_bundle.py 219=harness/runtime/stores.py 220=harness/runtime/stores_parts/00.py 221=harness/runtime/stores_parts/01.py 222=harness/runtime/stores_parts/02.py 223=harness/runtime/supply_chain.py 224=harness/runtime/task_launch_key.py 225=harness/runtime/task_ledger.py 226=harness/runtime/token_economy.py 227=harness/runtime/tool_output_store.py 228=harness/runtime/trace_recorder.py 229=harness/runtime/unchanged_turns.py 230=harness/runtime/update_check.py 231=harness/runtime/user_layer.py 232=harness/runtime/user_overlay.py 233=harness/runtime/user_paths.py 234=harness/runtime/verify_turn.py 235=harness/runtime/wake_pack.py 236=harness/runtime/windows_py_shim.py 237=harness/runtime/workflow_induce.py 238=harness/runtime/worktree_overlay.py 239=harness/skills/local-agency/scripts/assert_parent_rog_shell.py 240=harness/skills/local-agency/scripts/delegate.py 241=harness/skills/local-agency/scripts/design_turn_gate.py 242=harness/skills/local-agency/scripts/dispatch.py 243=harness/skills/local-agency/scripts/executor_brief.py 244=harness/skills/local-agency/scripts/require_rog_freetoken.py 245=harness/skills/local-agency/scripts/tests/test_assert_parent_rog_shell.py 246=harness/skills/local-agency/scripts/tip_preflight.py 247=harness/skills/local-agency/scripts/worker_ce_entry.py 248=harness/skills/local-runtimes/scripts/colibri/probe.py 249=harness/skills/local-runtimes/scripts/freetoken/probe.py 250=harness/skills/local-runtimes/scripts/local-coding-delegate/hardware_probe.py 251=harness/skills/local-runtimes/scripts/local-coding-delegate/probe_hardware.py 252=harness/skills/local-runtimes/scripts/local-openai-compat/budget.py 253=harness/skills/local-runtimes/scripts/local-openai-compat/kv_probe.py 254=harness/skills/local-runtimes/scripts/local-openai-compat/probe.py 255=harness/skills/local-runtimes/scripts/local-openai-compat/verify.py 256=harness/skills/local-runtimes/scripts/omniroute/proof.py 257=harness/skills/local-runtimes/scripts/omniroute/runner.py 258=harness/skills/local-runtimes/scripts/omniroute/runner_pkg/engine.py 259=harness/tool.py 260=harness/vendor/icm-architect/skills/icm-architect/scripts/index.py 261=harness/vendor/icm-architect/skills/icm-architect/scripts/links.py 262=harness/vendor/icm-architect/skills/icm-architect/scripts/quotes.py 263=harness/vendor/icm-architect/skills/icm-architect/scripts/viz.py 264=install.py 265=installer/bootstrap.py 266=installer/bootstrap_parts/00.py 267=installer/bootstrap_parts/03.py 268=installer/bootstrap_parts/05.py 269=installer/bootstrap_parts/06.py 270=installer/cli.py 271=installer/install.py 272=installer/install_parts/00.py 273=installer/install_parts/01.py 274=installer/install_parts/02.py 275=installer/install_parts/04.py 276=installer/install_parts/05.py 277=installer/install_parts/06.py 278=installer/install_parts/08.py 279=tool.py | required | all | python | runtime | fails closed |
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
| database-testing | Use for schema, migrations, ACID, concurrency, and query-plan checks. | harness/skills/database-testing/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| docs-hygiene | Use when editing source-of-truth docs or status tables: three sources, Done / In progress / Not started, and live hour formulas. On demand only. | harness/skills/docs-hygiene/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| e2e-scenario-orchestration | Use for one journey across web, mobile, API, and database with deterministic data. | harness/skills/e2e-scenario-orchestration/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| engineering-craft | Use for language-agnostic construction standards: clarity, explicit invariants, minimal surface. | harness/skills/engineering-craft/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| explore | Use when building or refreshing a cited project knowledge base from repos, OpenAPI, docs, and connectors. Run tool.py explore. Output stays in the user-owned overlay. | harness/skills/explore/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| git-cleanup | Use when a git worktree is dirty or another local branch or worktree exists. Ask before cleanup unless the session is unattended. | harness/skills/git-cleanup/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| incident-rca | Use for scientific debugging: reproduce, isolate, hypothesize, prove root cause, regression-proof. | harness/skills/incident-rca/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| kanban | Use when work has several deliverables, tickets, or delegates: board, WIP 1 writer + 2 review, pull rule, Definition of Done, findings fixed or filed. | harness/skills/kanban/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| learn-from-external-harnesses | Use when asked to scan, analyze, or learn from an external repository, skill set, or agent harness. | harness/skills/learn-from-external-harnesses/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| local-agency | Free-first writer path. Use before a host session writer whenever a free or local model can do the item, including OpenCode on a READY local runtime. | harness/skills/local-agency/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| local-runtimes | Use when the delegation ladder has already selected a local runtime. | harness/skills/local-runtimes/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| mobile-testing | Use when authoring or running Android or iOS UI tests: probe the host, then apply locator, deep-link, permission, and reset patterns. | harness/skills/mobile-testing/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| opencode-delegate | Use when the orchestrator should delegate one free local OpenCode writer pass instead of editing the tree. | harness/skills/opencode-delegate/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| owner-consult | Use for a read-only product decision before any scope is cut. | harness/skills/owner-consult/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| pre-done-self-review | Use before claiming Done, signing off, or handing off: reconcile every item. On demand only. | harness/skills/pre-done-self-review/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| product-discovery | Use when turning ambiguous asks into decision-ready specs, vertical slices, and measurable outcomes. | harness/skills/product-discovery/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| security-audit | Use when auditing a repository we own or designing executable security tests in that repository. An independent second pass confirms each finding. | harness/skills/security-audit/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| self-improve | Use after final delivery for a Learning Session. Harness lessons are GitHub issues; product lessons may queue. | harness/skills/self-improve/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| sre-operations | Use for production readiness, safe rollouts, observability, and resilience. | harness/skills/sre-operations/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| technical-presentations | Use when planning, building, or reviewing a technical talk or training deck. On demand only. | harness/skills/technical-presentations/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| test-engineering | Use when you route test analysis, coverage evidence, flake triage, and an ISO 29119 report. | harness/skills/test-engineering/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| test-env-setup | Use when a web, grid, mobile, or API test host needs tools: run the read-only doctor and ask before any install, pull, SDK download, or boot. | harness/skills/test-env-setup/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| unit-and-component-testing | Use for isolated unit tests, mounted component tests, and in-process service checks. | harness/skills/unit-and-component-testing/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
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

