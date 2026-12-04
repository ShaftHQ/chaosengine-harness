# 6. Frontend and Client

Client state is a cache, not source of truth.

## Rules

- Server state via cache (React Query/SWR); UI state separate.
- Optimistic updates with rollback on error.
- Accessibility: keyboard, screen reader, contrast (WCAG AA).
- Bundle budget enforced in CI; code split by route.
- Never trust client input; validate server-side.

## Failure modes

- Stale cache after mutation.
- Memory leaks (subscriptions not cleaned).
- Layout shift (no dimensions).
- Over-fetching (no pagination).

## Checklist

- [ ] Loading/error/empty states
- [ ] a11y audit
- [ ] Bundle size budget
- [ ] Offline/degraded behavior defined
