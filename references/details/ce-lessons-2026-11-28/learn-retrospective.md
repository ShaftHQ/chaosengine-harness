# Lessons from the 2026-11-28 delivery

Merge: https://github.com/ShaftHQ/chaosengine-harness/pull/329 at `f9ab63566490780fc99e7e37b21362bab88272b3`. The six parent issues and the delivered children closed with that merge. Issue #306 stayed open. This note was written after that SHA existed. It does not restate the delegation ladder.

## What happened

One pull request carried the docs registries, visual plans, eval suite, state bundle, conformance matrix, and the delegation classify rule. Two fresh-context reviews failed, each on one class. The first class was a reviewer title or a trailing noun being treated as a mutation order. The second class was a bare imperative (`Fix.`, `help me edit.`, `I want you to edit.`, `help me edit, the file`) skipping the receipt because the title already contained the words adversarial review. Each class closed with a shipped test before the merge. A separate trim to hold the always-loaded measurement at 20002 bytes deleted sentences the delegation tests still required. Those sentences were restored by shortening other router prose, and the measurement stayed 20002.

## Why

Both failures were single-loop patches of a governing variable that stayed implicit. The byte trim treated "make the card smaller" as the goal and treated pinned sentences as filler. The classifier treated "a title is not an instruction" so broadly that an imperative in the prompt stopped counting once the title looked like a review. The reviews supplied the outside signal. A self-score would have been the wrong judge.

## Governing assumption

Pinned sentences are decisions, and a review title does not cancel an imperative in the prompt. The next retrospective names its governing assumption in one sentence before continue, stop, and start.

## Continue

- Keep the review chain at two. The second failed review ends the chain. The next edit closes that class and a test proves it.
- Keep the lesson in this repository, short, and tied to a shipped test. Do not update model weights from a retrospective.
- After the delivery commit is on `origin/main`, clean the checkout that the next session will use, pull `origin/main`, then `python3 .chaos-engine/tool.py stores refresh --if-stale`.

## Stop

- Do not delete a sentence the tests still require in order to hold a byte measurement.
- Do not let a review title alone classify a prompt. An imperative in the prompt still demands a receipt.
- Do not add a self-evolve skill, a weight update, or another copy of the delegation ladder from a retrospective.
- Do not trust a judge the same session wrote for itself. Reflexion's MBPP run scored below its baseline when self-written tests passed on wrong solutions.

## Start

- Name the governing assumption in one sentence before the action list. This note is that start. No further harness edit follows from it.

## Next

Nothing further to change in the harness. The assumption above is the record.

## Adopted

- Argyris and Schön, as summarized by Umbrex: single-loop learning changes the action and leaves the governing variables in place. Double-loop learning names those variables (beliefs, norms, policies) and only then changes the action. A retrospective that only lists patches repeats the failure. Source: https://umbrex.com/resources/frameworks/organization-frameworks/argyris-single-and-double-loop-learning-model/
- Shinn et al., Reflexion (arXiv:2303.11366): reinforce a language agent with a short verbal note in an episodic buffer, not by updating weights. The note is useful when an external signal scores the attempt. Source: https://arxiv.org/abs/2303.11366
- Safeguard, 23 October 2026 survey of Reflexion, Self-Refine, Voyager, and MemGPT: the persistent layer is text or code under version control, with provenance and rollback. Self-written tests lied on MBPP (16.3% false positives) and the loop scored below its baseline. Intrinsic self-correction without an outside signal is weak (Huang et al., ICLR 2024, as cited there). Source: https://safeguard.sh/resources/blog/self-improving-ai-agents-explained-reflection-skill-libraries-and-memory

## Rejected

- A new skill that rewrites the harness from the retrospective. The survey's skill layer is executable and unreviewed by default. This repository already has a lesson path.
- An uncapped reflect-and-retry loop. The same survey says the loop must be capped. This harness already caps the review chain at two and PDCA at three.
- A weight update or another local-model download. Reflexion's gain did not require one, and this machine is not a place to run that experiment.
- Restating the delegation rule inside this note. The rule already shipped on `f9ab635`.
- Closing issue #306. Sticky comments stay off.
