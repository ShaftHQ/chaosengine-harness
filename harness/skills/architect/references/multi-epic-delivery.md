# Dependency-Ordered Multi-Epic Execution Planning

Deliver dependent issues/epics in one coordinated branch/PR without blowing repo budgets.

## 1. Strict Dependency Ordering

Sequence work bottom-up:
1. **P0 blockers & loops first:** fix broken gates, self-blocks, logging, and safety invariants.
2. **Shared runtime & cross-OS primitives:** land path resolvers, minimal-env guards, and store bridges.
3. **Hygiene & budget reclamation:** clear stale quarantine, tighten budgets, and prune dead artifacts *before* adding features/docs.
4. **Domain features & L2 skills:** route depth into L2 `references/*.md` indexed in `harness-index.json` at `0` `max_skill_listing_chars` cost.
5. **Docs, visuals & pins last:** sync docs and assets once contracts settle.

## 2. Execution Discipline per Slice

- **In-flight PR guard:** check `gh pr list --state open` before rewriting tickets so active PR scopes stay intact.
- **KB closed loop:** check `<overlay>/wiki/*.md` (`tool.py kb impact`), seed `ce-plan` steps 1:1 from `AC-*`, and write back KB + `traceability-matrix.md` before Done.
- **Refactor before appending:** remove superseded branches and duplicate helpers; extend existing tests with compact tables.
- **Gate & review:** run targeted tests + affected shards + hygiene/budget/undefined-name checks per slice; open ONE Draft PR, run fresh adversarial review in parallel with CI, fix once, and mark Ready.
- **Zero-prompt Epic & In-Place Body Contract:** fold fragmented specs into `< 60,000`-char Epics via `gh issue edit <N> --body-file ...` (never split specs/code across comments), embedding `<details>` reference code, `## Autonomous Implementation Steps`, `## Deterministic Validation & Acceptance Gates`, and `Labels` + `Type`.
