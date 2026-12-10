# Grok TOML Baseline and Sandbox Caveats

- **Baseline:** `permission_mode="ask"`, `remember_tool_approvals=false`, `worktree_inherits_main_approvals=false`, `respect_gitignore=true`, `[compat.cursor]` & `[compat.claude]` all `false`.
- **Headless:** `GROK_DISABLE_AUTOUPDATER=1 DISABLE_TELEMETRY=1 grok -p --permission-mode dontAsk --sandbox strict --max-turns 25 --no-subagents --prompt-file task.md`
- **OS Caveat:** `strict` child network block is Linux `bubblewrap` only (no-op on macOS).
