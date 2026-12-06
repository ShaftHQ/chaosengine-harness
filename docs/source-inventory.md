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
| argparse | stdlib | 8,11,13,15,24,26,28,29,30,36,44,45,46,50,65,66,79,86,102,106,111,115,117,119,121,125,130,132,133,136,141,142,145,156,158,167,168,170,172,174,175,180,183,184,186,190,206,207,213,216,218,223,224,229,231,233,234,235,236,243,256,260,261,262,263,264,265,266,267,269,270,271,272,274,275,276,277,278,281,282,288,289,295 | required | all | python | runtime | fails closed |
| array | stdlib | 13 | required | all | python | runtime | fails closed |
| ast | stdlib | 93,123,142,269 | required | all | python | runtime | fails closed |
| atexit | stdlib | 62,288,289,295 | required | all | python | runtime | fails closed |
| base64 | stdlib | 55,150,161,228,251,267,288,289,295 | required | all | python | runtime | fails closed |
| binascii | stdlib | 228 | required | all | python | runtime | fails closed |
| bisect | stdlib | 285 | required | all | python | runtime | fails closed |
| calendar | stdlib | 208 | required | all | python | runtime | fails closed |
| collections | stdlib | 53,57,63,116,125,132,169,179,210,213,214,226,234,250,256,288,289 | required | all | python | runtime | fails closed |
| concurrent | stdlib | 19,288,289 | required | all | python | runtime | fails closed |
| contextlib | stdlib | 53,60,63,69,75,76,104,125,138,150,167,170,172,205,224,234,238,247,265,281,288,289,295 | required | all | python | runtime | fails closed |
| contextvars | stdlib | 123 | required | all | python | runtime | fails closed |
| copy | stdlib | 209 | required | all | python | runtime | fails closed |
| csv | stdlib | 36,45 | required | all | python | runtime | fails closed |
| ctypes | stdlib | 107,125,150,167,215,239,274,288,289 | required | all | python | runtime | fails closed |
| dataclasses | stdlib | 40,86,157,158,185,191,197 | required | all | python | runtime | fails closed |
| datetime | stdlib | 30,66,71,82,119,125,132,143,150,164,168,169,194,200,217,227,255,281,288,289,295 | required | all | python | runtime | fails closed |
| difflib | stdlib | 10,13,22,93,261 | required | all | python | runtime | fails closed |
| email | stdlib | 288,289 | required | all | python | runtime | fails closed |
| errno | stdlib | 62,76,125,150 | required | all | python | runtime | fails closed |
| fcntl | stdlib | 61,76,125,128,138,170,238,296 | required | all | python | runtime | fails closed |
| fnmatch | stdlib | 13,123,228,288,289 | required | all | python | runtime | fails closed |
| functools | stdlib | 185,205 | required | all | python | runtime | fails closed |
| glob | stdlib | 13,123 | required | all | python | runtime | fails closed |
| grp | stdlib | 281 | required | all | python | runtime | fails closed |
| hashlib | stdlib | 7,8,11,13,21,23,44,45,49,50,53,58,60,66,71,76,79,82,86,99,102,112,113,116,117,123,125,132,133,136,143,145,150,156,161,164,170,172,186,193,195,200,201,202,208,209,218,229,233,238,241,243,246,248,249,251,252,260,261,269,281,282,288,289,295 | required | all | python | runtime | fails closed |
| hmac | stdlib | 66,123,150 | required | all | python | runtime | fails closed |
| html | stdlib | 16,20,22,132,211 | required | all | python | runtime | fails closed |
| http | stdlib | 177 | required | all | python | runtime | fails closed |
| importlib | stdlib | 9,10,12,13,25,38,39,44,48,49,50,52,53,58,59,60,61,62,63,64,65,66,68,69,73,76,78,81,82,87,89,91,95,98,100,107,118,122,124,125,127,130,143,145,149,150,151,152,153,154,156,168,170,172,174,179,182,183,184,188,202,205,214,215,222,223,224,230,234,237,239,241,243,244,246,261,263,265,267,268,269,273,280,282,288,289,290,291,292,294,295,297,299 | required | all | python | runtime | fails closed |
| inspect | stdlib | 63,182,295 | required | all | python | runtime | fails closed |
| io | stdlib | 53,59,62,63,202,265,288,289 | required | all | python | runtime | fails closed |
| json | stdlib | 8,10,11,13,15,19,20,21,22,23,24,25,26,28,29,30,33,35,36,38,39,44,45,49,50,51,53,58,60,62,63,64,65,66,67,69,71,72,73,75,76,77,78,79,82,86,89,90,99,100,101,102,104,106,108,113,116,117,118,119,121,123,125,129,130,132,133,135,136,138,141,142,143,145,146,147,148,150,156,157,160,161,164,165,167,168,169,170,171,172,175,176,177,178,179,180,181,184,185,186,188,189,190,191,194,195,196,198,199,200,201,202,203,206,207,208,209,210,211,212,213,214,215,216,218,223,224,228,229,231,232,233,235,236,238,240,242,243,246,248,250,251,252,254,255,256,260,261,262,263,264,265,266,267,268,269,271,272,274,275,276,277,278,281,282,283,284,286,288,289,295 | required | all | python | runtime | fails closed |
| math | stdlib | 10,13,16,22,50,125,275 | required | all | python | runtime | fails closed |
| msvcrt | stdlib | 61,76,125,128,138,170,238,296 | required | all | python | runtime | fails closed |
| multiprocessing | stdlib | 185 | required | all | python | runtime | fails closed |
| ntpath | stdlib | 123 | required | all | python | runtime | fails closed |
| os | stdlib | 10,13,19,27,32,44,49,50,53,57,60,62,63,65,66,69,71,75,76,77,78,99,101,102,107,110,111,112,114,116,118,123,125,130,137,138,139,143,144,147,150,157,158,159,160,162,163,164,167,168,170,172,173,174,176,177,179,182,185,186,188,191,193,202,208,209,210,215,217,219,223,224,225,228,230,231,232,233,234,238,240,243,246,248,249,251,252,253,255,256,257,258,261,262,263,265,267,274,275,278,281,282,284,286,288,289,293,295,301 | required | all | python | runtime | fails closed |
| pathlib | stdlib | 4,7,8,9,10,11,12,13,14,15,19,20,21,22,23,24,25,26,27,28,29,30,31,32,35,36,37,38,39,44,45,46,48,49,50,51,52,53,57,58,59,60,62,63,64,65,66,68,69,71,73,75,76,77,78,79,81,82,83,86,87,89,90,91,94,95,97,98,99,100,101,102,104,105,106,107,108,109,110,111,112,113,114,115,116,117,118,119,121,122,123,124,125,130,132,133,134,135,136,137,138,139,140,141,142,143,145,146,147,148,149,150,155,156,157,158,159,160,161,163,164,165,167,168,169,170,171,172,173,174,175,176,177,179,180,182,183,184,185,186,188,189,190,191,193,194,195,196,197,198,199,200,201,202,203,205,206,207,208,209,210,211,212,214,215,216,217,218,219,220,221,222,223,224,225,226,227,228,229,230,231,232,233,234,235,236,237,238,239,240,241,242,243,244,246,247,248,249,250,251,252,253,254,255,256,257,259,260,261,262,263,264,265,266,267,268,269,270,273,274,275,278,280,281,282,283,284,285,286,287,288,289,293,294,295,302 | required | all | python | runtime | fails closed |
| platform | stdlib | 107,125,147,150,256,274,288,289 | required | all | python | runtime | fails closed |
| posixpath | stdlib | 53,123,238 | required | all | python | runtime | fails closed |
| pwd | stdlib | 281,301 | required | all | python | runtime | fails closed |
| py_compile | stdlib | 298 | required | all | python | runtime | fails closed |
| queue | stdlib | 76,178 | required | all | python | runtime | fails closed |
| random | stdlib | 34 | required | all | python | runtime | fails closed |
| re | stdlib | 5,10,13,16,19,20,21,22,24,25,26,27,28,30,33,34,36,39,44,46,50,53,54,60,62,63,64,66,69,71,72,73,75,76,77,78,80,81,83,85,86,88,89,92,93,94,96,97,99,100,107,108,111,112,113,115,116,117,118,120,123,125,129,131,132,133,136,138,139,142,143,145,146,150,156,164,165,166,167,168,169,170,172,173,176,179,180,183,186,191,192,197,199,200,202,204,206,209,212,214,215,218,221,223,224,225,226,227,228,229,231,232,233,235,236,238,241,243,245,248,250,255,256,258,260,263,264,265,266,269,270,275,281,282,283,284,285,286,288,289,295 | required | all | python | runtime | fails closed |
| runpy | stdlib | 31,32,55,126,141,223,247,287,288,289,293,295,298,302 | required | all | python | runtime | fails closed |
| secrets | stdlib | 66,76,123,125,150,177,193,202,208,238,265,295 | required | all | python | runtime | fails closed |
| shlex | stdlib | 13,49,50,53,66,69,123,125,150,174,210,239,247,251,263,265,281,288,289 | required | all | python | runtime | fails closed |
| shutil | stdlib | 13,19,20,26,32,36,44,53,75,76,78,79,102,107,111,125,129,130,137,138,143,150,157,163,167,173,174,185,188,193,196,201,210,214,215,228,232,238,243,251,255,257,261,263,265,269,271,272,275,277,281,282,288,289,293,295,299 | required | all | python | runtime | fails closed |
| signal | stdlib | 167,239,263,265,281,288,289,295 | required | all | python | runtime | fails closed |
| socket | stdlib | 57,107,167,240,262,267,268,288,289 | required | all | python | runtime | fails closed |
| sqlite3 | stdlib | 104,118,125,150,182,183,202,223,238,240,246,247 | required | all | python | runtime | fails closed |
| ssl | stdlib | 125,288,289 | required | all | python | runtime | fails closed |
| stat | stdlib | 75,76,123,125,137,143,150,174,225,251,257,281 | required | all | python | runtime | fails closed |
| statistics | stdlib | 10,36,44,121 | required | all | python | runtime | fails closed |
| struct | stdlib | 10,22 | required | all | python | runtime | fails closed |
| subprocess | stdlib | 10,13,19,20,32,36,38,44,49,50,53,66,69,71,74,75,76,79,89,94,102,107,109,110,111,114,118,123,125,129,130,134,137,138,143,150,164,167,170,172,173,174,177,178,179,185,193,196,202,209,210,212,213,214,215,223,225,228,232,234,236,238,243,255,257,258,261,263,265,268,269,274,275,281,282,288,289,293,295,299,300 | required | all | python | runtime | fails closed |
| sys | stdlib | 8,9,11,12,13,14,15,19,23,24,26,27,28,29,30,32,38,39,44,48,50,53,57,59,60,61,62,63,65,66,67,69,72,75,76,79,82,87,89,91,94,95,98,99,102,103,104,105,106,107,111,112,113,115,119,121,123,125,129,130,134,140,141,142,150,151,154,157,160,162,163,165,167,168,170,172,174,175,176,177,179,181,182,183,185,188,190,196,197,202,205,207,208,209,210,211,212,214,215,216,220,221,223,224,226,228,231,234,236,238,241,243,247,251,253,254,257,258,261,262,263,265,266,267,268,269,270,271,272,274,275,276,277,278,281,282,283,284,285,286,288,289,293,295,299,301,302 | required | all | python | runtime | fails closed |
| tarfile | stdlib | 125,202,288,289 | required | all | python | runtime | fails closed |
| tempfile | stdlib | 10,13,20,36,39,44,54,62,69,70,75,115,123,138,143,170,173,174,202,207,215,238,263,265,281,282,288,289,295,299 | required | all | python | runtime | fails closed |
| textwrap | stdlib | 36,93,107,288,289 | required | all | python | runtime | fails closed |
| threading | stdlib | 60,76,101,170,177,178,215,240,263,281,288,289 | required | all | python | runtime | fails closed |
| time | stdlib | 13,39,44,50,53,56,57,58,60,62,65,69,71,73,75,76,89,101,102,123,125,130,132,133,138,143,145,156,167,170,171,177,178,180,184,185,186,190,193,201,206,207,208,209,212,213,215,228,231,232,233,238,243,247,257,260,261,263,265,278,281,282,288,289,295 | required | all | python | runtime | fails closed |
| tomllib | stdlib | 113,138,157,173,179,202,209,232 | required | all | python | runtime | fails closed |
| traceback | stdlib | 160,288,289 | required | all | python | runtime | fails closed |
| types | stdlib | 60,98,205,265,288,289,295 | required | all | python | runtime | fails closed |
| typing | stdlib | 1,2,3,4,5,6,7,16,17,18,20,21,25,26,30,33,34,41,42,44,47,49,60,81,83,84,86,89,90,92,93,94,95,96,97,104,110,113,116,117,123,130,132,133,135,136,143,145,156,167,171,173,174,178,180,184,185,186,187,188,192,194,196,197,198,199,200,201,206,218,223,228,229,233,234,235,236,238,248,255,260,263,275,276,278,279,281 | required | all | python | runtime | fails closed |
| unicodedata | stdlib | 8,10,15 | required | all | python | runtime | fails closed |
| unittest | stdlib | 39,43 | required | all | python | runtime | fails closed |
| urllib | stdlib | 17,20,44,54,76,78,94,107,113,116,123,125,132,170,177,178,197,215,228,238,250,255,263,265,271,272,275,276,277,278,281,283,284,286,288,289,295 | required | all | python | runtime | fails closed |
| uuid | stdlib | 36,167 | required | all | python | runtime | fails closed |
| wave | stdlib | 10 | required | all | python | runtime | fails closed |
| winreg | stdlib | 75,125,126 | required | all | python | runtime | fails closed |
| xml | stdlib | 11,22,36,73 | required | all | python | runtime | fails closed |
| zipfile | stdlib | 10,11,22,125,164,282,288,292,295 | required | all | python | runtime | fails closed |
| zoneinfo | stdlib | 30 | required | all | python | runtime | fails closed |
| files | path index for the rows above | 1=addons/design-skills/rules/avatar_likeness_gate.py 2=addons/design-skills/rules/cms_block_identity.py 3=addons/design-skills/rules/design_fix_loop.py 4=addons/design-skills/rules/no_probe_live.py 5=addons/design-skills/rules/orchestrator_pre_publish.py 6=addons/design-skills/rules/preview_at_real_width.py 7=addons/design-skills/rules/web_ui_gate.py 8=addons/design-skills/scripts/brief_contract.py 9=addons/design-skills/scripts/craft_qc.py 10=addons/design-skills/scripts/craft_qc_pkg/engine.py 11=addons/design-skills/scripts/deck_audit.py 12=addons/design-skills/scripts/design_qc.py 13=addons/design-skills/scripts/design_qc_pkg/engine.py 14=addons/design-skills/scripts/design_round.py 15=addons/design-skills/scripts/glyph_coverage.py 16=addons/design-skills/scripts/hosted_cms_gates.py 17=addons/design-skills/scripts/hosted_cms_live.py 18=addons/design-skills/scripts/human_cue.py 19=addons/design-skills/scripts/linkcheck.py 20=addons/design-skills/scripts/liveseo_gates.py 21=addons/design-skills/scripts/motion_graphics_gate.py 22=addons/design-skills/scripts/surface_qc.py 23=addons/design-skills/scripts/sync_brand_pack.py 24=addons/design-skills/scripts/title_scope_gate.py 25=addons/design-skills/scripts/uncaptioned_speech.py 26=addons/design-skills/scripts/watch_pack.py 27=addons/job-search/scripts/check_abstraction.py 28=addons/job-search/scripts/check_posting.py 29=addons/job-search/scripts/tracker_lint.py 30=addons/owned-channel-comms/scripts/preflight.py 31=bootstrap.py 32=chaosengine_harness.py 33=evals/code_evaluators.py 34=evals/error_analysis.py 35=evals/experiments/agentic-graders/grade.py 36=evals/experiments/harness-ab/score.py 37=evals/experiments/harness-uplift-55/bundle.py 38=evals/experiments/installer-url-cap/measure.py 39=evals/experiments/retrieve-router/score.py 40=evals/experiments/small-window-ab/fixture/pkg/catalog/items.py 41=evals/experiments/small-window-ab/fixture/pkg/pricing/discounts.py 42=evals/experiments/small-window-ab/fixture/pkg/reporting/summary.py 43=evals/experiments/small-window-ab/fixture/tests/test_order_pipeline.py 44=evals/experiments/small-window-ab/run_experiment.py 45=evals/experiments/vague-task-ab/analyze.py 46=evals/experiments/vague-task-ab/run_arm.py 47=evals/guard_replay.py 48=harness/hooks/_part_loader.py 49=harness/hooks/continuation_gate.py 50=harness/hooks/delegation_gate.py 51=harness/hooks/fast_path.py 52=harness/hooks/guard.py 53=harness/hooks/guard_parts/00.py 54=harness/hooks/guard_parts/01.py 55=harness/hooks/guard_parts/02.py 56=harness/hooks/guard_parts/03.py 57=harness/hooks/hook_daemon.py 58=harness/hooks/hook_dedupe.py 59=harness/hooks/kernel.py 60=harness/hooks/kernel_parts/00.py 61=harness/hooks/kernel_parts/01.py 62=harness/hooks/launch.py 63=harness/hooks/lifecycle.py 64=harness/hooks/read_dedupe.py 65=harness/hooks/receipt_shim.py 66=harness/hooks/reflection.py 67=harness/hooks/repeat_reminder.py 68=harness/hooks/retrieve_justification.py 69=harness/hooks/retrieve_justification_parts/00.py 70=harness/hooks/retrieve_justification_parts/01.py 71=harness/hooks/session_scratch.py 72=harness/hooks/test_router.py 73=harness/hooks/test_run_recorder.py 74=harness/hooks/win_hook.py 75=harness/packs/java/installer.py 76=harness/packs/java/maven_tools.py 77=harness/packs/shaft/detect.py 78=harness/packs/shaft/sync.py 79=harness/references/details/likeness_record_train.py 80=harness/rules/consent_stops.py 81=harness/rules/delegation_cycle.py 82=harness/rules/ethics_check.py 83=harness/rules/evidence_compose.py 84=harness/rules/gate_proven_red.py 85=harness/rules/mega_pr.py 86=harness/rules/memory_full_dump.py 87=harness/rules/operation_boundary.py 88=harness/rules/operation_boundary_pkg/parser.py 89=harness/rules/operation_boundary_pkg/policy.py 90=harness/rules/pdca_cap.py 91=harness/rules/pre_done_bridge.py 92=harness/rules/public_facts.py 93=harness/rules/quality_gate_tests.py 94=harness/rules/remote_credential_guard.py 95=harness/rules/status_board.py 96=harness/rules/verify_dropped.py 97=harness/rules/worker_budget.py 98=harness/runtime/_loader.py 99=harness/runtime/addon_catalog.py 100=harness/runtime/architect_intake.py 101=harness/runtime/atomic_io.py 102=harness/runtime/backups_watch.py 103=harness/runtime/bot_paste.py 104=harness/runtime/brain_bridge.py 105=harness/runtime/brain_cli.py 106=harness/runtime/ce_brief.py 107=harness/runtime/ce_ui.py 108=harness/runtime/ceremony_tier.py 109=harness/runtime/clean_evidence.py 110=harness/runtime/client_name_scrub.py 111=harness/runtime/commit_identity.py 112=harness/runtime/common.py 113=harness/runtime/conformance.py 114=harness/runtime/consumer_mode.py 115=harness/runtime/content_scan_preflight.py 116=harness/runtime/context_budget.py 117=harness/runtime/context_rot.py 118=harness/runtime/corpus_split.py 119=harness/runtime/deep_research.py 120=harness/runtime/delegate_return.py 121=harness/runtime/delegation_receipt.py 122=harness/runtime/delete_guard.py 123=harness/runtime/delete_guard_parts/00.py 124=harness/runtime/dependencies.py 125=harness/runtime/dependencies_parts/00.py 126=harness/runtime/dependencies_parts/01.py 127=harness/runtime/dependencies_parts/02.py 128=harness/runtime/dependencies_parts/03.py 129=harness/runtime/dod.py 130=harness/runtime/draft_skill_pr.py 131=harness/runtime/enhancement_disposition.py 132=harness/runtime/explore.py 133=harness/runtime/external_reflection.py 134=harness/runtime/force_push_approve.py 135=harness/runtime/gate_fail_closed.py 136=harness/runtime/genai_spans.py 137=harness/runtime/git_hooks.py 138=harness/runtime/grok_lean_config.py 139=harness/runtime/grok_model_load.py 140=harness/runtime/handoff_receipt.py 141=harness/runtime/harness_index.py 142=harness/runtime/harness_map.py 143=harness/runtime/harness_mindset.py 144=harness/runtime/headless_review.py 145=harness/runtime/heuristics.py 146=harness/runtime/honesty.py 147=harness/runtime/hook_surfaces.py 148=harness/runtime/hook_timing.py 149=harness/runtime/hosts.py 150=harness/runtime/hosts_parts/00.py 151=harness/runtime/hosts_parts/02.py 152=harness/runtime/hosts_parts/03.py 153=harness/runtime/hosts_parts/05.py 154=harness/runtime/hosts_parts/06.py 155=harness/runtime/identity_md.py 156=harness/runtime/insight_extract.py 157=harness/runtime/install_config.py 158=harness/runtime/install_options.py 159=harness/runtime/installer_ux/corners.py 160=harness/runtime/installer_ux/errors.py 161=harness/runtime/installer_ux/preview.py 162=harness/runtime/installer_ux/rich_ui.py 163=harness/runtime/installer_ux/wizard.py 164=harness/runtime/instruction_mode.py 165=harness/runtime/intent_converge.py 166=harness/runtime/issue_repository.py 167=harness/runtime/jobs.py 168=harness/runtime/learn_traces.py 169=harness/runtime/learn_traces_mrv.py 170=harness/runtime/learning.py 171=harness/runtime/learning_counters.py 172=harness/runtime/learning_session.py 173=harness/runtime/live_task.py 174=harness/runtime/loop_runner.py 175=harness/runtime/mcp_cli.py 176=harness/runtime/mcp_cli_config.py 177=harness/runtime/mcp_cli_lease.py 178=harness/runtime/mcp_cli_transport.py 179=harness/runtime/mcp_policy.py 180=harness/runtime/memory_provenance.py 181=harness/runtime/memory_save.py 182=harness/runtime/mempalace_fast_mine.py 183=harness/runtime/mempalace_privacy.py 184=harness/runtime/meta_optimize.py 185=harness/runtime/mobile_retro.py 186=harness/runtime/model_routing.py 187=harness/runtime/moving_channel_pin.py 188=harness/runtime/official_self_heal.py 189=harness/runtime/orchestrator_state.py 190=harness/runtime/org_lessons.py 191=harness/runtime/org_lessons_parts/config.py 192=harness/runtime/org_lessons_parts/gates.py 193=harness/runtime/org_lessons_parts/hub_git.py 194=harness/runtime/org_lessons_parts/learning.py 195=harness/runtime/org_lessons_parts/pack.py 196=harness/runtime/org_lessons_parts/propose.py 197=harness/runtime/org_lessons_parts/redact.py 198=harness/runtime/org_lessons_parts/retrieval.py 199=harness/runtime/org_lessons_parts/review.py 200=harness/runtime/org_lessons_parts/schema.py 201=harness/runtime/org_lessons_parts/sync.py 202=harness/runtime/overlay_match.py 203=harness/runtime/owner_gate.py 204=harness/runtime/owner_stop.py 205=harness/runtime/pack_binding.py 206=harness/runtime/phase_ledger.py 207=harness/runtime/plan_cli.py 208=harness/runtime/plan_gate.py 209=harness/runtime/plan_model.py 210=harness/runtime/plan_pane.py 211=harness/runtime/plan_render.py 212=harness/runtime/plan_sticky.py 213=harness/runtime/pr_watch.py 214=harness/runtime/pre_done_review.py 215=harness/runtime/prerequisites.py 216=harness/runtime/profile_installs.py 217=harness/runtime/progress_log.py 218=harness/runtime/prompt_evolve.py 219=harness/runtime/radio_silence.py 220=harness/runtime/repo_layout.py 221=harness/runtime/requirements_file.py 222=harness/runtime/retrieve.py 223=harness/runtime/retrieve_parts/00.py 224=harness/runtime/retrieve_parts/01.py 225=harness/runtime/review_packet.py 226=harness/runtime/rules_source.py 227=harness/runtime/sdlc_flows.py 228=harness/runtime/secret_guard.py 229=harness/runtime/self_modify.py 230=harness/runtime/session_logs.py 231=harness/runtime/session_token_usage.py 232=harness/runtime/setup_optimizer.py 233=harness/runtime/significance.py 234=harness/runtime/silent_verify.py 235=harness/runtime/skill_compress_audit.py 236=harness/runtime/state_bundle.py 237=harness/runtime/stores.py 238=harness/runtime/stores_parts/00.py 239=harness/runtime/stores_parts/01.py 240=harness/runtime/stores_parts/02.py 241=harness/runtime/supply_chain.py 242=harness/runtime/task_launch_key.py 243=harness/runtime/task_ledger.py 244=harness/runtime/test_report.py 245=harness/runtime/ticket_evidence.py 246=harness/runtime/token_economy.py 247=harness/runtime/tool_output_store.py 248=harness/runtime/trace_recorder.py 249=harness/runtime/unchanged_turns.py 250=harness/runtime/update_check.py 251=harness/runtime/user_layer.py 252=harness/runtime/user_overlay.py 253=harness/runtime/user_paths.py 254=harness/runtime/verify_turn.py 255=harness/runtime/version_resolver.py 256=harness/runtime/wake_pack.py 257=harness/runtime/win_fs.py 258=harness/runtime/windows_py_shim.py 259=harness/runtime/worker_entry.py 260=harness/runtime/workflow_induce.py 261=harness/runtime/worktree_overlay.py 262=harness/skills/local-agency/scripts/assert_parent_rog_shell.py 263=harness/skills/local-agency/scripts/delegate.py 264=harness/skills/local-agency/scripts/design_turn_gate.py 265=harness/skills/local-agency/scripts/dispatch.py 266=harness/skills/local-agency/scripts/executor_brief.py 267=harness/skills/local-agency/scripts/require_rog_freetoken.py 268=harness/skills/local-agency/scripts/tests/test_assert_parent_rog_shell.py 269=harness/skills/local-agency/scripts/tip_preflight.py 270=harness/skills/local-agency/scripts/worker_ce_entry.py 271=harness/skills/local-runtimes/scripts/colibri/probe.py 272=harness/skills/local-runtimes/scripts/freetoken/probe.py 273=harness/skills/local-runtimes/scripts/local-coding-delegate/hardware_probe.py 274=harness/skills/local-runtimes/scripts/local-coding-delegate/probe_hardware.py 275=harness/skills/local-runtimes/scripts/local-openai-compat/budget.py 276=harness/skills/local-runtimes/scripts/local-openai-compat/kv_probe.py 277=harness/skills/local-runtimes/scripts/local-openai-compat/probe.py 278=harness/skills/local-runtimes/scripts/local-openai-compat/verify.py 279=harness/skills/local-runtimes/scripts/omniroute/proof.py 280=harness/skills/local-runtimes/scripts/omniroute/runner.py 281=harness/skills/local-runtimes/scripts/omniroute/runner_pkg/engine.py 282=harness/tool.py 283=harness/vendor/icm-architect/skills/icm-architect/scripts/index.py 284=harness/vendor/icm-architect/skills/icm-architect/scripts/links.py 285=harness/vendor/icm-architect/skills/icm-architect/scripts/quotes.py 286=harness/vendor/icm-architect/skills/icm-architect/scripts/viz.py 287=install.py 288=installer/bootstrap.py 289=installer/bootstrap_parts/00.py 290=installer/bootstrap_parts/03.py 291=installer/bootstrap_parts/05.py 292=installer/bootstrap_parts/06.py 293=installer/cli.py 294=installer/install.py 295=installer/install_parts/00.py 296=installer/install_parts/01.py 297=installer/install_parts/02.py 298=installer/install_parts/04.py 299=installer/install_parts/05.py 300=installer/install_parts/06.py 301=installer/install_parts/08.py 302=tool.py | required | all | python | runtime | fails closed |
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
| brain-retrieval | Use when tracing callers, impact, and why a decision was made. | harness/skills/brain-retrieval/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| chaos-engine | Use at task start on every host: canonical ChaosEngine router for main threads and delegates. | harness/skills/chaos-engine/SKILL.md | required | all hosts | core or pinned vendor installer | canonical skill | required skill blocks routing; optional skill reports capability gap |
| ci-cd | Use when PR merge waits are long or CI/CD is being designed, audited, or sped up. | harness/skills/ci-cd/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| codebase-onboarding | Use when entering an unfamiliar repository to map topology, domain, invariants, verification, and risk before edits. | harness/skills/codebase-onboarding/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| data-and-ai-systems | Use for data pipelines, contracts, and production AI/LLM/agent systems. | harness/skills/data-and-ai-systems/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| database-testing | Use for schema, migrations, ACID, concurrency, and query-plan checks. | harness/skills/database-testing/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| docs-hygiene | Use when editing source-of-truth docs or status tables: three sources, Done / In progress / Not started, and live hour formulas. On demand only. | harness/skills/docs-hygiene/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| e2e-scenario-orchestration | Use for one journey across web, mobile, API, and database with deterministic data. | harness/skills/e2e-scenario-orchestration/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| engineering-craft | Use for language-agnostic construction standards: clarity, explicit invariants, minimal surface. | harness/skills/engineering-craft/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| explore | Use when refreshing a project knowledge base. Run tool.py explore. | harness/skills/explore/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| git-cleanup | Use when a git worktree is dirty or another local branch or worktree exists. Ask before cleanup unless the session is unattended. | harness/skills/git-cleanup/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| incident-rca | Use for scientific debugging: reproduce, isolate, hypothesize, prove root cause, regression-proof. | harness/skills/incident-rca/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| kanban | Use when work has several deliverables, tickets, or delegates: board, WIP 1 writer + 2 review, pull rule, Definition of Done, findings fixed or filed. | harness/skills/kanban/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| learn-from-external-harnesses | Use when asked to scan, analyze, or learn from an external repository, skill set, or agent harness. | harness/skills/learn-from-external-harnesses/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| local-agency | Free-first writer path. Use before a host session writer whenever a free or local model can do the item. | harness/skills/local-agency/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| local-runtimes | Use when the delegation ladder has already selected a local runtime. | harness/skills/local-runtimes/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| mcp-cli | Use tool.py mcp to call one MCP server. A lease is opt-in only. | harness/skills/mcp-cli/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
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

