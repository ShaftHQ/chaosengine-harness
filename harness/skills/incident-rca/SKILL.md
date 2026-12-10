---
name: incident-rca
description: Use for scientific debugging: reproduce, isolate, hypothesize, prove root cause, regression-proof.
license: MIT
permissions:
  - read
  - write
---

# Incident RCA

Scientific debugging loop. Load ONE card.

## Cards

| Need | Load |
| --- | --- |
| Minimal repro and bisect | [minimal-repro-and-bisect.md](references/minimal-repro-and-bisect.md) |
| Profiling and diagnostics | [profiling-and-diagnostics.md](references/profiling-and-diagnostics.md) |
| Postmortem and prevention | [postmortem-and-prevention.md](references/postmortem-and-prevention.md) |
| 5-layer forensic pipeline audit | [pipeline-forensic-audit.md](references/pipeline-forensic-audit.md) |
| Local repro, rewind & blast radius | [repro-artifacts-rewind-and-blast-radius.md](references/repro-artifacts-rewind-and-blast-radius.md) |

## Rules

- Root cause before fix. 3 failed fixes -> rethink.
- Minimal repro first; bisect for regressions.
- Regression test mandatory.
