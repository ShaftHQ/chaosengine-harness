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
| argparse | stdlib | 8,11,13,15,24,26,28,29,30,36,44,45,46,50,66,67,77,80,87,101,104,108,113,117,119,121,122,124,128,133,134,136,137,140,144,146,147,150,161,163,170,173,174,176,178,180,181,186,189,190,192,196,212,214,220,224,226,231,232,237,239,241,242,243,244,251,264,268,269,270,271,272,273,274,275,277,278,279,280,282,283,284,285,286,289,290,296,297,303 | required | all | python | runtime | fails closed |
| array | stdlib | 13 | required | all | python | runtime | fails closed |
| ast | stdlib | 94,126,147,277 | required | all | python | runtime | fails closed |
| atexit | stdlib | 63,214,296,297,303 | required | all | python | runtime | fails closed |
| base64 | stdlib | 56,144,155,166,170,236,259,275,296,297,303 | required | all | python | runtime | fails closed |
| binascii | stdlib | 236 | required | all | python | runtime | fails closed |
| bisect | stdlib | 293 | required | all | python | runtime | fails closed |
| calendar | stdlib | 215 | required | all | python | runtime | fails closed |
| collections | stdlib | 54,58,64,79,102,118,128,136,175,185,217,220,221,234,242,258,264,296,297 | required | all | python | runtime | fails closed |
| concurrent | stdlib | 19,296,297 | required | all | python | runtime | fails closed |
| contextlib | stdlib | 54,58,61,64,70,76,77,106,128,142,155,173,176,178,211,223,232,242,246,255,273,289,296,297,303 | required | all | python | runtime | fails closed |
| contextvars | stdlib | 126 | required | all | python | runtime | fails closed |
| copy | stdlib | 216 | required | all | python | runtime | fails closed |
| csv | stdlib | 36,45 | required | all | python | runtime | fails closed |
| ctypes | stdlib | 109,128,155,222,223,247,282,296,297 | required | all | python | runtime | fails closed |
| dataclasses | stdlib | 40,87,162,163,191,197,203 | required | all | python | runtime | fails closed |
| datetime | stdlib | 30,67,72,83,122,128,133,136,148,155,169,170,174,175,200,206,225,235,263,289,296,297,303 | required | all | python | runtime | fails closed |
| difflib | stdlib | 10,13,22,94,269 | required | all | python | runtime | fails closed |
| email | stdlib | 296,297 | required | all | python | runtime | fails closed |
| errno | stdlib | 63,77,128,155 | required | all | python | runtime | fails closed |
| fcntl | stdlib | 62,77,128,131,142,176,246,304 | required | all | python | runtime | fails closed |
| fnmatch | stdlib | 13,126,236,296,297 | required | all | python | runtime | fails closed |
| functools | stdlib | 191,211 | required | all | python | runtime | fails closed |
| glob | stdlib | 13,126 | required | all | python | runtime | fails closed |
| grp | stdlib | 289 | required | all | python | runtime | fails closed |
| hashlib | stdlib | 7,8,11,13,21,23,44,45,49,50,51,54,57,58,59,61,67,70,72,77,80,83,87,100,101,102,104,114,115,118,119,126,128,133,136,137,140,148,150,155,161,166,169,176,178,192,199,201,206,207,208,215,216,217,226,237,241,246,249,251,254,256,257,259,260,268,269,277,289,290,296,297,303 | required | all | python | runtime | fails closed |
| hmac | stdlib | 58,67,126,155 | required | all | python | runtime | fails closed |
| html | stdlib | 16,20,22,136,144,170,218 | required | all | python | runtime | fails closed |
| http | stdlib | 183 | required | all | python | runtime | fails closed |
| importlib | stdlib | 9,10,12,13,25,32,38,39,44,48,49,50,53,54,58,59,60,61,62,63,64,65,66,67,69,70,74,77,79,82,83,88,90,92,96,99,101,102,107,109,120,125,127,128,130,134,148,150,154,155,156,157,158,159,161,174,176,178,180,185,188,189,190,194,208,211,216,221,222,230,231,232,238,242,245,247,249,251,252,254,269,271,273,275,276,277,281,288,290,296,297,298,299,300,302,303,305,307,309 | required | all | python | runtime | fails closed |
| inspect | stdlib | 64,188,303 | required | all | python | runtime | fails closed |
| io | stdlib | 54,58,60,63,64,208,273,296,297 | required | all | python | runtime | fails closed |
| json | stdlib | 8,10,11,13,15,19,20,21,22,23,24,25,26,28,29,30,33,35,36,38,39,44,45,49,50,51,52,54,58,59,61,63,64,65,66,67,68,70,72,73,74,76,77,78,79,80,83,87,90,91,100,101,102,103,104,106,108,110,115,118,119,120,121,122,124,126,128,132,133,134,136,137,139,140,142,144,146,147,148,150,151,152,153,155,161,162,165,166,169,170,171,173,174,175,176,177,178,181,182,183,184,185,186,187,190,191,192,194,195,196,197,200,201,202,204,205,206,207,208,209,212,213,214,215,216,217,218,219,220,221,222,224,226,231,232,236,237,239,240,241,243,244,246,248,250,251,254,256,258,259,260,262,263,264,268,269,270,271,272,273,274,275,276,277,279,280,282,283,284,285,286,289,290,291,292,294,296,297,303 | required | all | python | runtime | fails closed |
| math | stdlib | 10,13,16,22,50,128,144,231,283 | required | all | python | runtime | fails closed |
| msvcrt | stdlib | 62,77,128,131,142,176,246,304 | required | all | python | runtime | fails closed |
| multiprocessing | stdlib | 191 | required | all | python | runtime | fails closed |
| ntpath | stdlib | 126 | required | all | python | runtime | fails closed |
| os | stdlib | 10,13,19,27,44,49,50,51,54,58,61,62,63,64,66,67,70,72,76,77,78,79,100,101,102,103,104,107,109,112,113,114,116,118,120,126,128,133,134,141,142,143,144,148,149,152,155,162,163,164,165,167,168,169,170,173,174,176,178,179,180,182,183,185,188,191,192,194,197,199,208,213,214,215,216,217,222,223,225,227,228,231,232,233,236,238,239,240,241,242,246,248,251,254,256,257,259,260,261,263,264,265,266,269,270,271,273,275,282,283,286,289,290,292,294,296,297,301,303,310 | required | all | python | runtime | fails closed |
| pathlib | stdlib | 4,7,8,9,10,11,12,13,14,15,19,20,21,22,23,24,25,26,27,28,29,30,31,32,35,36,37,38,39,44,45,46,48,49,50,51,52,53,54,58,59,60,61,63,64,65,66,67,69,70,72,74,76,77,78,79,80,82,83,84,87,88,90,91,92,95,96,98,99,100,101,102,103,104,106,107,108,109,110,111,112,113,114,115,116,117,118,119,120,121,122,124,125,126,127,128,133,134,136,137,138,139,140,141,142,143,144,145,146,147,148,150,151,152,153,154,155,160,161,162,163,164,165,166,168,169,170,171,173,174,175,176,177,178,179,180,181,182,183,185,186,188,189,190,191,192,194,195,196,197,199,200,201,202,203,204,205,206,207,208,209,211,212,213,214,215,216,217,218,219,220,221,222,223,224,225,226,227,228,229,230,231,232,233,234,235,236,237,238,239,240,241,242,243,244,245,246,247,248,249,250,251,252,254,255,256,257,258,259,260,261,262,263,264,265,267,268,269,270,271,272,273,274,275,276,277,278,281,282,283,286,288,289,290,291,292,293,294,295,296,297,301,302,303,311 | required | all | python | runtime | fails closed |
| platform | stdlib | 109,128,152,155,264,282,296,297 | required | all | python | runtime | fails closed |
| posixpath | stdlib | 54,126,246 | required | all | python | runtime | fails closed |
| pwd | stdlib | 289,310 | required | all | python | runtime | fails closed |
| py_compile | stdlib | 306 | required | all | python | runtime | fails closed |
| queue | stdlib | 77,184 | required | all | python | runtime | fails closed |
| random | stdlib | 34 | required | all | python | runtime | fails closed |
| re | stdlib | 5,10,13,16,19,20,21,22,24,25,26,27,28,30,33,34,36,39,44,46,50,51,54,55,61,63,64,65,67,70,72,73,74,76,77,78,79,81,82,84,86,87,89,90,93,94,95,97,98,100,101,102,106,109,110,113,114,115,117,118,119,120,123,126,128,132,133,135,136,137,140,142,143,144,146,147,148,150,151,155,161,169,170,171,172,173,174,175,176,178,179,182,185,186,189,192,197,198,203,205,206,208,210,212,213,216,218,219,220,221,222,226,229,231,232,233,234,235,236,237,239,240,241,243,244,246,249,251,253,256,258,263,264,266,268,271,272,273,274,277,278,283,289,290,291,292,293,294,296,297,303 | required | all | python | runtime | fails closed |
| runpy | stdlib | 31,56,129,146,231,255,295,296,297,301,303,306,311 | required | all | python | runtime | fails closed |
| secrets | stdlib | 58,67,77,126,128,155,183,199,208,215,246,273,303 | required | all | python | runtime | fails closed |
| shlex | stdlib | 13,49,50,54,67,70,90,126,128,155,180,217,247,255,259,271,273,289,296,297 | required | all | python | runtime | fails closed |
| shutil | stdlib | 13,19,20,26,36,44,54,76,77,78,79,80,104,109,113,128,132,134,141,142,144,148,155,162,168,170,173,179,180,191,194,199,202,207,214,217,221,222,223,236,240,246,251,259,263,265,269,271,273,277,279,280,283,285,289,290,296,297,301,303,307 | required | all | python | runtime | fails closed |
| signal | stdlib | 173,214,223,247,271,273,289,296,297,303,305 | required | all | python | runtime | fails closed |
| socket | stdlib | 58,109,173,248,270,275,276,296,297 | required | all | python | runtime | fails closed |
| sqlite3 | stdlib | 106,120,128,155,188,189,208,231,246,248,254,255 | required | all | python | runtime | fails closed |
| ssl | stdlib | 128,296,297 | required | all | python | runtime | fails closed |
| stat | stdlib | 76,77,126,128,141,148,155,180,233,259,265,289 | required | all | python | runtime | fails closed |
| statistics | stdlib | 10,36,44,124 | required | all | python | runtime | fails closed |
| struct | stdlib | 10,22,144 | required | all | python | runtime | fails closed |
| subprocess | stdlib | 10,13,19,20,36,38,44,49,50,54,67,70,72,75,76,77,79,80,90,95,104,109,111,112,113,116,120,121,126,128,132,134,138,141,142,144,148,155,169,170,173,176,178,179,180,183,184,185,191,199,202,208,216,217,219,220,221,222,223,231,233,236,240,242,244,246,251,259,263,265,266,269,271,273,276,277,282,283,289,290,296,297,301,303,307,308 | required | all | python | runtime | fails closed |
| sys | stdlib | 8,9,11,12,13,14,15,19,23,24,26,27,28,29,30,38,39,44,48,50,54,58,60,61,62,63,64,66,67,68,70,73,76,77,78,79,80,83,88,90,92,95,96,99,100,101,104,105,106,107,108,109,113,114,115,117,122,124,126,128,132,133,134,138,144,145,146,147,155,156,159,162,165,167,168,170,171,173,174,176,178,180,181,182,183,185,187,188,189,191,194,196,202,203,208,211,213,214,215,216,217,218,219,221,222,223,224,228,229,231,232,234,236,239,242,244,246,249,251,255,259,261,262,265,266,269,270,271,273,274,275,276,277,278,279,280,282,283,284,285,286,289,290,291,292,293,294,296,297,301,303,307,310,311 | required | all | python | runtime | fails closed |
| tarfile | stdlib | 128,208,296,297 | required | all | python | runtime | fails closed |
| tempfile | stdlib | 10,13,20,36,39,44,50,55,58,63,70,71,76,79,117,126,142,148,176,179,180,208,214,222,246,261,271,273,289,290,296,297,303,307 | required | all | python | runtime | fails closed |
| textwrap | stdlib | 36,94,109,218,296,297 | required | all | python | runtime | fails closed |
| threading | stdlib | 61,77,103,176,183,184,217,222,248,271,289,296,297 | required | all | python | runtime | fails closed |
| time | stdlib | 13,39,44,50,51,54,57,58,59,61,63,64,66,70,72,74,76,77,90,101,102,103,104,126,128,134,136,137,142,148,150,161,173,176,177,183,184,186,190,191,192,196,199,207,212,213,214,215,216,217,218,219,220,222,223,236,239,240,241,246,251,255,265,268,269,271,273,286,289,290,296,297,303 | required | all | python | runtime | fails closed |
| tomllib | stdlib | 50,115,118,142,162,179,185,208,216,240 | required | all | python | runtime | fails closed |
| traceback | stdlib | 165,296,297 | required | all | python | runtime | fails closed |
| types | stdlib | 61,99,211,273,296,297,303 | required | all | python | runtime | fails closed |
| typing | stdlib | 1,2,3,4,5,6,7,16,17,18,20,21,25,26,30,33,34,41,42,44,47,49,61,82,84,85,87,90,91,93,94,95,96,97,98,106,112,115,118,119,121,126,134,136,137,139,140,144,148,150,161,170,173,177,179,180,184,186,190,191,192,193,194,198,200,202,203,204,205,206,207,212,226,231,236,237,241,242,243,244,246,256,263,268,271,283,284,286,287,289 | required | all | python | runtime | fails closed |
| unicodedata | stdlib | 8,10,15 | required | all | python | runtime | fails closed |
| unittest | stdlib | 39,43 | required | all | python | runtime | fails closed |
| urllib | stdlib | 17,20,44,55,77,79,95,109,115,118,126,128,136,144,170,176,183,184,203,222,236,246,258,263,271,273,279,280,283,284,285,286,289,291,292,294,296,297,303 | required | all | python | runtime | fails closed |
| uuid | stdlib | 36,173 | required | all | python | runtime | fails closed |
| wave | stdlib | 10,144 | required | all | python | runtime | fails closed |
| winreg | stdlib | 76,128,129 | required | all | python | runtime | fails closed |
| xml | stdlib | 11,22,36,74 | required | all | python | runtime | fails closed |
| zipfile | stdlib | 10,11,22,128,169,290,296,300,303 | required | all | python | runtime | fails closed |
| zoneinfo | stdlib | 30 | required | all | python | runtime | fails closed |
| files | path index for the rows above | 1=addons/design-skills/rules/avatar_likeness_gate.py 2=addons/design-skills/rules/cms_block_identity.py 3=addons/design-skills/rules/design_fix_loop.py 4=addons/design-skills/rules/no_probe_live.py 5=addons/design-skills/rules/orchestrator_pre_publish.py 6=addons/design-skills/rules/preview_at_real_width.py 7=addons/design-skills/rules/web_ui_gate.py 8=addons/design-skills/scripts/brief_contract.py 9=addons/design-skills/scripts/craft_qc.py 10=addons/design-skills/scripts/craft_qc_pkg/engine.py 11=addons/design-skills/scripts/deck_audit.py 12=addons/design-skills/scripts/design_qc.py 13=addons/design-skills/scripts/design_qc_pkg/engine.py 14=addons/design-skills/scripts/design_round.py 15=addons/design-skills/scripts/glyph_coverage.py 16=addons/design-skills/scripts/hosted_cms_gates.py 17=addons/design-skills/scripts/hosted_cms_live.py 18=addons/design-skills/scripts/human_cue.py 19=addons/design-skills/scripts/linkcheck.py 20=addons/design-skills/scripts/liveseo_gates.py 21=addons/design-skills/scripts/motion_graphics_gate.py 22=addons/design-skills/scripts/surface_qc.py 23=addons/design-skills/scripts/sync_brand_pack.py 24=addons/design-skills/scripts/title_scope_gate.py 25=addons/design-skills/scripts/uncaptioned_speech.py 26=addons/design-skills/scripts/watch_pack.py 27=addons/job-search/scripts/check_abstraction.py 28=addons/job-search/scripts/check_posting.py 29=addons/job-search/scripts/tracker_lint.py 30=addons/owned-channel-comms/scripts/preflight.py 31=bootstrap.py 32=chaosengine_harness.py 33=evals/code_evaluators.py 34=evals/error_analysis.py 35=evals/experiments/agentic-graders/grade.py 36=evals/experiments/harness-ab/score.py 37=evals/experiments/harness-uplift-55/bundle.py 38=evals/experiments/installer-url-cap/measure.py 39=evals/experiments/retrieve-router/score.py 40=evals/experiments/small-window-ab/fixture/pkg/catalog/items.py 41=evals/experiments/small-window-ab/fixture/pkg/pricing/discounts.py 42=evals/experiments/small-window-ab/fixture/pkg/reporting/summary.py 43=evals/experiments/small-window-ab/fixture/tests/test_order_pipeline.py 44=evals/experiments/small-window-ab/run_experiment.py 45=evals/experiments/vague-task-ab/analyze.py 46=evals/experiments/vague-task-ab/run_arm.py 47=evals/guard_replay.py 48=harness/hooks/_part_loader.py 49=harness/hooks/continuation_gate.py 50=harness/hooks/delegation_gate.py 51=harness/hooks/entry_gate.py 52=harness/hooks/fast_path.py 53=harness/hooks/guard.py 54=harness/hooks/guard_parts/00.py 55=harness/hooks/guard_parts/01.py 56=harness/hooks/guard_parts/02.py 57=harness/hooks/guard_parts/03.py 58=harness/hooks/hook_daemon.py 59=harness/hooks/hook_dedupe.py 60=harness/hooks/kernel.py 61=harness/hooks/kernel_parts/00.py 62=harness/hooks/kernel_parts/01.py 63=harness/hooks/launch.py 64=harness/hooks/lifecycle.py 65=harness/hooks/read_dedupe.py 66=harness/hooks/receipt_shim.py 67=harness/hooks/reflection.py 68=harness/hooks/repeat_reminder.py 69=harness/hooks/retrieve_justification.py 70=harness/hooks/retrieve_justification_parts/00.py 71=harness/hooks/retrieve_justification_parts/01.py 72=harness/hooks/session_scratch.py 73=harness/hooks/test_router.py 74=harness/hooks/test_run_recorder.py 75=harness/hooks/win_hook.py 76=harness/packs/java/installer.py 77=harness/packs/java/maven_tools.py 78=harness/packs/shaft/detect.py 79=harness/packs/shaft/sync.py 80=harness/references/details/likeness_record_train.py 81=harness/rules/consent_stops.py 82=harness/rules/delegation_cycle.py 83=harness/rules/ethics_check.py 84=harness/rules/evidence_compose.py 85=harness/rules/gate_proven_red.py 86=harness/rules/mega_pr.py 87=harness/rules/memory_full_dump.py 88=harness/rules/operation_boundary.py 89=harness/rules/operation_boundary_pkg/parser.py 90=harness/rules/operation_boundary_pkg/policy.py 91=harness/rules/pdca_cap.py 92=harness/rules/pre_done_bridge.py 93=harness/rules/public_facts.py 94=harness/rules/quality_gate_tests.py 95=harness/rules/remote_credential_guard.py 96=harness/rules/status_board.py 97=harness/rules/verify_dropped.py 98=harness/rules/worker_budget.py 99=harness/runtime/_loader.py 100=harness/runtime/addon_catalog.py 101=harness/runtime/architect_escalation.py 102=harness/runtime/architect_intake.py 103=harness/runtime/atomic_io.py 104=harness/runtime/backups_watch.py 105=harness/runtime/bot_paste.py 106=harness/runtime/brain_bridge.py 107=harness/runtime/brain_cli.py 108=harness/runtime/ce_brief.py 109=harness/runtime/ce_ui.py 110=harness/runtime/ceremony_tier.py 111=harness/runtime/clean_evidence.py 112=harness/runtime/client_name_scrub.py 113=harness/runtime/commit_identity.py 114=harness/runtime/common.py 115=harness/runtime/conformance.py 116=harness/runtime/consumer_mode.py 117=harness/runtime/content_scan_preflight.py 118=harness/runtime/context_budget.py 119=harness/runtime/context_rot.py 120=harness/runtime/corpus_split.py 121=harness/runtime/credits.py 122=harness/runtime/deep_research.py 123=harness/runtime/delegate_return.py 124=harness/runtime/delegation_receipt.py 125=harness/runtime/delete_guard.py 126=harness/runtime/delete_guard_parts/00.py 127=harness/runtime/dependencies.py 128=harness/runtime/dependencies_parts/00.py 129=harness/runtime/dependencies_parts/01.py 130=harness/runtime/dependencies_parts/02.py 131=harness/runtime/dependencies_parts/03.py 132=harness/runtime/dod.py 133=harness/runtime/domain_vault.py 134=harness/runtime/draft_skill_pr.py 135=harness/runtime/enhancement_disposition.py 136=harness/runtime/explore.py 137=harness/runtime/external_reflection.py 138=harness/runtime/force_push_approve.py 139=harness/runtime/gate_fail_closed.py 140=harness/runtime/genai_spans.py 141=harness/runtime/git_hooks.py 142=harness/runtime/grok_lean_config.py 143=harness/runtime/grok_model_load.py 144=harness/runtime/guide_video.py 145=harness/runtime/handoff_receipt.py 146=harness/runtime/harness_index.py 147=harness/runtime/harness_map.py 148=harness/runtime/harness_mindset.py 149=harness/runtime/headless_review.py 150=harness/runtime/heuristics.py 151=harness/runtime/honesty.py 152=harness/runtime/hook_surfaces.py 153=harness/runtime/hook_timing.py 154=harness/runtime/hosts.py 155=harness/runtime/hosts_parts/00.py 156=harness/runtime/hosts_parts/02.py 157=harness/runtime/hosts_parts/03.py 158=harness/runtime/hosts_parts/05.py 159=harness/runtime/hosts_parts/06.py 160=harness/runtime/identity_md.py 161=harness/runtime/insight_extract.py 162=harness/runtime/install_config.py 163=harness/runtime/install_options.py 164=harness/runtime/installer_ux/corners.py 165=harness/runtime/installer_ux/errors.py 166=harness/runtime/installer_ux/preview.py 167=harness/runtime/installer_ux/rich_ui.py 168=harness/runtime/installer_ux/wizard.py 169=harness/runtime/instruction_mode.py 170=harness/runtime/intake.py 171=harness/runtime/intent_converge.py 172=harness/runtime/issue_repository.py 173=harness/runtime/jobs.py 174=harness/runtime/learn_traces.py 175=harness/runtime/learn_traces_mrv.py 176=harness/runtime/learning.py 177=harness/runtime/learning_counters.py 178=harness/runtime/learning_session.py 179=harness/runtime/live_task.py 180=harness/runtime/loop_runner.py 181=harness/runtime/mcp_cli.py 182=harness/runtime/mcp_cli_config.py 183=harness/runtime/mcp_cli_lease.py 184=harness/runtime/mcp_cli_transport.py 185=harness/runtime/mcp_policy.py 186=harness/runtime/memory_provenance.py 187=harness/runtime/memory_save.py 188=harness/runtime/mempalace_fast_mine.py 189=harness/runtime/mempalace_privacy.py 190=harness/runtime/meta_optimize.py 191=harness/runtime/mobile_retro.py 192=harness/runtime/model_routing.py 193=harness/runtime/moving_channel_pin.py 194=harness/runtime/official_self_heal.py 195=harness/runtime/orchestrator_state.py 196=harness/runtime/org_lessons.py 197=harness/runtime/org_lessons_parts/config.py 198=harness/runtime/org_lessons_parts/gates.py 199=harness/runtime/org_lessons_parts/hub_git.py 200=harness/runtime/org_lessons_parts/learning.py 201=harness/runtime/org_lessons_parts/pack.py 202=harness/runtime/org_lessons_parts/propose.py 203=harness/runtime/org_lessons_parts/redact.py 204=harness/runtime/org_lessons_parts/retrieval.py 205=harness/runtime/org_lessons_parts/review.py 206=harness/runtime/org_lessons_parts/schema.py 207=harness/runtime/org_lessons_parts/sync.py 208=harness/runtime/overlay_match.py 209=harness/runtime/owner_gate.py 210=harness/runtime/owner_stop.py 211=harness/runtime/pack_binding.py 212=harness/runtime/phase_ledger.py 213=harness/runtime/plan_autoseed.py 214=harness/runtime/plan_cli.py 215=harness/runtime/plan_gate.py 216=harness/runtime/plan_model.py 217=harness/runtime/plan_pane.py 218=harness/runtime/plan_render.py 219=harness/runtime/plan_sticky.py 220=harness/runtime/pr_watch.py 221=harness/runtime/pre_done_review.py 222=harness/runtime/prerequisites.py 223=harness/runtime/proc_utils.py 224=harness/runtime/profile_installs.py 225=harness/runtime/progress_log.py 226=harness/runtime/prompt_evolve.py 227=harness/runtime/radio_silence.py 228=harness/runtime/repo_layout.py 229=harness/runtime/requirements_file.py 230=harness/runtime/retrieve.py 231=harness/runtime/retrieve_parts/00.py 232=harness/runtime/retrieve_parts/01.py 233=harness/runtime/review_packet.py 234=harness/runtime/rules_source.py 235=harness/runtime/sdlc_flows.py 236=harness/runtime/secret_guard.py 237=harness/runtime/self_modify.py 238=harness/runtime/session_logs.py 239=harness/runtime/session_token_usage.py 240=harness/runtime/setup_optimizer.py 241=harness/runtime/significance.py 242=harness/runtime/silent_verify.py 243=harness/runtime/skill_compress_audit.py 244=harness/runtime/state_bundle.py 245=harness/runtime/stores.py 246=harness/runtime/stores_parts/00.py 247=harness/runtime/stores_parts/01.py 248=harness/runtime/stores_parts/02.py 249=harness/runtime/supply_chain.py 250=harness/runtime/task_launch_key.py 251=harness/runtime/task_ledger.py 252=harness/runtime/test_report.py 253=harness/runtime/ticket_evidence.py 254=harness/runtime/token_economy.py 255=harness/runtime/tool_output_store.py 256=harness/runtime/trace_recorder.py 257=harness/runtime/unchanged_turns.py 258=harness/runtime/update_check.py 259=harness/runtime/user_layer.py 260=harness/runtime/user_overlay.py 261=harness/runtime/user_paths.py 262=harness/runtime/verify_turn.py 263=harness/runtime/version_resolver.py 264=harness/runtime/wake_pack.py 265=harness/runtime/win_fs.py 266=harness/runtime/windows_py_shim.py 267=harness/runtime/worker_entry.py 268=harness/runtime/workflow_induce.py 269=harness/runtime/worktree_overlay.py 270=harness/skills/local-agency/scripts/assert_parent_rog_shell.py 271=harness/skills/local-agency/scripts/delegate.py 272=harness/skills/local-agency/scripts/design_turn_gate.py 273=harness/skills/local-agency/scripts/dispatch.py 274=harness/skills/local-agency/scripts/executor_brief.py 275=harness/skills/local-agency/scripts/require_rog_freetoken.py 276=harness/skills/local-agency/scripts/tests/test_assert_parent_rog_shell.py 277=harness/skills/local-agency/scripts/tip_preflight.py 278=harness/skills/local-agency/scripts/worker_ce_entry.py 279=harness/skills/local-runtimes/scripts/colibri/probe.py 280=harness/skills/local-runtimes/scripts/freetoken/probe.py 281=harness/skills/local-runtimes/scripts/local-coding-delegate/hardware_probe.py 282=harness/skills/local-runtimes/scripts/local-coding-delegate/probe_hardware.py 283=harness/skills/local-runtimes/scripts/local-openai-compat/budget.py 284=harness/skills/local-runtimes/scripts/local-openai-compat/kv_probe.py 285=harness/skills/local-runtimes/scripts/local-openai-compat/probe.py 286=harness/skills/local-runtimes/scripts/local-openai-compat/verify.py 287=harness/skills/local-runtimes/scripts/omniroute/proof.py 288=harness/skills/local-runtimes/scripts/omniroute/runner.py 289=harness/skills/local-runtimes/scripts/omniroute/runner_pkg/engine.py 290=harness/tool.py 291=harness/vendor/icm-architect/skills/icm-architect/scripts/index.py 292=harness/vendor/icm-architect/skills/icm-architect/scripts/links.py 293=harness/vendor/icm-architect/skills/icm-architect/scripts/quotes.py 294=harness/vendor/icm-architect/skills/icm-architect/scripts/viz.py 295=install.py 296=installer/bootstrap.py 297=installer/bootstrap_parts/00.py 298=installer/bootstrap_parts/03.py 299=installer/bootstrap_parts/05.py 300=installer/bootstrap_parts/06.py 301=installer/cli.py 302=installer/install.py 303=installer/install_parts/00.py 304=installer/install_parts/01.py 305=installer/install_parts/02.py 306=installer/install_parts/04.py 307=installer/install_parts/05.py 308=installer/install_parts/06.py 309=installer/install_parts/07.py 310=installer/install_parts/08.py 311=tool.py | required | all | python | runtime | fails closed |
<!-- inventory:python-libraries:end -->

### Managed Dependencies

<!-- inventory:managed-dependencies:start -->
| Item | Purpose | Source of truth | Status | Platforms | Provisioner | Owner | Failure behavior |
| --- | --- | --- | --- | --- | --- | --- | --- |
| graphify | Managed commands: graphify; packages: graphifyy==0.9.128, tree-sitter-sql==0.3.13, anyio==4.16.0. | dependencies.json | required | Windows, Linux, macOS | immutable generation installer | installer receipt | repair full candidate or retain prior active generation |
| memory | Managed commands: memory, memory-mcp; packages: @aictx/memory@0.2.1. | dependencies.json | required | Windows, Linux, macOS | immutable generation installer | installer receipt | repair full candidate or retain prior active generation |
| mempalace | Managed commands: mempalace, mempalace-mcp; packages: mempalace==3.12.0, chromadb==1.5.9. | dependencies.json | required | Windows, Linux, macOS | immutable generation installer | installer receipt | repair full candidate or retain prior active generation |
| uv | Managed commands: uv; packages: uv==0.13.13. | dependencies.json | required | Windows, Linux, macOS | immutable generation installer | installer receipt | repair full candidate or retain prior active generation |
<!-- inventory:managed-dependencies:end -->

### Skills

<!-- inventory:skills:start -->
| Item | Purpose | Source of truth | Status | Platforms | Provisioner | Owner | Failure behavior |
| --- | --- | --- | --- | --- | --- | --- | --- |
| api-integration-testing | Use for HTTP, event, or contract API tests; delegate pack syntax via route() and keep coverage, schema, review gates. | harness/skills/api-integration-testing/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| architect | Use for design judgement: requirements, trade-offs, ADR, contracts, resilience, security, observability, debug, review. | harness/skills/architect/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| brain-retrieval | Use when tracing callers, impact, and why a decision was made. | harness/skills/brain-retrieval/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| chaos-engine | Use at task start on every host: canonical ChaosEngine router for main threads and delegates. | harness/skills/chaos-engine/SKILL.md | required | all hosts | core or pinned vendor installer | canonical skill | required skill blocks routing; optional skill reports capability gap |
| ci-cd | Use when PR merge waits are long or CI/CD is being designed, audited, or sped up. | harness/skills/ci-cd/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| codebase-onboarding | Use when mapping unfamiliar repos: topology, domain, invariants, checks, and risk. | harness/skills/codebase-onboarding/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| data-and-ai-systems | Use for data pipelines, contracts, and production AI/LLM/agent systems. | harness/skills/data-and-ai-systems/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| database-testing | Use for schema, migrations, ACID, concurrency, and query-plan checks. | harness/skills/database-testing/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| docs-hygiene | Use for source-of-truth docs and status tables: three sources, Done/In progress/Not started, hour formulas. | harness/skills/docs-hygiene/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| e2e-scenario-orchestration | Use for one journey across web, mobile, API, and database with deterministic data. | harness/skills/e2e-scenario-orchestration/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| engineering-craft | Use for language-agnostic construction standards: clarity, explicit invariants, minimal surface. | harness/skills/engineering-craft/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| explore | Use when refreshing a project knowledge base. Run tool.py explore. | harness/skills/explore/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| git-cleanup | Use for dirty worktree or stray branch cleanup. Ask first unless unattended. | harness/skills/git-cleanup/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| incident-rca | Use for scientific debugging: reproduce, isolate, hypothesize, prove root cause, regression-proof. | harness/skills/incident-rca/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| kanban | Use for multi-deliverable work: board, WIP 1 writer + 2 review, pull rule, DoD. | harness/skills/kanban/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| learn-from-external-harnesses | Use to scan, analyze, or learn from external repos, skill sets, or agent harnesses. | harness/skills/learn-from-external-harnesses/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| local-agency | Use in orchestrated mode for a free/local writer before paid subagents. | harness/skills/local-agency/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| local-runtimes | Use when the delegation ladder has already selected a local runtime. | harness/skills/local-runtimes/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| mcp-cli | Use tool.py mcp to call one MCP server. A lease is opt-in only. | harness/skills/mcp-cli/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| mobile-testing | Use when authoring Android/iOS UI tests: probe host, then locators, deep links, permissions, reset. | harness/skills/mobile-testing/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| non-functional-testing | Use when designing performance, load, WCAG accessibility, visual regression, or chaos engineering test suites. | harness/skills/non-functional-testing/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| opencode-delegate | Use when delegating one free local OpenCode writer pass instead of editing. | harness/skills/opencode-delegate/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| owner-consult | Use for a read-only product decision before any scope is cut. | harness/skills/owner-consult/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| pre-done-self-review | Use before claiming Done, signing off, or handing off: reconcile every item. On demand only. | harness/skills/pre-done-self-review/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| product-discovery | Use to turn ambiguous asks into decision-ready specs, slices, and outcomes. | harness/skills/product-discovery/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| requirements-intake | Use when pulling Jira, Azure DevOps, GitHub, or GitLab issues into normalized specs and acceptance criteria. | harness/skills/requirements-intake/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| security-audit | Use when auditing a repository we own or designing executable security tests; an independent second pass confirms findings. | harness/skills/security-audit/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| self-improve | Use after delivery for a Learning Session; harness lessons file issues, product lessons queue. | harness/skills/self-improve/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| sre-operations | Use for production readiness, safe rollouts, observability, and resilience. | harness/skills/sre-operations/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| technical-presentations | Use when planning, building, or reviewing a technical talk or training deck. On demand only. | harness/skills/technical-presentations/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| test-engineering | Use when you route test analysis, coverage evidence, flake triage, and an ISO 29119 report. | harness/skills/test-engineering/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| test-env-setup | Use when a web, grid, mobile, or API host needs setup: read-only doctor first; ask before install. | harness/skills/test-env-setup/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| unit-and-component-testing | Use for isolated unit tests, mounted component tests, and in-process service checks. | harness/skills/unit-and-component-testing/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| web-e2e-automation | Use when writing web E2E tests: locators, network faults, Playwright, and Selenium BiDi; one ref per turn. | harness/skills/web-e2e-automation/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
| work-item | Use for work items on any git SCM: GitHub, GitLab, Azure Boards are adapters. | harness/skills/work-item/SKILL.md | optional routed | all hosts | core or pinned vendor installer | skill package | required skill blocks routing; optional skill reports capability gap |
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

