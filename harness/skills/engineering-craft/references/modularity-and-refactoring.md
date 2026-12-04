# Modularity and Refactoring

Small safe steps; characterize first.

## Rules

- One reason to change per module.
- Dependencies point inward (dependency rule).
- Refactor under characterization tests.
- Delete dead code; don't comment out.

## Failure modes

- God module.
- Circular dependencies.
- Refactor without tests.

## Checklist

- [ ] Module responsibility single
- [ ] No cycles
- [ ] Tests green before/after
- [ ] Dead code removed
