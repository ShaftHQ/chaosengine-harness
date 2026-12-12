# Stage gates: shift-left, Swiss-cheese testing for every kind of work

Status: enforced for declared workflows by `scripts/ci/check_stage_gates.py` (CI step "Stage gates", offline pre-push check of the same name). Owner request: tests move left, layers run throughout the workflow, and the final check is the last layer, never the only one.

## Why

- Shift left: a defect found at the stage that made it is cheap to fix; the same defect found at the end costs a re-run of everything after it ([Microsoft: shift left to make testing fast and reliable](https://learn.microsoft.com/en-us/devops/develop/shift-left-make-testing-fast-reliable)).
- Swiss cheese: every check has holes. Independent layers catch different failure types, so a defect only escapes when holes line up in all of them (James Reason, "Human error: models and management", BMJ 2000;320:768; page returned 403 to the fetch, not re-read this session).
- Pyramid and trophy: many fast checks near the code, few slow whole-system checks ([Fowler, Test Pyramid](https://martinfowler.com/bliki/TestPyramid.html); [Fowler, The Practical Test Pyramid](https://martinfowler.com/articles/practical-test-pyramid.html); [Dodds, Testing Trophy](https://kentcdodds.com/blog/the-testing-trophy-and-testing-classifications); [Google Testing Blog, end-to-end tests](https://testing.googleblog.com/2015/04/just-say-no-to-more-end-to-end-tests.html)).
- Fail fast and stop the line: the first broken stage halts the run with a fix hint ([Fowler/Shore, Fail Fast](https://martinfowler.com/ieeeSoftware/failFast.pdf); [Lean, jidoka](https://www.lean.org/lexicon-terms/jidoka/)).
- Media pipelines apply the same idea: probe the ingest file, check a loudness measurement against [EBU R128](https://tech.ebu.ch/docs/r/r128.pdf), render a short preview before the full render, and track per-stage metrics. Netflix describes per-stage quality metrics for video (VMAF; page returned 403 to the fetch, not re-read this session).

## The contract

A workflow is a JSON file named `<workflow>.stage-gates.json`, schema `chaos-engine/stage-gates/v1`. Examples: `harness/references/stage-gates/`.

| Field | Meaning |
| --- | --- |
| `workflow`, `work_type` | Name; one of code, media, docs, web, data, other |
| `risks[]` | `id`, `title`, `severity` (blocker, major, minor): what can go wrong |
| `stages[]` | In run order: `id`, `cost` (cheap, medium, expensive), `gates[]` |
| gate | `id`, `layer`, `cost_s`, `check`, `covers[]` (risk ids), `fix_hint`, optional `when: "before"` |
| `check` | `{"command": "argv string, no shell"}` or `{"manual": {"how", "evidence"}}` |
| `final_gate.gates[]` | The whole-artifact acceptance. Layer `final`. Stays last |
| `exempt` | A cheap stage may skip gates with a reason of 20+ characters |

### Layers (independent slices)

| Layer | Checks | Code | Media | Docs | Web | Data |
| --- | --- | --- | --- | --- | --- | --- |
| input | the inputs, before expensive work | secret scan, clean tree | ffprobe the take | source list present | env and URL reachable | schema and row count |
| static | the artifact without running it | syntax, lint | licence log, plan schema | link and lint check | HTML and a11y lint | type and null rules |
| unit | one stage's output, deterministic | unit test | cut-boundary test | snippet runs | component test | transform test |
| smoke | a tiny or preview run of the expensive step | targeted suite | 24-frame matte, 5 s preview | build one page | one page on staging | 1% sample run |
| metric | a measured quality number against a limit | coverage | flicker, loudness | readability | Lighthouse | drift, duplicates |
| review | a human or adversarial reviewer | PR review | listen to joints | editor read | design review | analyst sign-off |
| final | the whole finished artifact | full suite | QA pack | full docs build | full e2e | full reconcile |

## What the check enforces

Findings from `harness/runtime/stage_gates.py validate`:

| Code | Rule |
| --- | --- |
| SG001 | Declaration shape: schema, work type, risks, stages, ids |
| SG002 | Every stage has a gate (a cheap stage may exempt itself with a reason) |
| SG003 | The final gate is declared |
| SG004 | An expensive stage has an input, static, unit or smoke gate before it runs |
| SG005 | Every gate has a fix hint (10+ characters) |
| SG006 | Every gate has `cost_s`; a non-final, non-review gate stays at or under 300 s |
| SG007 | Every risk is covered by at least one gate |
| SG008 | A blocker risk is covered by two or more independent layers |
| SG009 | A blocker or major risk has a gate before the final stage |
| SG010 | Layer, covers and final-layer references are valid |
| SG011 | Ids are unique |
| SG013 | A gate names a command, or a manual check with how and evidence |

`stage_gates.py validate FILE --coverage` prints the coverage map (risk, layers, stages, earliest catch, one-layer flag) and the shift-left ratio (gate coverings before the final stage). `run FILE` executes the gates in order, stops at the first failure with the stage, gate and fix hint, pauses at a manual gate until `--ack GATE`, and writes a JSON log under `.chaos-engine-state/logs/`. Exit codes: 0 pass, 1 invalid, 2 gate failed, 3 waiting for a manual gate.

`stage_gates.py audit-qa SKILLS_DIR` reads a tree of per-skill `qa.yaml` files (video-producer layout) and lists stages with no items, no mechanical item, or one layer, plus skills whose items all sit in late stages. An item may carry an optional `layer`; without it the audit infers one (manual is review, render, qa and deliver stages are final, the rest unit).

## How to adopt

1. List the risks of the workflow, with severity.
2. List the stages in run order and mark each cheap, medium or expensive.
3. For each stage add the cheapest gate that catches a risk that stage can introduce. Put a `before` gate (a probe or a small sample) in front of every expensive stage.
4. Keep the final gate. Make sure each blocker risk is also caught by an earlier layer of a different kind.
5. Save `<workflow>.stage-gates.json`, run `validate --coverage`, and read the one-layer column.
6. Wire each gate's command to the real script. A gate that cannot be automated is a manual gate with named evidence.

## Rollout

1. This change: contract, validator, runner, CI step and offline pre-push check, two examples (the harness's own delivery, and a media Short).
2. Adopters declare their workflows. video-producer first; its plan is in its repo under `docs/skill-map/SHIFT_LEFT.md`.
3. Later (not in this change): refuse a done claim when a workflow in scope has no valid declaration, and add a `tool.py` entry for `stage-gates run`.

## Limits

The check proves a declaration is well formed and that layers overlap on every risk. It does not prove the commands in it are good tests. Coverage is only as honest as the `covers` lists; the adversarial review checks them.
