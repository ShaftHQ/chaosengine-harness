# Bigger picture first

First step of every new request. Do it before retrieve, discovery, implementation, or a patch.

## Expert requirement refinement & complexity routing

1. Treat every incoming user prompt as initially vague requirements.
2. Rephrase the request as a domain expert in that area would: goal, boundaries, constraints, edge cases, and acceptance criteria.
3. Route by task complexity ([complexity gate](complexity-gate.md) and the skill triage table). A small, bounded, reversible task goes straight to implementation and proof. A larger, multi-module, architectural, or public-contract task gets a detailed specification and plan before implementation.

## Name three things

1. The goal.
2. The larger context: architecture, prior agreements, related work, and what the comment or ticket means in that context.
3. What a narrow or local hotfix would miss.

Then choose an approach that fits that context.

## Short form

When the diff is one file and deleting it undoes the change, one line is enough: the goal, the context, and why a local patch is enough. Uncertainty means this is not the short form.

## Intake feasibility gate

Before any code, verify whether the requested acceptance state requires data or state the test account cannot produce without a state-changing write, or that mocks cannot reach on the target platform. When unsure, run a short read-only consultant check ([consult-first.md](consult-first.md)).

If the acceptance state is unreachable, surface it before any code and offer three options:

1. Implement what is reachable and mark the rest `In progress` with a documented skip.
2. Run a time-boxed spike.
3. Request a suitable test account.

Do not force green with an inferred or skipped assertion.

## Do not skip

A review comment, a CI failure, or wording like "just hotfix it" does not skip this step. A learning request is an initial wish ([learn from external harnesses](../skills/learn-from-external-harnesses/SKILL.md)).

This step is earlier and broader than think-first. Think-first stays required for live or external work. It is also earlier than repeat-failure PDCA, which starts after two failed attempts.

## Enforcement

Same class as the iron laws: skill judgment. Do not add a PreToolUse deny hook. Do not require `CHAOS_ENGINE_ENFORCE_RESEARCH_RECEIPT` on every request. Do not add a worker-brief field.

## Why

Push, pull-request, and CI gates run after a local edit. Repeat-failure PDCA runs after two failures. A comment can still become a line-by-line patch that misses the agreement. The case that set this rule: a request to call `configureLogger()` so FINE logs stay visible without `RemoteWebDriver` was implemented by calling it before every log line, instead of the agreement that diagnostics stay at FINE and `configureLogger()` runs at entry points (SeleniumHQ/selenium#18254).
