# Code-Grounded Backlog Grooming & Non-Binding Spec Authoring

Load when grooming open issues, consolidating overlapping tickets into an epic, rewriting thin issues, or preparing an issue body for an autonomous/human implementer.

## 1. Code-First Issue Verification & In-Flight Protection

Before trusting any open issue description:
1. **Fetch live open tickets & active PRs:** run `gh issue list`, `gh issue view <N>`, and `gh pr list --state open`.
2. **In-Flight Active PR Protection:** never rewrite or close open issues actively being delivered by an open PR unless explicitly superseding that PR.
3. **Verify against `HEAD` & reuse-before-reinvent:** search existing `harness/runtime/`, `harness/skills/`, and `addons/` modules to extend rather than inventing parallel stacks; preserve original reporter context when expanding user issues in place.

## 2. Full-Body Spec Authoring Standard

Update surviving tickets via **full-body replace** (never fragment requirements across stacked issue comments):

- **Baseline, Priority & 3-Budget Delta Header:** pin baseline version/commit, priority (`P0`–`P3`), and explicit deltas for `always-loaded-budget.json`, `max_skill_listing_chars`, and `SIZE_CAP`.
- **Root-Cause Anchors & Brand Lock:** cite exact verified `file:line` spans; any visual/SVG/video output must enforce `data-geometry="quantum-mandate-v4"` zero-logo-drift brand assets.
- **Proposed Waves & Acceptance Criteria:** clear, falsifiable behavior checks per wave across Linux/macOS/Windows and boundary partitions.
- **Verification Commands:** concrete test/lint/build commands the implementer can execute directly.

## 3. Embed the Non-Binding Reference Clause

Include this calibration principle near the top of every engineering spec so implementers verify reality over stale assumptions:

> **Non-Binding Reference:** Treat proposed waves and commands as high-signal guidance, not a rigid contract. Inspect live code first; challenge, simplify, or refine placement and steps whenever live evidence reveals a cleaner or safer path.
