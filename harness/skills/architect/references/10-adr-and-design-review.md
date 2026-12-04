# 10. ADR and Design Review

Hard-to-reverse choices get a 10-line ADR.

## ADR template

```
# ADR-NNN: title
Status: proposed|accepted|superseded
Context: problem and forces
Decision: what we chose
Consequences: trade-offs accepted
```

## Design review

- Review order: design > correctness > tests > clarity.
- Severity: blocker/major/minor/nit.
- Every comment actionable or question.
- Approve only when blockers resolved.

## Failure modes

- ADR written after the fact (no decision captured).
- Review bikeshedding style.
- No owner for follow-ups.

## Checklist

- [ ] ADR for hard-to-reverse choice
- [ ] Reviewer named
- [ ] Action items tracked
- [ ] Supersession path clear
