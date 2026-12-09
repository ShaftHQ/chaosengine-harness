# End-to-End Multi-Layer Forensic Pipeline Auditing

Load when a failure appears intermittent, environment-specific, or recurring downstream. Trace all five layers before patching.

## 1. Trace All Five Layers Before Patching

| Layer | What Can Break Silently | Audit Question |
| --- | --- | --- |
| 1. Config & registration | Unmatched globs, stale matchers, wrong precedence | Does the host invoke the entrypoint for every variant? |
| 2. Entry & fast-path | Early-exit caches, missing env/cwd fallback, worktrees | Does fast-path skip setup or read stale state? |
| 3. Normalization | Tool-name folding, `\` vs `/`, `--k=v` vs `--k v` | Are equivalent inputs canonicalized once? |
| 4. Guard / logic | Check-order inversion, catch-22 self-blocks, wrong TTL | Does rule A block the recovery command for rule B? |
| 5. CLI / UI presentation | Tight character banners, JSON-vs-text, log clipping | Can the caller read the full actionable command? |

## 2. Catch-22, Parity & TUI Lifecycle Checks

- **Self-blocking gates:** verify the gate permits its own recovery/receipt/ack across POSIX (`&&`, `;`), PowerShell, `cmd.exe`, and `py -3`/python while denying chained arbitrary commands.
- **State-root & L2 parity:** verify linked `git worktree` roots (`git-common-dir`), 100% L2 `references/*.md` coverage in `harness-index.json`, and 1:1 `launch.js` == `launch.py` payload parity.
- **TUI & Subprocess Stream Isolation:** verify Alternate Screen Buffer (`\033[?1049h`/`l`), cursor restore, `term_lines - 1` row clamping, `SIGWINCH` redraw, `SIGHUP`/`SIGBREAK` cleanup, and explicit `ce-plan` reopen. Child processes beneath a cursor-addressed frame must never write directly to inherited `stdout`/`stderr`; run housekeeping before frame start and pipe child messages through `note()`/`detail`.
- **Executable-vs-State Dual-Scope Asymmetry:** resolve harness executables along `project -> git_main_root -> active_user_payload`, while anchoring mutable stores, indexes, receipts, and scratch files strictly to the consumer `project` root.
- **Presentation limits:** keep required error flags within first 200-240 chars of truncated host outputs.

## 3. Escalation Rule

After two failed localized patches, halt edits, map every caller/callee edge, write one end-to-end regression test, and fix the architectural seam.
