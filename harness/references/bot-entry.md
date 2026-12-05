# Bot entry

No auto-load: Grok Bot, OpenBot, custom GPT. Delegation ladder applies.

1. `<python> .chaos-engine/tool.py entry` loads `identity.md`, `companions/ethics-card.md`, `skills/chaos-engine/SKILL.md`, `companions/style-card.md`; [retrieve](retrieve-first.md).
2. `tool.py delete-check <paths>` before delete.
3. Fresh worktree or missing overlay scripts (`tool.py`, `hooks/launch.py`, `scripts/ci/overlay_pre_push.py`, `runtime/client_name_scrub.py`): install or repair in that worktree. Helpers live under `.chaos-engine/runtime/`, not the overlay root. Do not skip gates with `--no-verify`.
4. Commit identity: [H-IDENTITY](execution-workflows.md#commit-identity-h-identity).

`tool.py pre-done`: ~90-line vertical slice or `size_waiver` (epic/batch waiver: one grouped PR).
PDCA cap is 3; `blocking: unverifiable` (`runtime/owner_gate.py`). Never arm `gh pr merge --auto`. Merge with `gh pr merge --merge` only after required checks are green and the owner has authorized the merge. Learning Session after every final delivery.
Definition of Done: `tool.py dod <PR>`.

## Mechanical gates

`tool.py ethics-check` before assessment submit or live answer-feed (default `.chaos-engine-state/ethics-receipt.json`; exit 0 allow or approved alternative; exit 2 person-only submit, decline, or `live_feed`). Also `tool.py pre-done --gate`, `tool.py dod`, `tool.py resume`. Judgement stays prose. backup dir = push.

## Session cap

35 min (`checkpoint --budget` exits 3). First in-flight checkpoint needs a spec: `tool.py checkpoint TASK STEP --start --spec PATH` (or `spec-<task>.md` in the spec dir). A non-done step without a spec exits 4.

Custom rules: Ask first for send, pay, delete. Do not publish private skill.
