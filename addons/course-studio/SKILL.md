---
name: course-studio
description: Use when building a branch-tested technical course repo, student extracts, or multi-chapter training decks.
permissions: [bash, read, write, env]
---

# Course studio (add-on)

Optional add-on installed only with `--with-course-studio`.

## Capabilities

- [course_repo_builder.py](scripts/course_repo_builder.py): compile curriculum spec JSON into CI-tested `lesson-XX-<slug>` Git branches/tags + clean student starter & solution archives.
- [course_preflight.py](scripts/course_preflight.py): validate AI disclosure, pricing/coupon validity window, video loudness (`-14`/`-16 LUFS`), caption completeness, and cross-chapter slide-deck WCAG coherence.
- [DESIGN-SPEC.md](references/DESIGN-SPEC.md): `1920x1080` slide-deck palette, contrast (`>= 4.5:1`), and layout coherence spec.
