# Product owner, five minutes

You do not need Java, and you do not need a SHAFT checkout. Stories, acceptance criteria, and verified Domain Vault briefs are the core artefacts.

## Start

1. Install ChaosEngine into the repository holding your specs ([INSTALL.md](../install.md)). Any supported host works cleanly.
2. Pull an existing Jira, Azure DevOps, GitHub, or GitLab ticket automatically via `python3 .chaos-engine/tool.py intake <ref-or-url> --seed-plan`, or author one crisp problem statement with user-visible bounds.
3. Add falsifiable acceptance criteria (`AC-1..AC-n`). Ambiguous adjectives without measurable numbers (`fast`, `clean UX`, `TBD`) stay flagged under `## Ambiguities & Open Questions`.
4. Leave the item not ready until acceptance criteria pass refinement without mixing independent problems.

## Gates

The ready gate rejects items with named diagnostics: missing criteria (`missing-criteria`), untestable wording (`untestable-criteria`), or mixed unrelated work (`mixed-problems`) via `sdlc_flows.ready_gate` and `sdlc_flows.refine`. One adversarial intent-match review applies even to small edits; high-stakes changes require two reviews. Hand ready items to a [tester](start-tester.md); flow cadence belongs with the [scrum master](start-scrum-master.md).

## Proof in this repo

```bash
python3 -m unittest tests.scripts.test_sdlc_flows_8059
```
