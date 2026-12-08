---
name: engineering-craft
description: Use for language-agnostic construction standards: clarity, explicit invariants, minimal surface.
license: MIT
permissions:
  - read
  - write
---

# Engineering Craft

Construction standards, language-agnostic. Load ONE card.

## Cards

| Need | Load |
| --- | --- |
| Boundaries and types | [boundaries-and-types.md](references/boundaries-and-types.md) |
| Modularity and refactoring | [modularity-and-refactoring.md](references/modularity-and-refactoring.md) |
| Concurrency and performance | [concurrency-and-perf.md](references/concurrency-and-perf.md) |
| Performance profiling & budgets | [performance-and-budgets.md](references/performance-and-budgets.md) |
| Cross-OS & minimal-env portability | [cross-os-portability.md](references/cross-os-portability.md) |
| Code review standards | [code-review-standards.md](references/code-review-standards.md) |

## Rules

- Clarity over cleverness. Minimal public surface.
- Invariants explicit in types/tests, not comments.
- No speculative abstraction (rule of three).
