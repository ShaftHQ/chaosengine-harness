# Concurrency and Performance

Measure first; fix bottleneck only.

## Rules

- Shared mutable state requires synchronization; prefer immutability.
- Timeouts on all waits; bounded queues.
- Profile before optimizing; target hot path.
- Cache with explicit invalidation and TTL.

## Failure modes

- Premature optimization.
- Race conditions (check-then-act).
- Unbounded concurrency.
- Cache stampede.

## Checklist

- [ ] Profile captured
- [ ] Bottleneck identified
- [ ] Concurrency bounded
- [ ] Regression benchmark added
