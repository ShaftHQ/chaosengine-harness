# Local agency: brief and preflight

Loaded on demand from the [local-agency skill](../SKILL.md).

## CE brief (design turns)

For design/spec-shaped local turns, build a locator-only system brief with [`ce_brief.py`](../../../runtime/ce_brief.py) or via dispatch:

```text
python3 .chaos-engine/skills/local-agency/scripts/dispatch.py brief --json
python3 .chaos-engine/skills/local-agency/scripts/dispatch.py --prefer llamacpp config --with-ce-brief
python3 .chaos-engine/skills/local-agency/scripts/dispatch.py --prefer llamacpp chat --prompt '…' --with-ce-brief
```

Do not dump full SKILL bodies into the model context.
Unit/eval contracts: [`ce-brief-unit-fixtures.json`](../../../evals/ce-brief-unit-fixtures.json).

## CE project pointers (OpenCode preflight)

Before emitting `config` / `argv` OpenCode material, `dispatch.py` fail-closes unless the
target worktree has ChaosEngine project pointers:

- `AGENTS.md`
- `.agents/skills/chaos-engine/` (install-generated skill adapter)

`--pure` only disables external plugins; it does **not** load ChaosEngine and does **not**
replace those pointers. Missing pointers → `state=UNHEALTHY` with `ce_pointers.missing`.

## Single-slot & <= 65K context guardrails

When `GET /props` or `/slots` reports `total_slots == 1` or `n_ctx <= 65536`, enforce
single-slot discipline:

- Pass pre-sliced diff chunks or `rg` + bounded line ranges instead of whole files > 500 lines.
- Explicitly forbid OpenCode internal `Explore` / sub-agent fan-out.
- Pipe verbose test stdout through `| tail -n 40`.
- Forbid interactive confirmation pauses (`"Shall I continue?"`).
