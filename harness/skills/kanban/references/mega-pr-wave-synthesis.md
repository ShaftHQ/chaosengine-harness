# Mega-PR Wave Synthesis

Use when integrating multiple open issues cleanly into a single cohesive pull request.

## Bottom-Up Dependency Sequencing

1. **Wave 0 (Capacity & Hygiene):** Reclaim `SIZE_CAP` / test budget headroom and consolidate duplicate stems before adding new features or suites.
2. **Wave 1 (Stabilization):** Fix runtime entrypoints, CI timeouts, flaky xdist tests, and pre-flight guards so the baseline signal is crisp and reliable.
3. **Waves 2-N (Additive Capabilities):** Layer independent vertical slices bottom-up (runtime helpers -> addons -> CLI wiring -> tests), verifying each wave's unit tests before advancing.

## Active-PR Ticket Protection

- Before editing or closing any ticket in a wave, check open PRs (`gh pr list --state open --json number,body,headRefName`).
- Never mutate, close, or steal scope from an issue already linked to an active teammate/bot PR; pause and coordinate if overlap appears.
- Ship atomic wave commits locally, run full shard + eval + hygiene gates at wave completion, then open one clean PR listing every closed issue (`Closes #N`) only after all waves pass review.

## Lean Wave Dispatching

- Keep multi-issue orchestration prompts `< 45` lines by delegating implementation details to `gh issue view <N>` on self-contained issue bodies.

## Pre-Seeded Dirty-Tree `HEAD` Reconciliation

- When an owner pre-extracts a kit or patch set into the working tree before starting a wave, never run `git reset --hard` or `git checkout -- .`. Stash with `git stash push -u`, cut the feature branch from `origin/<base>`, `git stash pop`, merge any overwritten tracked configs/runners against `git show HEAD:<path>`, and delete shadowed `.js`/`.jsx`/`.tsx` duplicate route or swizzle twins before building.
