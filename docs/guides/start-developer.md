# Developer, five minutes

Frontend and backend use the same loop. You do not need Java, and you do not need a SHAFT checkout. Specs, stories, and test plans are in scope, not only source diffs.

- **Backend start:** a contract, a fixture, and a failing check (status, payload, and failure you refuse to hide) are enough to start; a check that only imports the module is not done.
- **Frontend start:** a story, a screenshot, and a failing check (observable layout, state, empty, and error) are enough to start; a check that only renders is not done.

## Loop

1. Start from a ready story: one problem, testable acceptance criteria. The [product owner](start-product-owner.md) and [scrum master](start-scrum-master.md) gates are the same ones you should refuse to skip.
2. Agree the check with the [tester](start-tester.md) before changing code or screen. Executable checks exist before implementation details get baked into the proof.
3. Change only what the criteria ask. An intent-match review rejects a green check that contradicts the story.
4. One adversarial review is the floor, including a typo-sized edit. Public, irreversible, or outbound work needs two. A green unit-test job does not waive the review.

Host setup is one page per tool under [tools](tools/). Install steps are in [INSTALL.md](../../INSTALL.md).

## Proof in this repo

```bash
python3 -m unittest tests.scripts.test_sdlc_flows_8059
```
