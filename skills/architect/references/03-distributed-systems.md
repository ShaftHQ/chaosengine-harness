# 3. Distributed Systems

Assume partial failure. Design for it.

## Core

- Timeouts on every remote call (never infinite).
- Retries with exponential backoff + jitter; idempotent only.
- Circuit breaker per dependency; fail fast when open.
- Bulkheads: isolate thread pools/queues per dependency.
- Backpressure: bounded queues, reject when full.

## Consistency

- Prefer idempotency keys over distributed transactions.
- Saga for multi-step; compensating actions defined.
- Outbox pattern for DB + event atomicity.
- Read models eventually consistent; surface staleness.

## Failure modes

- Retry storms (no jitter, no cap).
- Lost updates (no idempotency).
- Split brain (no leader election).
- Cascade (no bulkhead).

## Checklist

- [ ] Timeout + retry + breaker per dep
- [ ] Idempotency key documented
- [ ] Saga compensation tested
- [ ] Load shed tested at 2x
