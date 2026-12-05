---
name: opencode-delegate
description: Use when the orchestrator should delegate one free local OpenCode writer pass instead of editing the tree.
---

# OpenCode delegate

The orchestrator delegates a free writer instead of editing the tree. Do these steps in order:

1. Write the brief.
2. Preflight it.
3. Record the free receipt.
4. Run `dispatch.py argv` once.
5. Run the printed opencode command.

`dispatch.py argv` uses context budget 65536 unless the chosen runtime reports `served_context`. Preflight calls `validate_brief_check` and `validate_small_context_brief` from `harness/skills/local-agency/scripts/dispatch.py` with budget 65536 on the brief file text.

The gate sentence "the free writer command must name the brief file" also means a required brief phrase is missing. Fix the brief and re-run preflight. Do not launch until preflight exits 0.

Record the receipt on the worktree and on the session project root: rung free, free selected, effort high. Create a `.chaos-engine` directory in the worktree so the receipt root resolves. Do not commit that directory.

Prefer llamacpp and model qwen-coder, with `--pure --auto`, and `OPENCODE_CONFIG` from the argv JSON only. Do not write a durable OpenCode config.

The writer does not commit. The orchestrator reviews the diff and commits.

The launch prompt must contain `brief_path` and the absolute brief path. The shell command must contain `--variant high`.

## Watch the run

`opencode run` does not exit when the writer finishes a turn. Starting the command is not enough.

After the process is alive, delegate a monitor. The monitor polls the process, the terminal log, and `git status` in the worktree. It does not touch files, and it does not stop the process while the writer is still reading or saving files.

The monitor returns on the first of these:

- `git status` shows a product path (ignore an untracked `.agents/` pointer)
- the process exits
- the terminal log is quiet for 8 minutes

The orchestrator then reads the diff. When the writer has stopped and the process is still alive, the orchestrator stops that process before committing. A second opencode on the same local endpoint waits until this process is stopped. One local endpoint, one live run.

## Example brief

```text
goal: add the free-receipt call
file scope:
files harness/skills/local-agency/SKILL.md
preserve: leave the always-loaded core card untouched
symbol record_free_receipt
harness/skills/local-agency/SKILL.md:L30-L34
frozen_files: [do-not-touch.json]
acceptance: the receipt call is present
test command: python3 -m pytest -q tests/scripts/test_harness_optimization_invariants.py
verify: python3 -m pytest -q tests/scripts/test_harness_optimization_invariants.py
stop: stop when that test passes
brief_path /tmp/ce-opencode-delegate-example-brief.md
The launch prompt must contain brief_path and the absolute brief path /tmp/ce-opencode-delegate-example-brief.md.
The shell command must contain --variant high.
```
