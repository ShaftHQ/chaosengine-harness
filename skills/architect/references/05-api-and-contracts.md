# 5. API and Contracts

Additive by default. Hyrum's law applies.

## Rules

- Version at boundary (URL or header); never break v1.
- Idempotent writes (idempotency key).
- Pagination, filtering, sorting explicit and stable.
- Errors: machine code + human message; no stack traces.
- Contract tests at every boundary (consumer-driven when possible).

## Evolution

- Add fields (optional) freely.
- Remove only after deprecation window + telemetry.
- Never change meaning of a field.

## Failure modes

- Undocumented implicit behavior becomes dependency.
- Breaking change shipped as minor.
- No deprecation telemetry.
- Inconsistent error shapes.

## Checklist

- [ ] Contract test green
- [ ] Deprecation policy stated
- [ ] Backward compat verified
- [ ] Idempotency tested
