# Bot entry

No auto-load: Grok Bot, OpenBot, and a custom GPT. The delegation ladder applies.

1. Bigger picture first ([card](bigger-picture-first.md)).
2. `<python> .chaos-engine/tool.py entry` loads `identity.md`, `skills/chaos-engine/SKILL.md`, `companions/caveman-ultra.md`, `companions/ponytail-ultra.md`. Then retrieve ([retrieve-first](retrieve-first.md)).
3. `tool.py delete-check <paths>` before delete.

`tool.py pre-done` uses ~90 lines or `size_waiver`. Small vertical slice. An epic or batch waiver can name one grouped pull request.

Two failed attempts on one approach, then re-plan. At most 3 local PDCA loops. `blocking: unverifiable` (`runtime/owner_gate.py`). Never arm `gh pr merge --auto`. Merge with `gh pr merge --merge`. Learning Session after every final delivery. Then `tool.py maintain`. One doing item.

## Mechanical gates

`tool.py ethics-check`. `tool.py pre-done --gate`. `tool.py dod`. `tool.py resume`. Judgement stays prose. backup dir = push.

## Grok Bot

OpenBot skips these Custom rules. Add Custom rules and Ask first for send, pay, and delete. Do not publish the private skill. It points at `skills/chaos-engine/SKILL.md` and `references/bot-entry.md`. Doctor reports instruction-plus-custom-rules. A missing rule is not healthy. A settings screen this session cannot open is `blocking: unverifiable`.
