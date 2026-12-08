# Code-Grounded Backlog Grooming & Non-Binding Spec Authoring

Load when grooming open issues, consolidating overlapping tickets into an epic, rewriting thin issues, or preparing an issue body for an autonomous/human implementer.

## 1. Code-First Issue Verification Loop

Before trusting any open issue description:
1. **Fetch live open tickets** and read full bodies cleanly (`gh issue list`, `gh issue view <N>`).
2. **Verify against current code (`HEAD`):** search actual files, symbols, workflows, and tests.
   - Already implemented and tested? Link commit/symbol evidence and close cleanly.
   - Superseded by a newer ticket or architectural shift? Merge missing acceptance criteria into the survivor and close as `not planned` (with cross-reference).
   - Overlaps another ticket? Consolidate into one cohesive multi-wave epic before work starts.

## 2. Full-Body Spec Authoring Standard

Update surviving tickets via **full-body replace** (never fragment requirements across stacked issue comments):

- **Baseline & Priority:** pin baseline version/commit, priority (`P0`–`P3`), and hard budget/constraint ceilings (latency, size, backward compatibility).
- **Root-Cause Anchors:** cite exact verified `file:line` spans and runtime symptoms.
- **Proposed Waves & Acceptance Criteria:** clear, falsifiable behavior checks per wave, including cross-OS (Linux/macOS/Windows) and boundary cases.
- **Verification Commands:** concrete test/lint/build commands the implementer can execute directly.

## 3. Embed the Non-Binding Reference Clause

Include this calibration principle near the top of every engineering spec so implementers verify reality over stale assumptions:

> **Non-Binding Reference:** Treat proposed waves and commands as high-signal guidance, not a rigid contract. Inspect live code first; challenge, simplify, or refine placement and steps whenever live evidence reveals a cleaner or safer path.
