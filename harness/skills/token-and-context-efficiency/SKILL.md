---
name: token-and-context-efficiency
description: "Use to optimize token spend, prompt-cache hits, compaction survival, and model routing."
license: MIT
permissions:
  - read
---

# Token and Context Efficiency

1. **One Task, One Session:** Fresh thread per task; write a workspace handoff receipt near window limits.
2. **Cache Prefix:** `cache_read` (~0.1x), `cache_write` (~1.25x), `uncached_input` (1x), `output` (3-5x). Keep rules, MCP schemas, and model static mid-loop.
3. **`@` Precision & Routing:** Attach exact files/diffs; route `Ask` -> `Plan` (zero edits) -> `Build` (2x `Fast` only on P0s); interrupt drift early.

- Cache & 90% compaction: [references/cache-and-compaction.md](references/cache-and-compaction.md)
- Mode routing: [references/mode-and-model-routing.md](references/mode-and-model-routing.md)
- Budget check: [scripts/audit_context_budget.py](scripts/audit_context_budget.py)
