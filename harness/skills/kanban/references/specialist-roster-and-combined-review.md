# Specialist Roster, Mid-Run Owner Support, and Combined-Result Review

1. **Disjoint Slices & Builder/Publisher Split:** Assign non-overlapping file ownership and scoped `@` context to each worker; keep VM build/test workers separate from thin external API publishers.
2. **Mid-Run Subagent-to-Owner Check-In:** Workers hitting an auth/policy denial, newly arrived upstream tickets, or 50% step budget must pause and ask their delegating owner for feedback/support with staged artifact paths and 2 unblock options rather than spinning silently.
3. **Pre-Publish Drift & Combined-Result Gate:** Sweep live open issues (`>= #<baseline>`) for newly filed items or partial shells, merge parallel slices into one integration tree, and verify round-trip Markdown `git apply --check` (`diff -qr == 0`).
4. **Local Output Discipline:** Build workers write outputs strictly to local workspace `output/` without speculative external storage writes.
5. **Pre-Warmed Toolchains & Pure-Local Builder Whitelists:** Pre-build user-space CA truststores (importing `$SSL_CERT_FILE` into standalone runtime `cacerts`) and HTTP `User-Agent` configs once in the orchestrator before fanning out parallel workers, and restrict builder subagents strictly to local filesystem/shell tools so zero workers stall on external tool approval prompts.
