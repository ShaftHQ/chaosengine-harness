# Bot entry

No auto-load: Grok Bot, OpenBot, custom GPT. Delegation ladder applies.

1. `<python> .chaos-engine/tool.py entry` loads `identity.md`, `companions/ethics-card.md`, `skills/chaos-engine/SKILL.md`, `companions/style-card.md`; then [retrieve](retrieve-first.md).
2. `tool.py delete-check <paths>` before delete.

`tool.py pre-done` uses ~90 lines or `size_waiver`. Small vertical slice. Epic/batch waiver: one grouped PR.

At most 3 local PDCA loops; `blocking: unverifiable`. Never arm `gh pr merge --auto`; merge with `gh pr merge --merge`. Learning Session after every final delivery.

## Mechanical gates

`tool.py ethics-check`. `tool.py pre-done --gate`. `tool.py dod`. `tool.py resume`.

Custom rules: Ask first for send, pay, delete. Do not publish the private skill.
