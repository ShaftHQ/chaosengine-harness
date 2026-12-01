# Test design

One card for choosing a technique. Each check may carry `technique` plus `partition` or `boundary`. An input-bearing criterion still needs one invalid partition or one boundary check (`missing-negative-check` in `runtime/sdlc_flows.py`).

## Equivalence partitioning

Use when many inputs should behave the same, so one representative stands for the class.

Valid class: a supported currency code. Invalid class: an empty code.
One check per class. Do not retest every member of a class you already represented.

## Boundary value analysis

Use when behavior changes at a limit: length, count, range, or capacity.

Minimum, just below minimum, and just above maximum.
Tag the check `boundary`. A missing edge here is `missing-negative-check` when the criterion takes input.

## Decision table

Use when two or more conditions combine and each combination can change the result.

Conditions are columns. Each rule is a row. One row is the impossible or rejected combination.
Write the action for that row. Do not leave a condition pair implicit.

## State transition

Use when the outcome depends on the current state and an event, not on the input alone.

Name the states and the event. Cover one legal transition and one illegal event from that state.
Record the state you start from. A diagram is optional; the table is enough.

## Pairwise

Use when many factors exist but faults usually come from a pair, not from every combination.

Pick the factors and the levels. Cover each pair once. Do not expand to the full cartesian product.
Keep one explicit invalid pair so the grid is not only happy paths.

## Metamorphic

Use when you have no single expected value, but a change in the input should change the output in a known way.

Relation: reversing a reversible operation returns the original.
If the relation fails, the check fails. Do not invent an absolute oracle you do not have.

## Scenario

Use when a user goal crosses several steps and the risk is the journey, not one field.

Actor, first step, last observable result.
One scenario is one path. Alternate and error paths are separate scenarios, not a paragraph of maybes.

## Error guessing

Use after the structured techniques, for mistakes history says this area makes.

Name the guessed fault and the observation that would catch it.
This does not replace a partition or a boundary on an input. It adds the case those techniques missed.

## Oracle

A changed test names one oracle: specified, derived, metamorphic, differential, or human.
Three reruns that disagree are flake (`rerun-to-flake` in `runtime/sdlc_flows.py`).
Completion reports keep a requirement, check, and result row.

## Records

[test-plan.md](test-design.md#test-plan), [completion-report.md](test-design.md#completion-report), [incident-report.md](test-design.md#incident-report).

## Tdd

### Test-driven development

Features, fixes, refactors, and behavior changes use strict
RED-GREEN-REFACTOR:

1. RED: add one focused test of observable behavior and run it. Accept only an
   expected assertion failure caused by missing behavior; a pass or setup,
   syntax, or environment error is not RED. If production code was written
   first, revert that new code and restart.
2. GREEN: write only enough production code to pass. Rerun the focused test,
   then the nearest plausible regression check. Fix code, not a valid test.
3. REFACTOR: improve names or duplication only while green, then rerun checks.

Prefer real code; mock only an unavoidable external boundary. A test that
asserts nothing, prints instead of asserting, or mocks the behavior under test
is not a test. Never backfill tests after implementation and call it TDD, or
claim an unrun check. Documentation, guidance, configuration, generated code,
and discarded prototypes may skip test-first; validate their structure or
affected flow instead. If RED or GREEN cannot run, report the blocker and do
not claim verified behavior.

Mocks, or the urge to skip RED: [TDD failure modes](test-design.md#tdd-failure-modes).

This TDD adaptation keeps its MIT notice in
[test-driven-development.LICENSE](test-driven-development.LICENSE).

### Workflow

See [execution workflows](execution-workflows.md). Focused RED-GREEN-REFACTOR
runs occur during PDCA Do; consolidated Check begins only after the
implementation batch and final scope commit.

## TDD failure modes

Load this when a test involves a mock, when you are about to add a method to a
production class for a test's benefit, or when you catch yourself building an
argument for writing the code first.

The entrypoint states the cycle and lists the red-flag phrases. It does not
answer them, and it does not say how to catch any of this while you can still
act on it. That is what is here: a rebuttal per excuse, and a gate per failure.

### Rationalizations, answered

Recognizing the phrase is not enough, because each one arrives wearing a
reason. These are the reasons and what is wrong with them.

| Excuse | Answer |
| --- | --- |
| "Tests after achieve the same thing" | Tests-after answer "what does this do?" Tests-first answer "what should this do?" The order decides what the test asserts. |
| "I will verify it works afterwards" | A test written against finished code passes on its first run. You never saw it fail, so you know nothing about what it catches. |
| "I already tested the edge cases by hand" | Ad-hoc, unrecorded, not repeatable. It cannot re-run when the code changes, which is the moment it would have earned its keep. |
| "Deleting hours of work is wasteful" | The hours are gone either way. The waste is keeping code no check covers. |
| "Keep it as a reference and write the tests first" | You will adapt what is on screen. That is testing after, with extra steps. |
| "I need to explore first" | Fine. Exploration is a prototype, and a prototype is thrown away before the first real test. |
| "It is too simple to break" | Simple code breaks. The test costs less than the argument about whether it was needed. |
| "This one is hard to write a test for" | Listen to it. Hard to test is hard to use, and the design is what is wrong. |
| "TDD is dogma, I am being pragmatic" | Test-first finds the defect before the commit instead of after the deploy. Pragmatism is the argument for it. |
| "The code around this has no tests either" | You are improving that area. Cover what you touch. |
| "This case is different because..." | Finish the sentence out loud. If it does not name a rule, it is the excuse, not a case. |

### Test-only methods in production

A method that only tests call is production surface with no production caller. It
reads as real API to everyone downstream, it can be invoked by mistake, and it
usually parks a resource's teardown on a class that does not own that
resource's lifecycle. Test cleanup belongs in test utilities.

**Gate, before adding any method to a production class.** Is it called only
from tests? Then do not add it. Does this class own the lifecycle of what the
method disposes? If not, it is the wrong class even for production code.

### Mocking without understanding

Mocking broadly to be safe is how a test starts passing for the wrong reason.
The usual shape: the mocked call carried a side effect the test's premise
depended on, so the condition under test can no longer arise and the assertion
proves nothing. Mocking the slow thing at too high a level removes the
behavior along with the slowness.

**Gate, before mocking anything.** Name the real method's side effects, then
say which of them this test depends on. If it depends on any, mock further down
— the external or slow operation itself — never the call the test's premise
runs through. If you cannot say what the test depends on, run it against the
real implementation first and watch what has to happen, then add the least
mocking that keeps it honest. "I will mock this to be safe" and "this might be
slow" are the phrasings that precede this failure.

### Incomplete mocks

A mock assembled from the fields your assertion reads encodes your assumptions
about a structure rather than the structure. Code downstream consumes a field
you did not know about, and the mock is silent about it: the suite stays green
and the integration fails. Mirror the whole structure as it really exists, not
the part this one test looks at.

**Gate, before writing a mock response.** Find the real shape, from a live
example or the contract that defines it, and include every field the system may
read downstream. If you are unsure, include all documented fields. Building a
mock at all means owning the entire structure.

### Asserting on a mock

The entrypoint already rules this out, so treat an assertion on a mock as a
symptom and go after the cause: you arrive here by adding mocks without first
watching the test fail against real code, which means the fix is upstream of
the assertion rather than in it. Delete the assertion or unmock the collaborator
and test the real behavior.

Tells: an assertion matching a mock's own identifier, a mock whose removal turns
the test red for no behavioral reason, a mock you cannot justify out loud.

### When the mock is the problem

Warning signs: setup longer than the test, another mock added for every
collaborator on the way to green, a mock missing methods the real component
has, or a test that breaks whenever the mock changes.

Ask whether the mock is needed at all. A test against real collaborators is
often smaller than the mock it would have replaced.

## Static-analysis ACTION_REQUIRED gate

Permanent rule: any static-analysis check in `ACTION_REQUIRED` for a ≥medium finding, in any category (security/Bandit, error-prone, unused code, style, complexity), is a hard merge blocker equal to a failing unit test. Portable across Codex, Claude, Grok CLI, Gemini, Copilot, and Grok Bot; no host-only memory exception.

### Iron rule

1. Static-analysis `ACTION_REQUIRED` (≥medium, any category) ≡ unit red. Do not wait for other jobs to finish before acting.
2. Never arm auto-merge (`gh pr merge --auto`), and never merge while static analysis is `ACTION_REQUIRED` ([delivery cycle](delivery-cycle.md)).
3. Triage from the check-run annotations (pattern id + file:line), not from a full log: `gh api repos/<owner>/<repo>/check-runs/<id>/annotations`.
4. Fix the code. Do not weaken the analyzer, delete findings, or admin-merge.
5. Status and RAG: report `red` / `Blocked` with the pattern id; never bury it under "pending checks". The `watch_pr_checks.py --digest` field `static_analysis_action_required` carries it ([CI status economy](execution-workflows.md#ci-status-economy)).

### Categories

- Complexity / NPath: keep the [Complexity checklist](complexity-gate.md) (kind-family helpers, rule tables).
- Security / Bandit B607 and friends: local preflight in [tip-churn preflight](execution-workflows.md#tip-churn-preflight-batch-micro-fixes).
- Python complexity, empty `except`, needless lambda, placeholder-free f-string: caught before push by `scripts/ci/code_quality_preflight.py` (wired into the overlay pre-push hook; bots run it themselves).
- NPath over 200 (PMD `NPathComplexity`): the same preflight flags changed JVM-source methods with `scripts/ci/java_npath.py`, a stdlib estimate that matches PMD 7. A method already over the gate is flagged only when its NPath grows.
- Everything else ≥medium: same urgency; fix in the tip already in flight.

### Boundaries

- This gate owns babysit and merge behavior only; it does not change org-level analyzer config. `scripts/agents/watch_pr_checks.py` already classifies `ACTION_REQUIRED` as RED; agent behavior matches it.

## Test environment doctor

Read-only probe of the local test host. It checks binaries, versions, env vars, browser caches, and optional loopback `/status` URLs. It does not install packages, pull images, download SDKs, or boot emulators or simulators.

### Run

`python3 .chaos-engine/scripts/ci/env_doctor.py`

Add `--text` for a table. JSON is the default (`--json` is the same). `--strict web|grid|mobile-android|mobile-ios|api|all` exits 1 when a required check is `absent` or `unready`, and 0 otherwise. Report mode exits 0 even when tools are absent. Bad arguments exit 2.

Defaults: Grid `http://127.0.0.1:4444/status`, Appium `http://127.0.0.1:4723/status`. Override with `--grid-url` and `--appium-url`. A non-loopback URL is refused unless you pass `--allow-remote-status`. A Grid 404 retries `/wd/hub/status`.

JSON shape: `schemaVersion` 1, `mode` (`report` or `strict`), `platform`, `checks[]` of `id`, `state`, `evidence`, `fixNext`. Strict mode adds `profile`.

### States

| State | Meaning |
| --- | --- |
| ready | The probe met the bar |
| absent | The tool, service, or device is missing |
| unready | Present but failing (version, path mismatch, status false, boot incomplete) |
| skipped | Not applicable here (`ios-sim` off macOS) |

`node` records Appium compatibility. Appium 3 is `^20.19 || ^22.12 || >=24`. Appium 4 is `^22.22.2 || ^24.15 || >=26`. Evidence shows `class=appium4`, `class=appium3`, or `class=unsupported`. A version that meets both floors is `appium4`. `unsupported` is `unready`.

`android-sdk` is `unready` when `ANDROID_HOME` and `ANDROID_SDK_ROOT` are both set and differ.

### Profiles

| Profile | Required ids |
| --- | --- |
| web | node, playwright |
| grid | docker, grid |
| mobile-android | node, java, appium, appium-drivers, android-sdk, android-accel, android-avd, android-device |
| mobile-ios | node, appium, appium-drivers, ios-sim |
| api | python, java, mvn |
| all | every id |

`skipped` does not fail `--strict`.

### Ask before install

`fixNext` is a hint. Install tools, pull images, download SDKs or system images, or boot a device only after the owner says yes. Then run the doctor again. Grid hints name pin `4.54.0-20261123`, `shm_size: 2gb`, and arm64 `node-chromium` / `node-firefox`. Appium hints name `appium@4` or `appium@3` from the Node class.

## Mobile client automation (portable)

On-demand card for mobile UI automation against a real backend. Generalized
from field retros; **no client, host, or product names**.

### Rule

1. **Read-only vs production:** never tap final submit / pay / delete / cancel;
   never fire state-changing APIs. Assert the final control is present and
   enabled; do not activate it. Never tap in-app force-update; dismiss-only.
2. **Evidence:** compose framework results **with** attachment files; never
   tip-only merge in scratch temp. Secret-scan the composed report before
   attach; redact session tokens from screenshots/videos.
3. **Secrets:** live credentials only in gitignored property files. Never print
   tokens, passwords, keys, session IDs, or JWTs to chat, logs, or commits.
   Secret-scan every commit in the push range; never `--no-verify`.
4. **Branches / PRs:** no force-push to the default branch. Do not push or open
   a client-repo PR without the owner's explicit OK when that charter applies.
5. **Session helpers:** if renewal fails, report HTTP status + response **keys
   only** (no values).
6. **Device farm / emulator:** bound memory; install one heavy artifact at a
   time; prefer module-scoped runs.
7. **Assertions must be able to fail** — no tautologies. Upstream engine gaps
   become tracked issues with a minimal repro; do not paper over them in the
   client suite.
8. Pair with [mobile-retro harness](mobile-retro-harness.md) (green freeze,
   backend→Blocked, primary time-cap, tracked NO_PUSH, evidence pin,
   NamedBlock by gap id).

### Why

Mobile suites that mutate production or leak session material create real
incidents. Tip-only results merges lose attachments; unscanned HTML embeds keys.

### Check

Doctor/secret-guard pass before push. Dry-run: final submit control asserted
but not clicked. Green run freezes results; mismatched build pin rejects
evidence. Attachment-count check on composed HTML.

### Follow-up

`mobile_retro.py`, `scripts/ci/no_push_guard.py`, delete-check before cleanup.

description: Use when a Windows host starts a mobile or Android emulator session with Appium. Bound every prerequisite check, fail loud on Linux-only tools, and set MSYS2 path conversion per command.

## Windows mobile start

Use this recipe for an Android emulator plus Appium on Windows. The same
session on Linux can use the host tools directly. A missing prerequisite is a
one-line failure, not a skip and not a hang.

### Bounded prerequisite checks

Run each check with its own timeout. Do not poll forever.

```bash
adb devices -l
# timeout 15s; a missing or unauthorized device stops the session
```

```bash
curl --max-time 10 -fsS http://127.0.0.1:4723/status
# timeout 10s; Appium must already be listening
```

```bash
java -version
mvn -version
gradle -version
# each invocation is one shot; a missing tool prints its own error and stops
```

A wrapper that waits uses a deadline, for example
`tool.py job wait <name> --timeout 60`, or a counted loop that exits when the
deadline passes. See [durable jobs](durable-jobs.md).

### Fail loud on Linux-only tools

`getent`, `pgrep`, and `systemd-run` are Linux tools. On Windows and macOS
they must fail with one line and a non-zero status. They must not be skipped,
and they must not be treated as "no memory cap" or "no process".

```bash
case "$(uname -s)" in
  Linux) ;;
  *) echo "unsupported OS for getent/pgrep/systemd-run: $(uname -s)" >&2; exit 1 ;;
esac
```

A memory cap that cannot be applied is a failed start. Do not continue
without it.

### Git Bash path conversion

Set `MSYS2_ARG_CONV_EXCL` on the one command that must keep a Unix path.
Never export it for the whole shell. `MSYS2_ARG_CONV_EXCL="*"` breaks Maven's
launcher.

```bash
MSYS2_ARG_CONV_EXCL="--base-path" appium --base-path /
```

Other commands in the same script keep the default conversion.

## Test plan

Scope, in, out, and one mapping for every acceptance criterion.

### Risk register

Likelihood and impact are integers from 1 to 5. Level is likelihood times impact. A high impact (4 or 5) with no test is an owner decision, not a silent skip (`sdlc_flows.risk_register_gate`).

| Risk | Likelihood | Impact | Level | Minimum techniques | Test |
| --- | --- | --- | --- | --- | --- |
| | | | | | |

### Quality checklist

Mark each characteristic in or out. Names only. Do not quote a standard.

25010: functional suitability; performance efficiency; compatibility; interaction capability; reliability; security; maintainability; flexibility; safety.

25059 (AI system, when the subject is a model): functional correctness; robustness under input shift; controllability of the output; transparency of the decision.

### Requirement matrix

Embed the table from `sdlc_flows.traceability_matrix` (requirement, check, result).

### Techniques

Name the technique and the partition or boundary on each input-bearing check. See [test-design](test-design.md).

## Completion report

What was tested, what ran, and what remains open. Do not write a pass for a check that did not run.

### Requirement matrix

Embed the table from `sdlc_flows.traceability_matrix`.

| Requirement | Check | Result |
| --- | --- | --- |
| | | |

### Not measured

State what was not run. A fixture scorecard is not a live campaign.

## Incident report

One defect. Observed, expected, and the evidence. The cause stays a hypothesis until a file and a SHA permalink or a reproduction confirm it.

### Record

| Field | Value |
| --- | --- |
| Observed | |
| Expected | |
| Evidence | |
| Cause | hypothesis, or `confirmed: <link>` |
| Impact | |

### Follow-up

The preventive check id, once one exists. A repeated defect type cannot start the next item without it (`task_ledger.defect_ratchet`).

## LSP-lite host proof

Date: 2026-11-28.

No host proved that PostToolUse stdout reaches the model. The host parity matrix
lists PostToolUse tool-output replacement as not proven for Claude Code, Codex,
Grok, Gemini, Copilot, OpenCode, Cursor, Antigravity, Grok Bot, and OpenBot.
This change did not run those hosts.

Hosts where delivery is not proved are unsupported, not pass. The post-edit
syntax advisory stays off. No hook was changed to emit it. There is no
environment switch that turns it on, because the check is not installed.

A later change may enable it only for a host with a recorded run showing the
advisory text in the next model turn. Until then the feature stays off.

## State files a gate reads (#367)

One row per `.chaos-engine-state` file a gate reads when it allows or denies.
The reader is `hooks/delegation_gate.py`, `hooks/guard.py`, or a module that
guard loads for that decision (`hooks/retrieve_justification.py`,
`runtime/owner_gate.py`, `runtime/phase_ledger.py`).

Agent-writable means a host Write or Edit tool can change the file. These
paths are project state, not a sealed store.

A **counter gate** is a gating file whose integer count decides allow or
deny. `tests/scripts/test_state_file_audit_367.py` calls the shipped review
gate for each counter-gate row: invalid JSON, valid JSON plus an unknown
field, and a lowered count. A missing `review-rounds.json` is zero rounds
until a round is recorded. If `review-rounds.jsonl` already has rounds, a
missing counter file does not pass.

| Path | Written by | Agent-writable via Write/Edit | Corrupt or foreign content |
| --- | --- | --- | --- |
| `.chaos-engine-state/delegation-receipt.json` | harness code (`delegation_gate.py record`) | yes | Missing, invalid JSON, or a non-object: `writer_block` denies and tells the caller to record a receipt. Extra keys are ignored when the required fields validate. There is no counter. |
| `.chaos-engine-state/delegation-outcomes.jsonl` | harness code (`delegation_gate.py outcome`) | yes | A bad line is skipped by `load_outcome_rows`. This file does not allow or deny a tool. There is no counter. |
| `.chaos-engine-state/review-rounds.json` | harness code (`record_review_round`) | yes | Counter gate. Invalid JSON or a payload without an integer `subjects` map: `check_review_chain` denies, names this file, and says to restore counts from `review-rounds.jsonl`. An unknown field is kept and the subject counts still apply. A count lower than the append-only log denies. A missing file with an empty log is zero rounds. |
| `.chaos-engine-state/review-rounds.jsonl` | harness code (`record_review_round`, append-only) | yes | Counter gate cross-check. One JSON object per recorded round (`subject`). A corrupt or foreign line: `check_review_chain` denies and names this file. An unknown field on a line still counts. Deleting lines does not lower the effective count while the JSON counter is still at least as high. |
| `.chaos-engine-state/learning-session/<session>.completion.json` | harness code (learning-session finalize) | yes | Invalid JSON is skipped. The file is not treated as a completed learning session. A missing file is not completion. |
| `.chaos-engine-state/out-of-scope-pull-requests.json` | harness code (owner prompt on `guard.py`) | yes | Invalid JSON, a non-object, or a missing `pullRequests` list: `out_of_scope_pull_request` is false, so the stop gate does not skip that pull request. Extra keys are ignored. There is no counter. |
| `.chaos-engine-state/open-pull-request.json` | harness code (`remember_open_pull_request`) | yes | Invalid JSON or a non-object: `_open_pull_request_reason` denies Stop, names this file, and says to remove the corrupt file so the harness can write a fresh one. A missing file does not demand a babysit. Extra keys are ignored when `active`, `state`, and `pullRequest` are valid. There is no counter. |
| `.chaos-engine-state/owner-gate.json` | harness code (`apply_owner_gate`) | yes | Invalid JSON: the recorded blocker is empty. A later matching owner artifact can still end the goal. Extra keys are ignored. There is no counter. |
| `.chaos-engine-state/retrieve-justification.json` | harness code (retrieve ledger) | yes | Invalid JSON or a non-object: `session_retrieve_gap` denies Stop, names this file, and says to remove the corrupt file so the harness can write a fresh one. A missing file leaves no session debt. Extra keys are ignored. There is no review counter. |
| `.chaos-engine-state/research-receipt.md` | both (agent writes the receipt; `receipt_shim` can write the sink) | yes | Unreadable or missing: the impact-edit gate does not treat the receipt as cover. This file is markdown, not a JSON counter. |
| `.chaos-engine-state/phase-ledger.json` | harness code (`phase_ledger.py`) | yes | Invalid JSON or a non-object: `_research_before_mutation_reason` denies the mutation, names this file, and says to remove the corrupt file so the harness can write a fresh one. A missing file leaves `session_triage` unset. Extra keys are ignored. A shorter `phases` list is accepted. There is no counter. |

## Client-name scrub (public repos)

Public remotes must not carry a client or engagement code name in branch
names, commit messages, PR bodies, or **added lines of a PR diff**. Load
markers from a **local** denylist only — never commit the real tokens.

### Configure

- Env: `CHAOS_ENGINE_CLIENT_NAME_DENYLIST=token1,token2`
- Or untracked file: `.chaos-engine-state/client-name-denylist.txt` (one token
  per line; `#` comments allowed). The state directory is gitignored.

When the denylist is empty / unset, the gate is a no-op. When it is set, the
gate **fails closed** on a match.

### Surfaces

1. Current branch name
2. Commit subjects/bodies since merge-base with the remote default branch
3. Open PR body for the current head (when `gh` can see one)
4. Added lines of `merge-base...HEAD` (unified diff `+` lines only; removals
   are ignored so scrub PRs that delete a marker are not blocked by `-` lines)

Library: [`client_name_scrub.py`](../runtime/client_name_scrub.py). Overlay pre-push
calls it on live pushes. Tests inject a **synthetic** placeholder via env; they
must not embed real client markers.

### Related

Mobile-retro harness helpers: [mobile-retro-harness.md](mobile-retro-harness.md).
