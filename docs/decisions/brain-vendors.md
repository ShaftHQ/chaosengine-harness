# Brain vendor decision

Decision record for Issue 536 (central context node and portable retrieval dependencies).

## Decision

Hindsight, Obsidian Sync, Hermes, Muse, and Tailscale are **not** required ChaosEngine dependencies. Core installation, `tool.py retrieve`, `tool.py vault`, `tool.py intake`, and `tool.py kb` remain 100% Python 3.11+ stdlib-only and runnable offline on fresh developer workstations and air-gapped runners.

## Architecture constraints carried into `docs/guides/brain-node.md`

1. **One node per user host:** Centralizes user-scoped memories locally without proliferating per-repo background databases.
2. **One bank with explicit isolation:** Project-scoped facts never leak across unrelated repositories (`project` vs `user` filter).
3. **Recall-first (`tool.py retrieve`):** Offline BM25 lexical ranking over `harness-index.json`, Level 2 skill cards, and Business KB notes guarantees fast answers even when external stores are absent.
4. **Private loopback listener only (`127.0.0.1` / `AF_UNIX` `0600`):** Zero unauthenticated public or mesh network listeners required.
5. **Short facts plus deep cited docs:** Compiled Markdown pages in `<overlay>/wiki/` / `docs/business-kb/` link directly to verified `file:line` source citations.

Related context: Issue 535 and [Brain node guide](../guides/brain-node.md).
