# End-to-End Multi-Layer Forensic Pipeline Auditing

Load when a failure appears intermittent, environment-specific, or "fixed at the symptom" yet keeps recurring downstream. Never stop at the first failing line or stack frame.

## 1. Trace All Five Layers Before Patching

Walk the request or event across all five boundaries in order:

| Layer | What Can Break Silently | Audit Question |
| --- | --- | --- |
| 1. Config & registration | Unmatched globs, stale matchers, wrong precedence, OS quote stripping | Does the host/tool even invoke the entrypoint for every variant? |
| 2. Entry & fast-path | Early-exit caches, missing env/cwd fallback, symlinked worktrees | Does fast-path skip required setup or read stale state? |
| 3. Normalization & adapters | Tool-name folding, OS path separators (`\` vs `/`), CLI flag forms (`--k=v` vs `--k v`) | Are all equivalent inputs canonicalized once? |
| 4. Guard / business logic | Order-of-checks inversion, catch-22 self-blocks, wrong TTL/epoch scoping | Does rule A block the recovery command for rule B? |
| 5. CLI / UI presentation | Tight character banners, JSON-vs-text stdout/stderr, log truncation | Can the caller actually read the full actionable command? |

## 2. Explicit Catch-22, Parity & TUI Lifecycle Checks

- **Self-blocking gates (catch-22):** verify the gate parses and permits its own recovery/receipt/ack command across POSIX shells (`&&`, `;`), PowerShell (`Set-Location`), `cmd.exe`, and `py -3`/python launchers while rejecting chained arbitrary commands.
- **State-root drift & L2 reachability:** confirm state paths resolve consistently from subdirectories, symlinks, or linked `git worktree` checkouts (`git-common-dir` vs `cwd`), all L2 `references/*.md` cards appear in `harness-index.json`, and `launch.js` matches `launch.py` under differential payloads.
- **Terminal / TUI lifecycle:** verify Alternate Screen Buffer (`\033[?1049h` / `\033[?1049l`), hidden cursor (`\033[?25l` / `\033[?25h`), `term_lines - 1` row clamping (zero primary scrollback growth), `SIGWINCH` resize redraw, `SIGHUP`/Windows `SIGBREAK` sentinel cleanup, and explicit user override of IDE-terminal auto-suppression (`ce-plan`).
- **Presentation & truncation limits:** verify error banners and JSON outputs keep all required flags within host UI truncation windows (e.g., first 200-240 characters).

## 3. Escalation Rule

If two localized patches fail on the same pipeline, halt localized edits, map every caller/callee edge across all 5 layers, write a single regression test reproducing the full cross-layer flow, and fix the architectural seam.
