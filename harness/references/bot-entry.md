# Bot entry

No auto-load: Grok Bot, OpenBot, custom GPT. Delegation ladder applies.

1. `<python> .chaos-engine/tool.py entry` loads `identity.md`, `companions/ethics-card.md`, `skills/chaos-engine/SKILL.md`, `companions/style-card.md`; [retrieve](retrieve-first.md).
2. `tool.py delete-check <paths>` before delete.
3. Fresh worktree: install/repair missing overlay. Helpers live under `.chaos-engine/runtime/`. Never `--no-verify`.
4. Commit identity: [H-IDENTITY](execution-workflows.md#commit-identity-h-identity).

`tool.py pre-done`: ~90-line vertical slice or `size_waiver` (epic or batch waiver). PDCA cap is 3; `blocking: unverifiable` (`runtime/owner_gate.py`). Never arm `gh pr merge --auto`. `gh pr merge --merge` only after required checks are green and the owner has authorized the merge. Learning Session after every final delivery. Definition of Done: `tool.py dod <PR>`.

## Mechanical gates

`tool.py ethics-check` on assessment submit / live answer-feed (exit 0 ok; exit 2 `live_feed`). `tool.py pre-done --gate`, `tool.py dod`, `tool.py resume`, `tool.py signoff-verify` (SHA-256 PR/non-repo). Judgement stays prose. backup dir = push.

## Session cap

35 min (`checkpoint --budget` exits 3). Spec: `tool.py checkpoint TASK STEP --start --spec PATH` (or `spec-<task>.md`); else exits 4.

Custom rules: Ask first for send, pay, delete. Do not publish private skill.
