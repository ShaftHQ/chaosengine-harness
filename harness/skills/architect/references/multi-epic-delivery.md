# Dependency-Ordered Multi-Epic Execution Planning

Load when delivering a sequence of multiple dependent issues/epics in a single coordinated branch or mega-PR without thrashing or blowing repo budgets.

## 1. Strict Dependency Ordering

Sequence work bottom-up so every layer validates on solid ground:

1. **P0 blockers & feedback loops first:** fix broken gates, self-blocks, reflection/logging bugs, and safety invariants before scaling work.
2. **Shared runtime & cross-OS primitives second:** land path resolvers, minimal-env subprocess guards, adapters, and store bridges cleanly.
3. **Hygiene, quarantine & budget reclamation third:** burn down failing/stale test quarantine, tighten frontmatter/bundle budgets, and prune dead artifacts *before* adding new features or docs.
4. **Domain features & L2 skills fourth:** route new domain depth into L2 `references/*.md` cards indexed in `harness-index.json` at `0` `max_skill_listing_chars` cost; build new modules inside reclaimed budget headroom.
5. **Docs, visuals & dependency bumps last:** synchronize human/agent docs and assets once behavior and CLI contracts settle.

## 2. Execution Discipline per Slice

- **In-flight PR sequencing guard:** check `gh pr list --state open` before grooming or rewriting tickets so active PR scopes are never clobbered mid-flight.
- **Business KB closed loop:** consult matching `<overlay>/wiki/*.md` rules before planning (`tool.py kb impact`), seed `ce-plan` steps 1:1 from hydrated `AC-*`, and verify KB + `traceability-matrix.md` write-back before Done.
- **Refactor and delete before appending:** remove superseded branches and consolidate duplicate helpers while adding the slice.
- **Consolidate tests:** extend existing subsystem test files with compact table-driven cases instead of creating sparse boilerplate files.
- **Gate every slice before committing:** run targeted tests + affected shards + hygiene/budget/undefined-name checks, then commit and push the green slice regularly.
- **Review loop at the end:** open ONE Draft PR (or run local unpushed review rounds), execute a fresh-context adversarial review in parallel with first CI, fix all findings in one verified cluster pass, and flip to Ready once green.
