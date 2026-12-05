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
| argparse | stdlib | 8,11,13,15,23,25,27,33,41,45,59,60,73,80,94,98,103,107,109,111,113,117,122,124,125,128,133,134,137,148,150,158,159,161,163,165,166,171,174,175,177,181,197,198,204,207,209,214,215,220,222,223,224,225,226,233,245,249,250,251,252,253,254,255,256,258,259,260,261,263,264,265,266,267,270,271,277,278,284 | required | all | python | runtime | fails closed |
| array | stdlib | 13 | required | all | python | runtime | fails closed |
| ast | stdlib | 87,115,134,258 | required | all | python | runtime | fails closed |
| atexit | stdlib | 56,277,278,284 | required | all | python | runtime | fails closed |
| base64 | stdlib | 50,142,219,240,256,277,278,284 | required | all | python | runtime | fails closed |
| binascii | stdlib | 219 | required | all | python | runtime | fails closed |
| bisect | stdlib | 274 | required | all | python | runtime | fails closed |
| calendar | stdlib | 199 | required | all | python | runtime | fails closed |
| collections | stdlib | 48,52,57,108,117,124,160,170,201,204,205,217,224,239,245,277,278 | required | all | python | runtime | fails closed |
| concurrent | stdlib | 19,277,278 | required | all | python | runtime | fails closed |
| contextlib | stdlib | 48,54,57,63,69,70,117,130,142,158,161,163,196,224,228,254,270,277,278,284 | required | all | python | runtime | fails closed |
| contextvars | stdlib | 115 | required | all | python | runtime | fails closed |
| copy | stdlib | 200 | required | all | python | runtime | fails closed |
| csv | stdlib | 33 | required | all | python | runtime | fails closed |
| ctypes | stdlib | 99,117,142,158,206,229,263,277,278 | required | all | python | runtime | fails closed |
| dataclasses | stdlib | 37,80,149,150,176,182,188 | required | all | python | runtime | fails closed |
| datetime | stdlib | 60,65,76,111,117,124,135,142,155,159,160,185,191,208,218,244,270,277,278,284 | required | all | python | runtime | fails closed |
| difflib | stdlib | 10,13,22,87,250 | required | all | python | runtime | fails closed |
| email | stdlib | 277,278 | required | all | python | runtime | fails closed |
| errno | stdlib | 56,70,117,142 | required | all | python | runtime | fails closed |
| fcntl | stdlib | 55,70,117,120,130,161,228,285 | required | all | python | runtime | fails closed |
| fnmatch | stdlib | 13,115,219,277,278 | required | all | python | runtime | fails closed |
| functools | stdlib | 176,196 | required | all | python | runtime | fails closed |
| glob | stdlib | 13,115 | required | all | python | runtime | fails closed |
| grp | stdlib | 270 | required | all | python | runtime | fails closed |
| hashlib | stdlib | 7,8,11,13,21,41,44,45,48,54,60,65,70,73,76,80,92,94,104,105,108,109,115,117,124,125,128,135,137,142,148,155,161,163,177,184,186,191,192,193,199,200,209,220,223,228,231,233,235,237,238,240,241,249,250,258,270,271,277,278,284 | required | all | python | runtime | fails closed |
| hmac | stdlib | 60,115,142 | required | all | python | runtime | fails closed |
| html | stdlib | 16,20,22,124,202 | required | all | python | runtime | fails closed |
| http | stdlib | 168 | required | all | python | runtime | fails closed |
| importlib | stdlib | 9,10,12,13,24,35,36,41,43,44,45,47,48,53,54,55,56,57,59,60,62,63,67,70,72,75,76,81,83,85,89,93,99,110,114,116,117,119,122,137,141,142,143,144,145,146,148,159,161,163,165,170,173,174,175,179,193,196,205,206,213,214,215,221,224,227,229,231,233,234,235,250,252,254,256,257,258,262,269,271,277,278,279,280,281,283,284,286,288 | required | all | python | runtime | fails closed |
| inspect | stdlib | 57,173,284 | required | all | python | runtime | fails closed |
| io | stdlib | 48,53,56,57,193,254,277,278 | required | all | python | runtime | fails closed |
| json | stdlib | 8,10,11,13,15,19,20,21,22,23,24,25,27,30,32,33,35,36,41,44,45,46,48,54,56,57,58,59,60,61,63,65,66,67,69,70,71,72,73,76,80,83,84,92,93,94,96,98,100,105,108,109,110,111,113,115,117,121,122,124,125,127,128,130,133,134,135,137,138,139,140,142,148,149,152,155,156,158,159,160,161,162,163,166,167,168,169,170,171,172,175,176,177,179,180,181,182,185,186,187,189,190,191,192,193,194,197,198,199,200,201,202,203,204,205,206,207,209,214,215,219,220,222,223,225,226,228,230,232,233,235,237,239,240,241,243,244,245,249,250,251,252,253,254,255,256,257,258,260,261,263,264,265,266,267,270,271,272,273,275,277,278,284 | required | all | python | runtime | fails closed |
| math | stdlib | 10,13,16,22,45,117,264 | required | all | python | runtime | fails closed |
| msvcrt | stdlib | 55,70,117,120,130,161,228,285 | required | all | python | runtime | fails closed |
| multiprocessing | stdlib | 176 | required | all | python | runtime | fails closed |
| ntpath | stdlib | 115 | required | all | python | runtime | fails closed |
| os | stdlib | 10,13,19,26,29,41,44,45,48,52,54,56,57,59,60,63,65,69,70,71,72,92,94,99,102,103,104,106,108,110,115,117,122,129,130,131,135,136,139,142,149,150,151,152,154,155,158,159,161,163,164,165,167,168,170,173,176,177,179,182,184,193,199,200,201,206,208,210,214,215,216,219,221,222,223,224,228,230,233,235,237,238,240,241,242,244,245,246,247,250,251,252,254,256,263,264,267,270,271,273,275,277,278,282,284,290 | required | all | python | runtime | fails closed |
| pathlib | stdlib | 4,7,8,9,10,11,12,13,14,15,19,20,21,22,23,24,25,26,27,28,29,32,33,34,35,36,41,43,44,45,46,47,48,52,53,54,56,57,58,59,60,62,63,65,67,69,70,71,72,73,75,76,77,80,81,83,84,85,88,89,91,92,93,94,96,97,98,99,100,101,102,103,104,105,106,107,108,109,110,111,113,114,115,116,117,122,124,125,126,127,128,129,130,131,132,133,134,135,137,138,139,140,141,142,147,148,149,150,151,152,153,154,155,156,158,159,160,161,162,163,164,165,166,167,168,170,171,173,174,175,176,177,179,180,181,182,184,185,186,187,188,189,190,191,192,193,194,196,197,198,199,200,201,202,203,205,206,207,208,209,210,211,212,213,214,215,216,217,218,219,220,221,222,223,224,225,226,227,228,229,230,231,232,233,234,235,236,237,238,239,240,241,242,243,244,245,246,248,249,250,251,252,253,254,255,256,257,258,259,262,263,264,267,269,270,271,272,273,274,275,276,277,278,282,283,284,291 | required | all | python | runtime | fails closed |
| platform | stdlib | 99,117,139,142,245,263,277,278 | required | all | python | runtime | fails closed |
| posixpath | stdlib | 48,115,228 | required | all | python | runtime | fails closed |
| pwd | stdlib | 270,290 | required | all | python | runtime | fails closed |
| py_compile | stdlib | 287 | required | all | python | runtime | fails closed |
| queue | stdlib | 70,169 | required | all | python | runtime | fails closed |
| random | stdlib | 31 | required | all | python | runtime | fails closed |
| re | stdlib | 5,10,13,16,19,20,21,22,23,24,25,26,27,30,31,33,36,41,45,48,49,54,56,57,58,60,63,65,66,67,69,70,71,72,74,75,77,79,80,82,83,86,87,88,90,91,92,93,99,100,103,104,105,107,108,109,110,112,115,117,121,123,124,125,128,130,131,134,135,137,138,142,148,155,156,157,158,159,160,161,163,164,167,170,171,174,177,182,183,188,190,191,193,195,197,200,203,205,206,209,212,214,215,216,217,218,219,220,222,223,225,226,228,231,233,237,239,244,245,247,249,252,253,254,255,258,259,264,270,271,272,273,274,275,277,278,284 | required | all | python | runtime | fails closed |
| runpy | stdlib | 28,29,50,118,214,236,276,277,278,282,284,287,291 | required | all | python | runtime | fails closed |
| secrets | stdlib | 60,70,115,117,142,168,184,193,199,228,254,284 | required | all | python | runtime | fails closed |
| shlex | stdlib | 13,45,48,60,63,115,117,142,165,201,229,236,240,254,270,277,278 | required | all | python | runtime | fails closed |
| shutil | stdlib | 13,19,20,25,29,33,41,48,69,70,72,73,94,99,103,117,121,122,129,130,135,142,149,154,158,164,165,176,179,184,187,192,201,205,206,219,228,233,240,244,246,250,252,254,258,260,261,264,266,270,271,277,278,282,284,288 | required | all | python | runtime | fails closed |
| signal | stdlib | 158,229,252,254,270,277,278,284 | required | all | python | runtime | fails closed |
| socket | stdlib | 52,99,158,230,251,256,257,277,278 | required | all | python | runtime | fails closed |
| sqlite3 | stdlib | 96,110,117,142,173,174,193,214,228,230,235,236 | required | all | python | runtime | fails closed |
| ssl | stdlib | 117,277,278 | required | all | python | runtime | fails closed |
| stat | stdlib | 69,70,115,117,129,135,142,165,216,240,246,270 | required | all | python | runtime | fails closed |
| statistics | stdlib | 10,33,41,113 | required | all | python | runtime | fails closed |
| struct | stdlib | 10,22 | required | all | python | runtime | fails closed |
| subprocess | stdlib | 10,13,19,20,29,33,35,41,44,45,48,60,63,65,68,69,70,73,83,88,94,99,101,102,103,106,110,115,117,121,122,126,129,130,135,142,155,158,161,163,164,165,168,169,170,176,184,187,193,200,201,203,204,205,206,214,216,219,224,226,228,233,244,246,247,250,252,254,257,258,263,264,270,271,277,278,282,284,288,289 | required | all | python | runtime | fails closed |
| sys | stdlib | 8,9,11,12,13,14,15,19,23,25,26,27,29,35,36,41,43,45,48,52,53,54,55,56,57,59,60,61,63,66,69,70,73,76,81,83,85,88,89,92,94,95,96,97,98,99,103,104,105,107,111,113,115,117,121,122,126,132,133,134,142,143,146,149,152,154,156,158,159,161,163,165,166,167,168,170,172,173,174,176,179,181,187,188,193,196,198,199,200,201,202,203,205,206,207,211,212,214,215,217,219,222,224,226,228,231,233,236,240,242,243,246,247,250,251,252,254,255,256,257,258,259,260,261,263,264,265,266,267,270,271,272,273,274,275,277,278,282,284,288,290,291 | required | all | python | runtime | fails closed |
| tarfile | stdlib | 117,193,277,278 | required | all | python | runtime | fails closed |
| tempfile | stdlib | 10,13,20,33,36,41,49,56,63,64,69,107,115,130,135,161,164,165,193,198,206,228,252,254,270,271,277,278,284,288 | required | all | python | runtime | fails closed |
| textwrap | stdlib | 33,87,99,277,278 | required | all | python | runtime | fails closed |
| threading | stdlib | 54,70,161,168,169,206,230,252,270,277,278 | required | all | python | runtime | fails closed |
| time | stdlib | 13,36,41,45,48,51,52,54,56,59,63,65,67,69,70,83,94,115,117,122,124,125,130,135,137,148,158,161,162,168,169,171,175,176,177,181,184,192,197,198,199,200,203,204,206,219,222,223,228,233,236,246,249,250,252,254,267,270,271,277,278,284 | required | all | python | runtime | fails closed |
| tomllib | stdlib | 105,130,149,164,170,193,200 | required | all | python | runtime | fails closed |
| traceback | stdlib | 152,277,278 | required | all | python | runtime | fails closed |
| types | stdlib | 54,196,254,277,278,284 | required | all | python | runtime | fails closed |
| typing | stdlib | 1,2,3,4,5,6,7,16,17,18,20,21,24,25,27,30,31,38,39,41,42,44,54,75,77,78,80,83,84,86,87,88,89,90,91,96,102,105,108,109,115,122,124,125,127,128,135,137,148,158,162,164,165,169,171,175,176,177,178,179,183,185,187,188,189,190,191,192,197,209,214,219,220,223,224,225,226,228,237,244,249,252,264,265,267,268,270 | required | all | python | runtime | fails closed |
| unicodedata | stdlib | 8,10,15 | required | all | python | runtime | fails closed |
| unittest | stdlib | 36,40 | required | all | python | runtime | fails closed |
| urllib | stdlib | 17,20,41,49,70,72,88,99,105,108,115,117,124,161,168,169,188,206,219,228,239,244,252,254,260,261,264,265,266,267,270,272,273,275,277,278,284 | required | all | python | runtime | fails closed |
| uuid | stdlib | 33,158 | required | all | python | runtime | fails closed |
| wave | stdlib | 10 | required | all | python | runtime | fails closed |
| winreg | stdlib | 69,117,118 | required | all | python | runtime | fails closed |
| xml | stdlib | 11,22,33,67 | required | all | python | runtime | fails closed |
| zipfile | stdlib | 10,11,22,117,155,271,277,281,284 | required | all | python | runtime | fails closed |
| files | path index for the rows above | 1=addons/design-skills/rules/avatar_likeness_gate.py 2=addons/design-skills/rules/cms_block_identity.py 3=addons/design-skills/rules/design_fix_loop.py 4=addons/design-skills/rules/no_probe_live.py 5=addons/design-skills/rules/orchestrator_pre_publish.py 6=addons/design-skills/rules/preview_at_real_width.py 7=addons/design-skills/rules/web_ui_gate.py 8=addons/design-skills/scripts/brief_contract.py 9=addons/design-skills/scripts/craft_qc.py 10=addons/design-skills/scripts/craft_qc_pkg/engine.py 11=addons/design-skills/scripts/deck_audit.py 12=addons/design-skills/scripts/design_qc.py 13=addons/design-skills/scripts/design_qc_pkg/engine.py 14=addons/design-skills/scripts/design_round.py 15=addons/design-skills/scripts/glyph_coverage.py 16=addons/design-skills/scripts/hosted_cms_gates.py 17=addons/design-skills/scripts/hosted_cms_live.py 18=addons/design-skills/scripts/human_cue.py 19=addons/design-skills/scripts/linkcheck.py 20=addons/design-skills/scripts/liveseo_gates.py 21=addons/design-skills/scripts/motion_graphics_gate.py 22=addons/design-skills/scripts/surface_qc.py 23=addons/design-skills/scripts/title_scope_gate.py 24=addons/design-skills/scripts/uncaptioned_speech.py 25=addons/design-skills/scripts/watch_pack.py 26=addons/job-search/scripts/check_abstraction.py 27=addons/owned-channel-comms/scripts/preflight.py 28=bootstrap.py 29=chaosengine_harness.py 30=evals/code_evaluators.py 31=evals/error_analysis.py 32=evals/experiments/agentic-graders/grade.py 33=evals/experiments/harness-ab/score.py 34=evals/experiments/harness-uplift-55/bundle.py 35=evals/experiments/installer-url-cap/measure.py 36=evals/experiments/retrieve-router/score.py 37=evals/experiments/small-window-ab/fixture/pkg/catalog/items.py 38=evals/experiments/small-window-ab/fixture/pkg/pricing/discounts.py 39=evals/experiments/small-window-ab/fixture/pkg/reporting/summary.py 40=evals/experiments/small-window-ab/fixture/tests/test_order_pipeline.py 41=evals/experiments/small-window-ab/run_experiment.py 42=evals/guard_replay.py 43=harness/hooks/_part_loader.py 44=harness/hooks/continuation_gate.py 45=harness/hooks/delegation_gate.py 46=harness/hooks/fast_path.py 47=harness/hooks/guard.py 48=harness/hooks/guard_parts/00.py 49=harness/hooks/guard_parts/01.py 50=harness/hooks/guard_parts/02.py 51=harness/hooks/guard_parts/03.py 52=harness/hooks/hook_daemon.py 53=harness/hooks/kernel.py 54=harness/hooks/kernel_parts/00.py 55=harness/hooks/kernel_parts/01.py 56=harness/hooks/launch.py 57=harness/hooks/lifecycle.py 58=harness/hooks/read_dedupe.py 59=harness/hooks/receipt_shim.py 60=harness/hooks/reflection.py 61=harness/hooks/repeat_reminder.py 62=harness/hooks/retrieve_justification.py 63=harness/hooks/retrieve_justification_parts/00.py 64=harness/hooks/retrieve_justification_parts/01.py 65=harness/hooks/session_scratch.py 66=harness/hooks/test_router.py 67=harness/hooks/test_run_recorder.py 68=harness/hooks/win_hook.py 69=harness/packs/java/installer.py 70=harness/packs/java/maven_tools.py 71=harness/packs/shaft/detect.py 72=harness/packs/shaft/sync.py 73=harness/references/details/likeness_record_train.py 74=harness/rules/consent_stops.py 75=harness/rules/delegation_cycle.py 76=harness/rules/ethics_check.py 77=harness/rules/evidence_compose.py 78=harness/rules/gate_proven_red.py 79=harness/rules/mega_pr.py 80=harness/rules/memory_full_dump.py 81=harness/rules/operation_boundary.py 82=harness/rules/operation_boundary_pkg/parser.py 83=harness/rules/operation_boundary_pkg/policy.py 84=harness/rules/pdca_cap.py 85=harness/rules/pre_done_bridge.py 86=harness/rules/public_facts.py 87=harness/rules/quality_gate_tests.py 88=harness/rules/remote_credential_guard.py 89=harness/rules/status_board.py 90=harness/rules/verify_dropped.py 91=harness/rules/worker_budget.py 92=harness/runtime/addon_catalog.py 93=harness/runtime/architect_intake.py 94=harness/runtime/backups_watch.py 95=harness/runtime/bot_paste.py 96=harness/runtime/brain_bridge.py 97=harness/runtime/brain_cli.py 98=harness/runtime/ce_brief.py 99=harness/runtime/ce_ui.py 100=harness/runtime/ceremony_tier.py 101=harness/runtime/clean_evidence.py 102=harness/runtime/client_name_scrub.py 103=harness/runtime/commit_identity.py 104=harness/runtime/common.py 105=harness/runtime/conformance.py 106=harness/runtime/consumer_mode.py 107=harness/runtime/content_scan_preflight.py 108=harness/runtime/context_budget.py 109=harness/runtime/context_rot.py 110=harness/runtime/corpus_split.py 111=harness/runtime/deep_research.py 112=harness/runtime/delegate_return.py 113=harness/runtime/delegation_receipt.py 114=harness/runtime/delete_guard.py 115=harness/runtime/delete_guard_parts/00.py 116=harness/runtime/dependencies.py 117=harness/runtime/dependencies_parts/00.py 118=harness/runtime/dependencies_parts/01.py 119=harness/runtime/dependencies_parts/02.py 120=harness/runtime/dependencies_parts/03.py 121=harness/runtime/dod.py 122=harness/runtime/draft_skill_pr.py 123=harness/runtime/enhancement_disposition.py 124=harness/runtime/explore.py 125=harness/runtime/external_reflection.py 126=harness/runtime/force_push_approve.py 127=harness/runtime/gate_fail_closed.py 128=harness/runtime/genai_spans.py 129=harness/runtime/git_hooks.py 130=harness/runtime/grok_lean_config.py 131=harness/runtime/grok_model_load.py 132=harness/runtime/handoff_receipt.py 133=harness/runtime/harness_index.py 134=harness/runtime/harness_map.py 135=harness/runtime/harness_mindset.py 136=harness/runtime/headless_review.py 137=harness/runtime/heuristics.py 138=harness/runtime/honesty.py 139=harness/runtime/hook_surfaces.py 140=harness/runtime/hook_timing.py 141=harness/runtime/hosts.py 142=harness/runtime/hosts_parts/00.py 143=harness/runtime/hosts_parts/02.py 144=harness/runtime/hosts_parts/03.py 145=harness/runtime/hosts_parts/05.py 146=harness/runtime/hosts_parts/06.py 147=harness/runtime/identity_md.py 148=harness/runtime/insight_extract.py 149=harness/runtime/install_config.py 150=harness/runtime/install_options.py 151=harness/runtime/installer_ux/corners.py 152=harness/runtime/installer_ux/errors.py 153=harness/runtime/installer_ux/preview.py 154=harness/runtime/installer_ux/wizard.py 155=harness/runtime/instruction_mode.py 156=harness/runtime/intent_converge.py 157=harness/runtime/issue_repository.py 158=harness/runtime/jobs.py 159=harness/runtime/learn_traces.py 160=harness/runtime/learn_traces_mrv.py 161=harness/runtime/learning.py 162=harness/runtime/learning_counters.py 163=harness/runtime/learning_session.py 164=harness/runtime/live_task.py 165=harness/runtime/loop_runner.py 166=harness/runtime/mcp_cli.py 167=harness/runtime/mcp_cli_config.py 168=harness/runtime/mcp_cli_lease.py 169=harness/runtime/mcp_cli_transport.py 170=harness/runtime/mcp_policy.py 171=harness/runtime/memory_provenance.py 172=harness/runtime/memory_save.py 173=harness/runtime/mempalace_fast_mine.py 174=harness/runtime/mempalace_privacy.py 175=harness/runtime/meta_optimize.py 176=harness/runtime/mobile_retro.py 177=harness/runtime/model_routing.py 178=harness/runtime/moving_channel_pin.py 179=harness/runtime/official_self_heal.py 180=harness/runtime/orchestrator_state.py 181=harness/runtime/org_lessons.py 182=harness/runtime/org_lessons_parts/config.py 183=harness/runtime/org_lessons_parts/gates.py 184=harness/runtime/org_lessons_parts/hub_git.py 185=harness/runtime/org_lessons_parts/learning.py 186=harness/runtime/org_lessons_parts/pack.py 187=harness/runtime/org_lessons_parts/propose.py 188=harness/runtime/org_lessons_parts/redact.py 189=harness/runtime/org_lessons_parts/retrieval.py 190=harness/runtime/org_lessons_parts/review.py 191=harness/runtime/org_lessons_parts/schema.py 192=harness/runtime/org_lessons_parts/sync.py 193=harness/runtime/overlay_match.py 194=harness/runtime/owner_gate.py 195=harness/runtime/owner_stop.py 196=harness/runtime/pack_binding.py 197=harness/runtime/phase_ledger.py 198=harness/runtime/plan_cli.py 199=harness/runtime/plan_gate.py 200=harness/runtime/plan_model.py 201=harness/runtime/plan_pane.py 202=harness/runtime/plan_render.py 203=harness/runtime/plan_sticky.py 204=harness/runtime/pr_watch.py 205=harness/runtime/pre_done_review.py 206=harness/runtime/prerequisites.py 207=harness/runtime/profile_installs.py 208=harness/runtime/progress_log.py 209=harness/runtime/prompt_evolve.py 210=harness/runtime/radio_silence.py 211=harness/runtime/repo_layout.py 212=harness/runtime/requirements_file.py 213=harness/runtime/retrieve.py 214=harness/runtime/retrieve_parts/00.py 215=harness/runtime/retrieve_parts/01.py 216=harness/runtime/review_packet.py 217=harness/runtime/rules_source.py 218=harness/runtime/sdlc_flows.py 219=harness/runtime/secret_guard.py 220=harness/runtime/self_modify.py 221=harness/runtime/session_logs.py 222=harness/runtime/session_token_usage.py 223=harness/runtime/significance.py 224=harness/runtime/silent_verify.py 225=harness/runtime/skill_compress_audit.py 226=harness/runtime/state_bundle.py 227=harness/runtime/stores.py 228=harness/runtime/stores_parts/00.py 229=harness/runtime/stores_parts/01.py 230=harness/runtime/stores_parts/02.py 231=harness/runtime/supply_chain.py 232=harness/runtime/task_launch_key.py 233=harness/runtime/task_ledger.py 234=harness/runtime/test_report.py 235=harness/runtime/token_economy.py 236=harness/runtime/tool_output_store.py 237=harness/runtime/trace_recorder.py 238=harness/runtime/unchanged_turns.py 239=harness/runtime/update_check.py 240=harness/runtime/user_layer.py 241=harness/runtime/user_overlay.py 242=harness/runtime/user_paths.py 243=harness/runtime/verify_turn.py 244=harness/runtime/version_resolver.py 245=harness/runtime/wake_pack.py 246=harness/runtime/win_fs.py 247=harness/runtime/windows_py_shim.py 248=harness/runtime/worker_entry.py 249=harness/runtime/workflow_induce.py 250=harness/runtime/worktree_overlay.py 251=harness/skills/local-agency/scripts/assert_parent_rog_shell.py 252=harness/skills/local-agency/scripts/delegate.py 253=harness/skills/local-agency/scripts/design_turn_gate.py 254=harness/skills/local-agency/scripts/dispatch.py 255=harness/skills/local-agency/scripts/executor_brief.py 256=harness/skills/local-agency/scripts/require_rog_freetoken.py 257=harness/skills/local-agency/scripts/tests/test_assert_parent_rog_shell.py 258=harness/skills/local-agency/scripts/tip_preflight.py 259=harness/skills/local-agency/scripts/worker_ce_entry.py 260=harness/skills/local-runtimes/scripts/colibri/probe.py 261=harness/skills/local-runtimes/scripts/freetoken/probe.py 262=harness/skills/local-runtimes/scripts/local-coding-delegate/hardware_probe.py 263=harness/skills/local-runtimes/scripts/local-coding-delegate/probe_hardware.py 264=harness/skills/local-runtimes/scripts/local-openai-compat/budget.py 265=harness/skills/local-runtimes/scripts/local-openai-compat/kv_probe.py 266=harness/skills/local-runtimes/scripts/local-openai-compat/probe.py 267=harness/skills/local-runtimes/scripts/local-openai-compat/verify.py 268=harness/skills/local-runtimes/scripts/omniroute/proof.py 269=harness/skills/local-runtimes/scripts/omniroute/runner.py 270=harness/skills/local-runtimes/scripts/omniroute/runner_pkg/engine.py 271=harness/tool.py 272=harness/vendor/icm-architect/skills/icm-architect/scripts/index.py 273=harness/vendor/icm-architect/skills/icm-architect/scripts/links.py 274=harness/vendor/icm-architect/skills/icm-architect/scripts/quotes.py 275=harness/vendor/icm-architect/skills/icm-architect/scripts/viz.py 276=install.py 277=installer/bootstrap.py 278=installer/bootstrap_parts/00.py 279=installer/bootstrap_parts/03.py 280=installer/bootstrap_parts/05.py 281=installer/bootstrap_parts/06.py 282=installer/cli.py 283=installer/install.py 284=installer/install_parts/00.py 285=installer/install_parts/01.py 286=installer/install_parts/02.py 287=installer/install_parts/04.py 288=installer/install_parts/05.py 289=installer/install_parts/06.py 290=installer/install_parts/08.py 291=tool.py | required | all | python | runtime | fails closed |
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
| brain-retrieval | Callers, impact, and why a decision was made. | harness/skills/brain-retrieval/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| chaos-engine | Canonical provider-neutral skill router and working contract. Use at the start of every task, on every host, in every main thread and delegate, before discovery, planning, edits, or answering. | harness/skills/chaos-engine/SKILL.md | required | all hosts | core or pinned vendor installer | canonical skill | required skill blocks routing; optional skill reports capability gap |
| ci-cd | Use when PR merge waits are long or CI/CD is being designed, audited, or sped up. | harness/skills/ci-cd/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| codebase-onboarding | Use when entering an unfamiliar repository to map topology, domain, invariants, verification, and risk before edits. | harness/skills/codebase-onboarding/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| data-and-ai-systems | Use for data pipelines, contracts, and production AI/LLM/agent systems. | harness/skills/data-and-ai-systems/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| database-testing | Use for schema, migrations, ACID, concurrency, and query-plan checks. | harness/skills/database-testing/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| docs-hygiene | Use when editing source-of-truth docs or status tables: three sources, Done / In progress / Not started, and live hour formulas. On demand only. | harness/skills/docs-hygiene/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| e2e-scenario-orchestration | Use for one journey across web, mobile, API, and database with deterministic data. | harness/skills/e2e-scenario-orchestration/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| engineering-craft | Use for language-agnostic construction standards: clarity, explicit invariants, minimal surface. | harness/skills/engineering-craft/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| explore | Use when refreshing a knowledge base. Run tool.py explore. | harness/skills/explore/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| git-cleanup | Use when a git worktree is dirty or another local branch or worktree exists. Ask before cleanup unless the session is unattended. | harness/skills/git-cleanup/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| incident-rca | Use for scientific debugging: reproduce, isolate, hypothesize, prove root cause, regression-proof. | harness/skills/incident-rca/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| kanban | Use when work has several deliverables, tickets, or delegates: board, WIP 1 writer + 2 review, pull rule, Definition of Done, findings fixed or filed. | harness/skills/kanban/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| learn-from-external-harnesses | Use when asked to scan, analyze, or learn from an external repository, skill set, or agent harness. | harness/skills/learn-from-external-harnesses/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| local-agency | Free-first writer path. Use before a host session writer whenever a free or local model can do the item, including OpenCode on a READY local runtime. | harness/skills/local-agency/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| local-runtimes | Use when the delegation ladder has already selected a local runtime. | harness/skills/local-runtimes/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| mcp-cli | Call MCP through tool.py mcp. A lease is opt-in. | harness/skills/mcp-cli/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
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

