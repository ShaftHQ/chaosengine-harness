# Resilience and DR

Survive failure and recover.

## Rules

- Multi-AZ; tested failover.
- Backups with tested restore (RPO/RTO).
- Chaos experiments for critical paths.
- Graceful degradation when deps down.

## Failure modes

- Untested backups.
- Single point of failure.
- No degradation path.

## Checklist

- [ ] RPO/RTO stated
- [ ] Restore tested
- [ ] Failover tested
- [ ] Degradation documented
