# ChaosEngine agent reference

Version 1.20261129.26.

## Settings

| Key | Default | Flag or env | Source |
| --- | --- | --- | --- |
| `source.repository` | `ShaftHQ/chaosengine-harness` | CHAOS_ENGINE_REPOSITORY | [owner](../../harness/runtime/install_options.py#L119) |
| `source.ref` | `main` | --branch | [owner](../../harness/runtime/install_options.py#L130) |
| `source.version` | `latest` | --version | [owner](../../harness/runtime/install_options.py#L143) |
| `source.channel` | `main` | --channel | [owner](../../harness/runtime/install_options.py#L156) |
| `network.offline` | `false` | --offline | [owner](../../harness/runtime/install_options.py#L170) |
| `network.bundle` | `` | --from-bundle | [owner](../../harness/runtime/install_options.py#L185) |
| `network.ca_bundle` | `` | --ca-bundle | [owner](../../harness/runtime/install_options.py#L199) |
| `network.use_gh_token` | `true` | CHAOS_ENGINE_GH_AUTH | [owner](../../harness/runtime/install_options.py#L213) |
| `install.scope` | `project` | --scope | [owner](../../harness/runtime/install_options.py#L224) |
| `install.distribution` | `portable` | --distribution | [owner](../../harness/runtime/install_options.py#L241) |
| `install.git_visibility` | `tracked` | --consumer, --tracked | [owner](../../harness/runtime/install_options.py#L254) |
| `instructions.mode` | `merge` | --mode | [owner](../../harness/runtime/install_options.py#L272) |
| `instructions.placement` | `top` | --instructions-placement | [owner](../../harness/runtime/install_options.py#L290) |
| `hosts.enabled` | `[]` | --hosts | [owner](../../harness/runtime/install_options.py#L304) |
| `hosts.infer` | `true` | --no-infer-hosts | [owner](../../harness/runtime/install_options.py#L319) |
| `hosts.portable_files` | `all` | --portable-hosts | [owner](../../harness/runtime/install_options.py#L334) |
| `hosts.grok.lean_skills` | `false` | --lean-grok-skills | [owner](../../harness/runtime/install_options.py#L348) |
| `hosts.register_plugins` | `true` | --no-register-plugins | [owner](../../harness/runtime/install_options.py#L363) |
| `components.memory` | `true` | --without-memory, --with-memory | [owner](../../harness/runtime/install_options.py#L1) |
| `components.mempalace` | `true` | --without-mempalace, --with-mempalace | [owner](../../harness/runtime/install_options.py#L1) |
| `components.graphify` | `true` | --without-graphify, --with-graphify | [owner](../../harness/runtime/install_options.py#L1) |
| `components.ponytail` | `true` | --without-ponytail, --with-ponytail | [owner](../../harness/runtime/install_options.py#L1) |
| `components.caveman` | `true` | --without-caveman, --with-caveman | [owner](../../harness/runtime/install_options.py#L1) |
| `components.icm-architect` | `true` | --without-icm-architect, --with-icm-architect | [owner](../../harness/runtime/install_options.py#L1) |
| `addons.enabled` | `[]` | CHAOS_ENGINE_ADDONS | [owner](../../harness/runtime/install_options.py#L379) |
| `addons.auto_detect` | `true` | --no-auto-addons | [owner](../../harness/runtime/install_options.py#L392) |
| `packs.shaft_skills_version` | `auto` | --shaft-skills-version | [owner](../../harness/runtime/install_options.py#L407) |
| `packs.post_install` | `true` | --skip-pack-post-install | [owner](../../harness/runtime/install_options.py#L420) |
| `mcp.publish` | `false` | --with-mcp, --without-mcp | [owner](../../harness/runtime/install_options.py#L435) |
| `mcp.servers` | `[]` | --mcp-servers | [owner](../../harness/runtime/install_options.py#L452) |
| `mcp.maven_tools.enabled` | `false` | --with-maven-tools | [owner](../../harness/runtime/install_options.py#L467) |
| `mcp.maven_tools.mode` | `native` | --maven-tools-mode | [owner](../../harness/runtime/install_options.py#L482) |
| `provision.tools` | `true` | --skip-tools | [owner](../../harness/runtime/install_options.py#L496) |
| `provision.prerequisites` | `auto` | --skip-prerequisites | [owner](../../harness/runtime/install_options.py#L511) |
| `paths.modify_user_path` | `true` | --no-modify-path | [owner](../../harness/runtime/install_options.py#L527) |
| `paths.bin_dir` | `` | --bin-dir | [owner](../../harness/runtime/install_options.py#L542) |
| `paths.cache_dir` | `` | CHAOS_ENGINE_CACHE_DIR | [owner](../../harness/runtime/install_options.py#L556) |
| `paths.data_dir` | `` | CHAOS_ENGINE_USER_DIR | [owner](../../harness/runtime/install_options.py#L567) |
| `cache.max_mb` | `0` | CHAOS_ENGINE_CACHE_MAX_MB | [owner](../../harness/runtime/install_options.py#L578) |
| `edits.policy` | `copy-aside` | --keep-edits | [owner](../../harness/runtime/install_options.py#L589) |
| `backups.keep` | `20` | --backup-keep | [owner](../../harness/runtime/install_options.py#L605) |
| `git_hooks.secret_guard` | `true` | --no-secret-guard | [owner](../../harness/runtime/install_options.py#L619) |
| `locks.project_wait_seconds` | `30` | CHAOS_ENGINE_LOCK_WAIT_SECONDS | [owner](../../harness/runtime/install_options.py#L634) |
| `hooks.guard_wait_ms` | `60000` | CHAOS_ENGINE_GUARD_WAIT_MS | [owner](../../harness/runtime/install_options.py#L645) |
| `stores.schedule` | `true` | --no-store-schedule | [owner](../../harness/runtime/install_options.py#L656) |
| `stores.schedule_at` | `03:15` | CHAOS_ENGINE_STORE_SCHEDULE_AT | [owner](../../harness/runtime/install_options.py#L671) |
| `stores.refresh_on_session` | `true` | CHAOS_ENGINE_STORE_REFRESH | [owner](../../harness/runtime/install_options.py#L682) |
| `stores.stall_seconds` | `120` | CHAOS_ENGINE_STALL_SECONDS | [owner](../../harness/runtime/install_options.py#L693) |
| `stores.graphify.extra_ignore` | `[]` |  | [owner](../../harness/runtime/install_options.py#L704) |
| `stores.mempalace.mine` | `` | CHAOS_ENGINE_MEMPALACE_MINE | [owner](../../harness/runtime/install_options.py#L714) |
| `stores.mempalace.full` | `` | CHAOS_ENGINE_MEMPALACE_FULL | [owner](../../harness/runtime/install_options.py#L725) |
| `stores.mempalace.collection` | `` | CHAOS_ENGINE_MEMPALACE_COLLECTION | [owner](../../harness/runtime/install_options.py#L736) |
| `session.resume_stale_days` | `7` | CHAOS_ENGINE_RESUME_STALE_DAYS | [owner](../../harness/runtime/install_options.py#L747) |
| `ui.interactive` | `false` | --interactive | [owner](../../harness/runtime/install_options.py#L758) |
| `ui.verbosity` | `normal` | -q, --quiet, --verbose | [owner](../../harness/runtime/install_options.py#L771) |
| `ui.color` | `auto` | --color | [owner](../../harness/runtime/install_options.py#L787) |
| `ui.ascii` | `false` | --ascii | [owner](../../harness/runtime/install_options.py#L801) |
| `overlay.path` | `.chaos-engine-user` |  | [owner](../../harness/runtime/install_options.py#L816) |
| `overlay.commit` | `false` |  | [owner](../../harness/runtime/install_options.py#L825) |
| `freshness.maxAgeDays` | `30` |  | [owner](../../harness/runtime/install_options.py#L834) |
| `plan.sticky_comment` | `false` |  | [owner](../../harness/runtime/install_options.py#L843) |
| `dry_run` | `false` | -n, --dry-run | [owner](../../harness/runtime/install_options.py#L852) |
| `yes` | `false` | --yes, --no-input | [owner](../../harness/runtime/install_options.py#L853) |
| `json` | `false` | --json | [owner](../../harness/runtime/install_options.py#L854) |
| `if_changed` | `false` | --if-changed | [owner](../../harness/runtime/install_options.py#L855) |
| `force` | `false` | --force | [owner](../../harness/runtime/install_options.py#L856) |
| `include_local` | `false` | --include-local | [owner](../../harness/runtime/install_options.py#L857) |
| `allow_dirty` | `false` | --allow-dirty | [owner](../../harness/runtime/install_options.py#L858) |
| `force_replace_source_tree` | `false` | --force-replace-source-tree | [owner](../../harness/runtime/install_options.py#L859) |
| `no_user_hooks` | `false` | --no-user-hooks | [owner](../../harness/runtime/install_options.py#L860) |
| `user_layer.hosts` | `[]` | --user-hosts | [owner](../../harness/runtime/install_options.py#L861) |

## Environment

| Name | Class | Opt | Default | Effect | Source |
| --- | --- | --- | --- | --- | --- |
| `CE_ALLOW_BOX_LOCAL_AGENCY` | user | opt-in | `unset` | Set to 1 to allow the loc… | [owner](../../harness/skills/local-agency/scripts/require_rog_freetoken.py#L24) |
| `CE_HOOK_DAEMON` | user | opt-in | `unset` | Set to 1 to answer hook p… | [owner](../../harness/hooks/hook_daemon.py#L116) |
| `CE_HOOK_DAEMON_SOCK` | user | value | `unset` | Unix socket path for the… | [owner](../../harness/hooks/hook_daemon.py#L118) |
| `CE_HOOK_SESSION` | user | value | `unset` | Session id used to name t… | [owner](../../harness/hooks/hook_daemon.py#L119) |
| `CE_HOOK_TRACE` | user | value | `unset` | unknown — see read site | [owner](../../harness/hooks/launch.py#L396) |
| `CE_NEUTRAL_TERMS_FILE` | maint | value | `unset` | unknown — see read site | [owner](../../addons/job-search/scripts/check_abstraction.py#L24) |
| `CE_OPENCODE_GUARD_TIMEOUT_MS` | user | value | `unset` | unknown — see read site | [owner](../../harness/runtime/hook_surfaces.py#L210) |
| `CE_OPENCODE_IDLE_COOLDOWN_MS` | internal | value | `5000` | Base cooldown in millisec… | [owner](../../harness/runtime/hook_surfaces.py#L417) |
| `CE_OPENCODE_PYTHON` | user | value | `unset` | unknown — see read site | [owner](../../harness/runtime/hook_surfaces.py#L216) |
| `CE_OWNER_EMAIL` | user | value | `unset` | unknown — see read site | [owner](../../harness/runtime/commit_identity.py#L188) |
| `CE_OWNER_IDENTITY` | user | value | `unset` | unknown — see read site | [owner](../../harness/runtime/commit_identity.py#L184) |
| `CE_OWNER_NAME` | user | value | `unset` | unknown — see read site | [owner](../../harness/runtime/commit_identity.py#L187) |
| `CE_ROG_CHECKOUT` | maint | value | `unset` | unknown — see read site | [owner](../../harness/skills/local-agency/scripts/require_rog_freetoken.py#L23) |
| `CHAOS_AGENT_ID` | internal | value | `unset` | unknown — see read site | [owner](../../harness/runtime/backups_watch.py#L33) |
| `CHAOS_ALLOW_MAIN_PUSH` | user | opt-in | `unset` | Allows a direct push to m… | [owner](../../harness/runtime/secret_guard.py#L876) |
| `CHAOS_BACKUPS_WATCH_PATH` | maint | value | `unset` | unknown — see read site | [owner](../../harness/runtime/backups_watch.py#L242) |
| `CHAOS_BACKUP_WORKSPACES` | maint | value | `unset` | unknown — see read site | [owner](../../harness/runtime/delete_guard.py#L5556) |
| `CHAOS_CHECKPOINTS_DIR` | maint | value | `unset` | unknown — see read site | [owner](../../harness/runtime/progress_log.py#L25) |
| `CHAOS_DELETE_ACK` | maint | value | `unset` | unknown — see read site | [owner](../../harness/runtime/delete_guard.py#L94) |
| `CHAOS_ENGINE_ADDON_PATHS` | user | value | `unset` | unknown — see read site | [owner](../../harness/runtime/addon_catalog.py#L34) |
| `CHAOS_ENGINE_ALLOW_LINKED_WORKTREE` | user | value | `unset` | unknown — see read site | [owner](../../install.py#L8905) |
| `CHAOS_ENGINE_ALLOW_MISSING_EVAL` | user | opt-out | `unset` | Set to 1 to skip the eval… | [owner](../../harness/runtime/silent_verify.py#L126) |
| `CHAOS_ENGINE_APPLY_UPDATE` | user | value | `unset` | unknown — see read site | [owner](../../harness/hooks/lifecycle.py#L471) |
| `CHAOS_ENGINE_ARGV_ONLY` | internal | value | `unset` | unknown — see read site | [owner](../../bootstrap.py#L8060) |
| `CHAOS_ENGINE_BOOT_TIME` | internal | value | `unset` | unknown — see read site | [owner](../../harness/runtime/task_ledger.py#L109) |
| `CHAOS_ENGINE_BRAND_SHOWN` | internal | value | `unset` | unknown — see read site | [owner](../../bootstrap.py#L2692) |
| `CHAOS_ENGINE_CLIENT_NAME_DENYLIST` | user | value | `unset` | unknown — see read site | [owner](../../bootstrap.py#L1058) |
| `CHAOS_ENGINE_CLIENT_PROBE_TIMEOUT` | user | value | `30` | Timeout in seconds for ho… | [owner](../../harness/runtime/hosts_parts/01.py#L469) |
| `CHAOS_ENGINE_CONFIG_HOME` | internal | value | `unset` | unknown — see read site | [owner](../../harness/runtime/install_config.py#L95) |
| `CHAOS_ENGINE_CONSENT_PATH` | maint | value | `unset` | unknown — see read site | [owner](../../harness/runtime/learning_session.py#L237) |
| `CHAOS_ENGINE_CONTEXT_WINDOW` | user | value | `unset` | Explicit context-window s… | [owner](../../harness/runtime/context_budget.py#L42) |
| `CHAOS_ENGINE_COPY_PROMPT` | internal | value | `unset` | unknown — see read site | [owner](../../bootstrap.py#L7520) |
| `CHAOS_ENGINE_DEBUG` | user | value | `unset` | unknown — see read site | [owner](../../bootstrap.py#L7669) |
| `CHAOS_ENGINE_DERIVED_VERSION` | internal | value | `unset` | unknown — see read site | [owner](../../bootstrap.py#L1672) |
| `CHAOS_ENGINE_DRAFT_SKILL_PRS` | user | opt-in | `unset` | Set to 1, with the CLI op… | [owner](../../harness/runtime/draft_skill_pr.py#L28) |
| `CHAOS_ENGINE_DRY_RUN` | maint | value | `unset` | unknown — see read site | [owner](../../bootstrap.py#L5405) |
| `CHAOS_ENGINE_ENFORCE_PLAN_APPROVAL` | user | opt-in | `0` | When 1, true, yes, or on,… | [owner](../../harness/runtime/plan_gate.py#L21) |
| `CHAOS_ENGINE_ENFORCE_RESEARCH_RECEIPT` | user | opt-in | `unset` | Set to a truthy value to… | [owner](../../harness/hooks/guard.py#L3873) |
| `CHAOS_ENGINE_EVIDENCE_BRANCH` | maint | value | `unset` | unknown — see read site | [owner](../../harness/runtime/mobile_retro.py#L65) |
| `CHAOS_ENGINE_EVIDENCE_BUILD_ID` | maint | value | `unset` | unknown — see read site | [owner](../../harness/runtime/mobile_retro.py#L59) |
| `CHAOS_ENGINE_FILE_ISSUE` | user | value | `unset` | unknown — see read site | [owner](../../bootstrap.py#L1174) |
| `CHAOS_ENGINE_FIXTURE_ORIGIN` | internal | value | `unset` | unknown — see read site | [owner](../../bootstrap.py#L5134) |
| `CHAOS_ENGINE_FORCE` | maint | value | `unset` | unknown — see read site | [owner](../../bootstrap.py#L5404) |
| `CHAOS_ENGINE_FORCE_PATH_DIRS` | user | opt-in | `unset` | Set to 1 to treat the Hom… | [owner](../../harness/hooks/launch.js#L190) |
| `CHAOS_ENGINE_GRAPHIFY_OUT` | maint | value | `unset` | unknown — see read site | [owner](../../harness/hooks/retrieve_justification.py#L229) |
| `CHAOS_ENGINE_HOOK_EVENT` | internal | value | `unset` | unknown — see read site | [owner](../../harness/hooks/launch.py#L66) |
| `CHAOS_ENGINE_HOOK_LATENCY_N` | maint | value | `30` | Sample count for scripts/… | [owner](../../scripts/ci/hook_latency.py#L209) |
| `CHAOS_ENGINE_HOOK_PAYLOAD` | internal | value | `unset` | unknown — see read site | [owner](../../harness/hooks/launch.py#L23) |
| `CHAOS_ENGINE_HOOK_SOURCE` | internal | value | `unset` | unknown — see read site | [owner](../../harness/runtime/hosts.py#L5526) |
| `CHAOS_ENGINE_HOST_CONFIG` | internal | value | `unset` | Optional explicit host co… | [owner](../../harness/runtime/context_budget.py#L61) |
| `CHAOS_ENGINE_HYPERLINKS` | user | value | `unset` | unknown — see read site | [owner](../../bootstrap.py#L845) |
| `CHAOS_ENGINE_INSTALL_URL` | maint | value | `unset` | unknown — see read site | [owner](../../install.sh#L105) |
| `CHAOS_ENGINE_JOB` | internal | value | `unset` | unknown — see read site | [owner](../../harness/runtime/jobs.py#L44) |
| `CHAOS_ENGINE_JOBS_DIR` | maint | value | `unset` | unknown — see read site | [owner](../../harness/runtime/jobs.py#L45) |
| `CHAOS_ENGINE_JOB_RUN` | internal | value | `unset` | unknown — see read site | [owner](../../harness/runtime/jobs.py#L43) |
| `CHAOS_ENGINE_JSON` | user | value | `unset` | unknown — see read site | [owner](../../bootstrap.py#L790) |
| `CHAOS_ENGINE_LEARNING_PREAUTHORIZED` | user | opt-in | `unset` | Set to 1 to allow a Learn… | [owner](../../harness/hooks/session_scratch.py#L574) |
| `CHAOS_ENGINE_LOCAL_CLONE` | maint | value | `unset` | unknown — see read site | [owner](../../bootstrap.py#L169) |
| `CHAOS_ENGINE_LOCAL_RUNTIME_SERVICE` | user | value | `unset` | Optional path to supervis… | [owner](../../harness/skills/local-runtimes/scripts/local-openai-compat/budget.py#L1) |
| `CHAOS_ENGINE_LOOPBACK_URL` | user | value | `unset` | Optional loopback base UR… | [owner](../../harness/runtime/context_budget.py#L92) |
| `CHAOS_ENGINE_LOOP_PROMPT` | internal | value | `unset` | Re-trigger prompt exporte… | [owner](../../evals/experiments/small-window-ab/run_experiment.py#L436) |
| `CHAOS_ENGINE_MEMPALACE` | maint | value | `unset` | unknown — see read site | [owner](../../harness/runtime/hosts.py#L1043) |
| `CHAOS_ENGINE_NO_INPUT` | user | value | `unset` | unknown — see read site | [owner](../../bootstrap.py#L3535) |
| `CHAOS_ENGINE_ORG_HUB` | user | opt-out | `unset` | Set to off to disable org… | [owner](../../harness/runtime/org_lessons_parts/constants.py#L49) |
| `CHAOS_ENGINE_OWNER_FINISH_GOAL` | user | value | `unset` | unknown — see read site | [owner](../../harness/runtime/task_ledger.py#L101) |
| `CHAOS_ENGINE_PLATFORM` | user | value | `unset` | Overrides process.platfor… | [owner](../../harness/hooks/launch.js#L188) |
| `CHAOS_ENGINE_PREREQ_DISK_PATH` | maint | value | `unset` | unknown — see read site | [owner](../../harness/runtime/task_ledger.py#L692) |
| `CHAOS_ENGINE_PRIMARY` | maint | value | `unset` | unknown — see read site | [owner](../../harness/runtime/delete_guard.py#L4617) |
| `CHAOS_ENGINE_PROBE_TIMEOUT_SECONDS` | user | value | `30` | Timeout in seconds for ac… | [owner](../../harness/runtime/dependencies_parts/00.py#L76) |
| `CHAOS_ENGINE_PROTECTED_GROK_HOME` | internal | value | `unset` | unknown — see read site | [owner](../../harness/runtime/grok_lean_config.py#L459) |
| `CHAOS_ENGINE_PROTECTED_GROK_HOME_LOG` | internal | value | `unset` | unknown — see read site | [owner](../../harness/runtime/grok_lean_config.py#L472) |
| `CHAOS_ENGINE_PYTHON_PROBE_ONLY` | internal | value | `unset` | unknown — see read site | [owner](../../install.sh#L387) |
| `CHAOS_ENGINE_QUIET` | user | value | `unset` | unknown — see read site | [owner](../../bootstrap.py#L172) |
| `CHAOS_ENGINE_RELEASE_FEED` | user | value | `unset` | unknown — see read site | [owner](../../harness/hooks/lifecycle.py#L434) |
| `CHAOS_ENGINE_RELEASE_VERSION` | user | value | `unset` | unknown — see read site | [owner](../../harness/hooks/lifecycle.py#L435) |
| `CHAOS_ENGINE_RESOLVE_ONLY` | internal | value | `unset` | unknown — see read site | [owner](../../install.ps1#L540) |
| `CHAOS_ENGINE_RETRIEVE` | internal | value | `unset` | unknown — see read site | [owner](../../tool.py#L868) |
| `CHAOS_ENGINE_REVIEW_CAP_LIFT` | user | opt-in | `unset` | Owner lift of the two-rev… | [owner](../../harness/hooks/delegation_gate.py#L23) |
| `CHAOS_ENGINE_RUN_RECEIPT` | internal | value | `unset` | unknown — see read site | [owner](../../harness/runtime/session_token_usage.py#L260) |
| `CHAOS_ENGINE_SESSION_ID` | internal | value | `unset` | unknown — see read site | [owner](../../harness/hooks/retrieve_justification.py#L483) |
| `CHAOS_ENGINE_SESSION_WORKTREE` | internal | value | `unset` | unknown — see read site | [owner](../../harness/runtime/session_logs.py#L19) |
| `CHAOS_ENGINE_SHAFT_FIXTURE_ORIGIN` | maint | value | `unset` | unknown — see read site | [owner](../../harness/packs/shaft/sync.py#L55) |
| `CHAOS_ENGINE_SHIM_INTERPRETER` | maint | value | `unset` | unknown — see read site | [owner](../../install.ps1#L508) |
| `CHAOS_ENGINE_SIGNIFICANCE_CAPTURE` | user | opt-in | `unset` | Set to 1 to capture signi… | [owner](../../harness/runtime/significance.py#L241) |
| `CHAOS_ENGINE_SMALL_WINDOW_THRESHOLD` | user | value | `256000` | Threshold below which sma… | [owner](../../harness/runtime/context_budget.py#L34) |
| `CHAOS_ENGINE_SPEC_DIR` | maint | value | `unset` | unknown — see read site | [owner](../../harness/runtime/task_ledger.py#L847) |
| `CHAOS_ENGINE_STATE_DIR` | internal | value | `unset` | unknown — see read site | [owner](../../harness/runtime/user_paths.py#L69) |
| `CHAOS_ENGINE_STORE_REGISTRY` | maint | value | `unset` | unknown — see read site | [owner](../../harness/runtime/stores.py#L238) |
| `CHAOS_ENGINE_TASKS_DIR` | maint | value | `unset` | unknown — see read site | [owner](../../harness/runtime/task_ledger.py#L116) |
| `CHAOS_ENGINE_TEST_REPO_GUARD` | internal | value | `unset` | unknown — see read site | [owner](../../harness/runtime/stores.py#L2118) |
| `CHAOS_ENGINE_TOKEN` | internal | value | `unset` | Token value scrubbed from… | [owner](../../harness/runtime/dependencies_parts/00.py#L116) |
| `CHAOS_ENGINE_TOKEN_BUDGET` | user | value | `balanced` | Selects ultra-lean (alias… | [owner](../../harness/hooks/lifecycle.py#L69) |
| `CHAOS_ENGINE_TOOL_INSTALL_TIMEOUT` | user | value | `900` | Seconds allowed for an np… | [owner](../../harness/runtime/dependencies_parts/04.py#L1014) |
| `CHAOS_ENGINE_TRACE` |  |  | `off` |  |  |
| `CHAOS_ENGINE_UPSTREAM_REPO` | user | value | `unset` | unknown — see read site | [owner](../../harness/hooks/session_scratch.py#L254) |
| `CHAOS_ENGINE_USER_HOME` | internal | value | `unset` | unknown — see read site | [owner](../../harness/runtime/user_paths.py#L29) |
| `CHAOS_ENGINE_USER_PATHS` | internal | value | `unset` | unknown — see read site | [owner](../../harness/packs/java/installer.py#L453) |
| `CHAOS_ENGINE_USER_PAYLOAD` | internal | value | `unset` | unknown — see read site | [owner](../../harness/hooks/launch.py#L527) |
| `CHAOS_ENGINE_VERBOSE` | user | value | `unset` | unknown — see read site | [owner](../../bootstrap.py#L218) |
| `CHAOS_ENGINE_WITHOUT` | user | opt-out | `unset` | Comma-separated component… | [owner](../../harness/runtime/install_config.py#L348) |
| `CHAOS_PROGRESS_LOG` | maint | value | `unset` | unknown — see read site | [owner](../../harness/runtime/progress_log.py#L8) |
| `CHAOS_RADIO_SILENCE` | user | opt-in | `unset` | Blocks owner-visible stat… | [owner](../../harness/runtime/radio_silence.py#L7) |
| `CHAOS_SESSION_CONTAINMENT_ROOTS` | internal | value | `unset` | unknown — see read site | [owner](../../harness/runtime/delete_guard.py#L66) |
| `CHAOS_SESSION_CREATED_MANIFEST` | internal | value | `unset` | unknown — see read site | [owner](../../harness/runtime/delete_guard.py#L63) |
| `CHAOS_SESSION_MANIFEST_HMAC` | internal | value | `unset` | unknown — see read site | [owner](../../harness/runtime/delete_guard.py#L65) |
| `CHAOS_SESSION_WORKTREE` | internal | value | `unset` | unknown — see read site | [owner](../../harness/hooks/retrieve_justification.py#L1701) |
| `CHAOS_YT_EXPECTED_AUTHORS` | maint | value | `unset` | unknown — see read site | [owner](../../harness/runtime/delete_guard.py#L121) |
| `CHAOS_YT_VERIFIED_DELETE` | maint | value | `unset` | unknown — see read site | [owner](../../harness/runtime/delete_guard.py#L114) |

## Keywords

| Phrase | Kind | Enforced by | Effect | Source |
| --- | --- | --- | --- | --- |
| `--allow-cloud` | owner-phrase | prose | Allows the OmniRoute cloud tr… | [owner](../../harness/references/execution-workflows.md#L1) |
| `babysit and merge it when green` | owner-phrase | prose | Selects the watch, fix, and c… | [owner](../../harness/references/work-github-playbook.md#L1) |
| `blocking: unverifiable` | status-token | prose | The only allowed stop while a… | [owner](../../harness/skills/chaos-engine/SKILL.md#check-and-deliver) |
| `CE_BRIEF_LOCATORS:` | brief-marker | code | Closing line that lists verba… | [owner](../../harness/skills/local-agency/scripts/design_turn_gate.py#L11) |
| `ce_load: required` | brief-marker | code | A local worker brief must car… | [owner](../../harness/skills/local-agency/scripts/worker_ce_entry.py#L24) |
| `delegate` | owner-phrase | code | Selects a writer. The receipt… | [owner](../../harness/hooks/delegation_gate.py#L1) |
| `delegate card` | brief-marker | prose | Short card a dispatched worke… | [owner](../../harness/references/delegate-card.md#L1) |
| `deliver` | owner-phrase | prose | Keep going until the in-scope… | [owner](../../harness/references/execution-workflows.md#L1) |
| `do not merge` | owner-phrase | code | Counts as out of scope from t… | [owner](../../harness/hooks/guard.py#L209) |
| `Done` | status-token | prose | Say Done only after the pre-d… | [owner](../../harness/skills/pre-done-self-review/SKILL.md#L1) |
| `HALT` | status-token | prose | Named stop that ends deliver… | [owner](../../harness/references/execution-workflows.md#L1) |
| `ICM this` | owner-phrase | prose | Routes to the advisory ICM wo… | [owner](../../harness/runtime/harness_index.py#L161) |
| `Learning Session` | ritual | code | Required after every final de… | [owner](../../harness/hooks/guard.py#L187) |
| `NEEDS-HUMAN` | status-token | prose | Human-only blocker routed to… | [owner](../../harness/references/execution-workflows.md#L1) |
| `normal mode` | owner-phrase | code | Turns off both companion card… | [owner](../../harness/hooks/lifecycle.py#L229) |
| `ORCHESTRATOR + PARALLEL IMPLEMENTERS` | workflow | prose | Owner opt-in for file-disjoin… | [owner](../../harness/references/execution-workflows.md#L1) |
| `ORCHESTRATOR + SINGLE IMPLEMENTER` | workflow | prose | Default orchestrated mode. Th… | [owner](../../harness/references/execution-workflows.md#L1) |
| `out of scope` | owner-phrase | code | Marks a named pull request ou… | [owner](../../harness/hooks/guard.py#L207) |
| `PDCA cap` | ritual | prose | At most three Plan-Do-Check-A… | [owner](../../harness/references/delivery-cycle.md#L1) |
| `person-only attestation` | principle | prose | The agent will not sit an exa… | [owner](../../harness/companions/ethics-card.md#L1) |
| `chaos-engine:agentic` | pr-marker | code | Marks an agentic pull request… | [owner](../../harness/hooks/guard.py#L661) |
| `proceed unattended` | owner-phrase | prose | Enables adaptive follow-up by… | [owner](../../harness/references/process-owner-scrum-master.md#L1) |
| `process-owner` | role | prose | Scrum-master only when asked.… | [owner](../../harness/references/roles.md#L1) |
| `radio silence` | mode | code | Blocks owner-visible status a… | [owner](../../harness/runtime/radio_silence.py#L7) |
| `rung=free` | receipt-token | code | Delegation receipt fields che… | [owner](../../harness/hooks/delegation_gate.py#L1) |
| `retrieve: used` | receipt-token | code | Required record of the retrie… | [owner](../../harness/hooks/guard.py#L1) |
| `review_cap` | receipt-token | code | Two adversarial reviews per s… | [owner](../../harness/hooks/delegation_gate.py#L23) |
| `implementer` | role | code | Implements one bounded specif… | [owner](../../harness/hooks/kernel.py#L25) |
| `mechanical-helper` | role | code | Deterministic reversible spec… | [owner](../../harness/hooks/kernel.py#L28) |
| `orchestrator` | role | code | Plans, synthesizes, and verif… | [owner](../../harness/hooks/kernel.py#L24) |
| `reviewer` | role | code | Independent read-only adversa… | [owner](../../harness/hooks/kernel.py#L26) |
| `tester` | role | code | Reproduces behavior and recor… | [owner](../../harness/hooks/kernel.py#L27) |
| `SOLO` | workflow | prose | One tightly coupled change. R… | [owner](../../harness/references/execution-workflows.md#L1) |
| `explicit status request` | owner-phrase | prose | Forces a fresh poll of every… | [owner](../../harness/references/execution-workflows.md#L1) |
| `step back` | principle | prose | After two failed attempts, re… | [owner](../../harness/identity.md#principles) |
| `stop caveman` | owner-phrase | code | Turns off the Caveman card fo… | [owner](../../harness/hooks/lifecycle.py#L232) |
| `stop ponytail` | owner-phrase | code | Turns off the Ponytail card f… | [owner](../../harness/hooks/lifecycle.py#L234) |
| `supersede` | owner-phrase | prose | Open one replacing pull reque… | [owner](../../harness/skills/kanban/SKILL.md#L1) |
| `tool.py entry` | owner-phrase | code | Hookless bots pass a stop phr… | [owner](../../tool.py#L646) |
| `one file` | mode | code | Triage depth selects a plan s… | [owner](../../harness/hooks/lifecycle.py#L38) |
| `work as orchestrator` | owner-phrase | prose | Selects orchestrated mode. Wi… | [owner](../../harness/references/execution-workflows.md#L1) |

## Status codes

| Code | Meaning | Source |
| --- | --- | --- |
| `CE_CANCELLED` | unknown — see read site | [owner](../../harness/hooks/kernel.py#L1421) |
| `CE_CONFIG_INVALID` | unknown — see read site | [owner](../configuration.md#L15) |
| `CE_CONFIG_REPLACE_FROM_FILE` | unknown — see read site | [owner](../configuration.md#L5) |
| `CE_CONFIG_SECRET` | unknown — see read site | [owner](../configuration.md#L5) |
| `CE_CORE_MISSING` | unknown — see read site | [owner](../install.md#L1) |
| `CE_DELETE_GUARD` | unknown — see read site | [owner](../../harness/runtime/instruction_mode.py#L1) |
| `CE_DEPENDENCY_RECEIPT_MISSING` | unknown — see read site | [owner](../../install.py#L9583) |
| `CE_DIAGNOSTIC_UNAVAILABLE` | unknown — see read site | [owner](../configuration.md#L1) |
| `CE_DUAL_GROK_HOOKS` | unknown — see read site | [owner](../../install.py#L1) |
| `CE_GROK_INSPECT_FAILED` | unknown — see read site | [owner](../../harness/runtime/hosts.py#L1) |
| `CE_GROK_PROJECT_UNBOUND` | unknown — see read site | [owner](../../harness/runtime/hosts.py#L1) |
| `CE_HOOKS_PROBE_FAILED` | unknown — see read site | [owner](../../install.py#L1) |
| `CE_HOSTS_RECEIPT_MISSING` | unknown — see read site | [owner](../../install.py#L1) |
| `CE_HOST_ADAPTER_DRIFT` | unknown — see read site | [owner](../../install.py#L1) |
| `CE_INVALID_RULESET` | unknown — see read site | [owner](../../harness/hooks/kernel.py#L1) |
| `CE_INVALID_TRANSITION` | unknown — see read site | [owner](../../harness/hooks/kernel.py#L1) |
| `CE_LIFECYCLE_STATE` | unknown — see read site | [owner](../../harness/hooks/kernel.py#L1) |
| `CE_LIVESEO_WRITEOUT` | unknown — see read site | [owner](../../addons/design-skills/scripts/liveseo_gates.py#L1) |
| `CE_MANAGED_PYTHON_MISSING` | unknown — see read site | [owner](../../install.py#L1) |
| `CE_MEMORY_ORIGIN_MAIN_DESYNC` | unknown — see read site | [owner](../../harness/runtime/hosts.py#L1) |
| `CE_MEMPALACE_UNINITIALIZED` | unknown — see read site | [owner](../../harness/runtime/hosts.py#L1) |
| `CE_MODE_CONSUMER_CONFLICT` | unknown — see read site | [owner](../../harness/runtime/instruction_mode.py#L1) |
| `CE_MODE_REPLACE_BACKUP` | unknown — see read site | [owner](../../harness/runtime/instruction_mode.py#L1) |
| `CE_MODE_REPLACE_DIRTY` | unknown — see read site | [owner](../../harness/runtime/instruction_mode.py#L1) |
| `CE_MODE_REPLACE_NEEDS_YES` | unknown — see read site | [owner](../../harness/runtime/instruction_mode.py#L1) |
| `CE_MODE_REPLACE_SOURCE_TREE` | unknown — see read site | [owner](../../harness/runtime/instruction_mode.py#L1) |
| `CE_MODE_REPLACE_UNSUPPORTED` | unknown — see read site | [owner](../../bootstrap.py#L1) |
| `CE_MODE_RESTORE_STAMP` | unknown — see read site | [owner](../../install.py#L1) |
| `CE_MODE_SCOPE_CONFLICT` | unknown — see read site | [owner](../../harness/runtime/instruction_mode.py#L1) |
| `CE_OK` | unknown — see read site | [owner](../../harness/hooks/kernel.py#L1) |
| `CE_OPENBOT_SKILL_MISSING` | unknown — see read site | [owner](../../install.py#L1) |
| `CE_RETRIEVE_DEGRADED` | unknown — see read site | [owner](../../harness/runtime/overlay_match.py#L1) |
| `CE_SCOPE_USER_UNSUPPORTED` | unknown — see read site | [owner](../../bootstrap.py#L1) |
| `CE_SCOPE_USER_WROTE_PROJECT` | unknown — see read site | [owner](../../install.py#L1) |
| `CE_SESSION_MISSING_STOP` | unknown — see read site | [owner](../../harness/hooks/kernel.py#L1658) |
| `CE_SESSION_REQUIRED` | unknown — see read site | [owner](../../harness/hooks/kernel.py#L1) |
| `CE_STOP_COMPLETE` | unknown — see read site | [owner](../../harness/hooks/kernel.py#L1658) |
| `CE_STOP_INCOMPLETE` | unknown — see read site | [owner](../../harness/hooks/kernel.py#L1663) |
| `CE_TERMINAL_REPLAY` | unknown — see read site | [owner](../../harness/hooks/kernel.py#L1) |
| `CE_TIMEOUT` | unknown — see read site | [owner](../../harness/hooks/kernel.py#L1) |
| `CE_UNKNOWN_EVENT` | unknown — see read site | [owner](../../harness/hooks/kernel.py#L1) |
| `CE_UNKNOWN_PHASE` | unknown — see read site | [owner](../../harness/hooks/kernel.py#L1) |
| `CE_USER_CODEX_OVERRIDE` | unknown — see read site | [owner](../../harness/runtime/user_layer.py#L1) |
| `CE_WIPED_RUNTIME` | unknown — see read site | [owner](../../install.py#L9583) |

## Commands

Subcommands. Routes stay in the keywords glossary.

| Command | Source |
| --- | --- | --- |
