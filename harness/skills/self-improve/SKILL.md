---
name: self-improve
description: "Use after delivery for a Learning Session; harness lessons file issues, product lessons queue."
---

# self-improve — ChaosEngine learning & adapting

Full procedure and retrospective format: [references/session-procedure.md](references/session-procedure.md).

## When

- **Primary:** Learning Session after every final delivery. Never arm `gh pr merge --auto`.
- **Not:** every casual turn, and never the Learning Session PR's own merge.

## Dual track

| Track | Destination | Reference |
| --- | --- | --- |
| Harness (skills, hooks, stores, installer/doctor) | GitHub issue only (never local queue or chat) | [activation.md](references/activation.md) |
| Product (enhancements for product under dev) | Queued issues via `learning.py --track product` | [product-track.md](references/product-track.md) |

- Taxonomy: [observation-taxonomy.md](references/observation-taxonomy.md). Adopt/reject: [research-adopt-reject.md](references/research-adopt-reject.md). Meta-calibration: [meta-skill-calibration.md](references/meta-skill-calibration.md). Skill sync: [cross-agent-skill-sync.md](references/cross-agent-skill-sync.md). Trace-to-skill: [trace-to-skill-and-placement.md](references/trace-to-skill-and-placement.md).
- Roadmap: [self-improve-master-plan.md](../../references/harness-learn.md#chaosengine-self-improve-master-plan). Firewall: [context-firewall.md](../../references/context-firewall.md).
- Offline cadence: `meta_optimize.py review` ([meta-optimize](../../references/meta-optimize.md)); opt-in PRs: `draft_skill_pr.py` ([draft-skill-pr](../../references/draft-skill-pr.md)).

## How & retrospective close

Wrap `learning.py`; never auto-install skill patches or write unverified output into trusted memory/skills. A lesson without a named outcome does not become a skill.

Write the learning retrospective only after the merge SHA exists and after subagents and monitors have exited. A non-required check must not start the note and must not be the only reason the note waits. Abstract and generalize any correction, retro, failure, or reflection, then dedupe against `main` and open/closed issues; file surviving rules under the #417 gate. File actionable lines with `gh` on the configured upstream (`scripts/ci/chaos-engine-upstream.txt` external-example or `CHAOS_ENGINE_UPSTREAM_REPO`) for ChaosEngine changes, or on the project that uses ChaosEngine when private. An actionable ChaosEngine change needs owner approval before filing. `nothing actionable` is the only close with no URL when no actionable line remains; `awaiting approval:` plus a non-empty draft is the other close with no URL. Novel stop-doing and start-doing lines default to those awaiting-approval enhancement drafts (skill embed after approval), not chat-only. Harness bug opens and those drafts include an Evidence pack (`runtime/ticket_evidence.py`: date, tip SHA, PR/issue URLs, CI URLs, log excerpt, checkpoint) and fail closed when a required field is missing without `<!-- evidence-pack: waived -->`.
