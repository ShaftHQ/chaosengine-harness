# Bot entry

No auto-load: Grok Bot, OpenBot, custom GPT. Delegation ladder applies.

1. `<python> .chaos-engine/tool.py entry` loads `identity.md`, `ethics-card.md`, `SKILL.md`, `style-card.md`; [retrieve](retrieve-first.md).
2. `tool.py delete-check <paths>` before delete.

`tool.py pre-done`: ~90 lines or `size_waiver` (epic/batch: one grouped PR).
Max 3 PDCA; `blocking: unverifiable` (`runtime/owner_gate.py`). Never `gh pr merge --auto`; merge via `gh pr merge --merge`. Learning Session after every final delivery.

## Mechanical gates

`tool.py ethics-check`, `tool.py pre-done --gate`, `tool.py dod`, `tool.py resume`. Judgement stays prose. backup dir = push.

Custom rules: Ask first for send, pay, delete. Do not publish private skill.
