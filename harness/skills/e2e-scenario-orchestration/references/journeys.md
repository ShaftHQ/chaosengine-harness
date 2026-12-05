# Journeys

A journey is one user goal across the surfaces that goal really touches. It is not a tour of every screen.

## ATDD

Given the seeded state. When the user acts. Then the observable outcomes hold. The example is the specification. Keep one Then that can fail alone.

## Hybrid pattern

1. Seed through the API or a database fixture the test owns.
2. Act through the GUI on one surface (web or mobile).
3. Assert the UI state, the API read-back, and the committed database row.

Skip a surface the scenario does not use. Say so in the report as not executed.

## Data and time

Factories build synthetic people, cards, and addresses. No real names, national IDs, or production tokens. Freeze the clock. A retry uses the same seed.

## Non-functional bar

| Characteristic | Check |
| --- | --- |
| Interaction capability | Keyboard path, accessible name, contrast against WCAG 2.2 |
| Performance efficiency | The action finishes inside the named latency budget |
| Reliability | One injected fault or dropped network, then the recovery the product promises |
| Security | OWASP ASVS 5.0, API Top 10, or MASVS control named and checked, not exploited |

A missing bar is "Not executed / Not measured", not a pass.
