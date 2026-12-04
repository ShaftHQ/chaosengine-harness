# 9. Legacy Evolution

Characterize before changing. Strangler over big bang.

## Steps

1. Characterize: tests capturing current behavior.
2. Identify seams; make change possible.
3. Small safe steps; each deployable.
4. Strangler: new behind facade, route traffic gradually.
5. Retire old once telemetry shows zero use.

## Rules

- Never big-bang rewrite without characterization.
- Keep new and old coexisting until proven.
- Feature flags for rollout and rollback.
- Debt: name, price, file; pay where you touch.

## Failure modes

- Rewrite that loses edge cases.
- Flag never removed.
- Dual maintenance forever.

## Checklist

- [ ] Characterization tests
- [ ] Seams identified
- [ ] Rollback plan
- [ ] Retirement criteria stated
