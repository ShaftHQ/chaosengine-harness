# State files a gate reads (#367)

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
