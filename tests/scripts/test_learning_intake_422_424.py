"""Issues 422, 423, and 424: the shipped sentences are the contract."""

from __future__ import annotations

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LEARN = ROOT / "skills" / "learn-from-external-harnesses" / "SKILL.md"
BIGGER = ROOT / "references" / "bigger-picture-first.md"
FIREWALL = ROOT / "references" / "context-firewall.md"
DELEGATION = ROOT / "references" / "delegation.md"
SELF = ROOT / "skills" / "self-improve" / "SKILL.md"
PROCEDURE = ROOT / "skills" / "self-improve" / "references" / "session-procedure.md"

INTAKE = (
    "A learning request is an initial wish and does not promise a lessons spec.",
    "Every candidate idea has one existing verdict (`already-have` / `improve-existing` / `new` / `reject`).",
    "`already-have` and `reject` never become a ticket or a REQ.",
    "If none survive as `improve-existing` or `new`, the result is a short disposition and no lessons spec and no new issue.",
    'A later "just spec it" does not waive that unless the owner names a use case that changes a verdict.',
    "The same rules cover a link, repo, doc, post, video, owner correction, retro, or failure.",
    "external repository, skill set, or agent harness",
    "#417",
    "#418",
    "Each REQ carries `use-case:` naming an incident, a current job, or an owner ask.",
    "| Date (Africa/Cairo) | Decided by | Delegated by | Decision |",
    "| Idea | Verdict | Evidence | Proposed local change | Effort / priority |",
)

CLAIM = (
    "A factual claim from another agent is not relayed as fact until this agent has checked one primary artifact this turn (command output, file, issue, URL, or receipt).",
    'A worker "done" is such a claim.',
    "A report that states the claim as fact without naming the artifact checked fails.",
    "A feeling or a recommendation is not a factual claim.",
    "If the artifact cannot be opened, the report labels the claim unverified and does not present it as fact.",
    'A report of "done, the test passed" with no artifact is not relayed as fact.',
    "The same report that names the command output opened this turn is fact.",
)

GENERALIZE = (
    "An owner correction, retro, failure, or reflection is abstracted and generalized to every similar learning case, deduped against `main` and open and closed issues, and filed only when something new remains.",
    'Otherwise nothing is filed, and "Nothing actionable" includes that case.',
    "Abstract it (strip host, source, and case-only tokens) and generalize it so it applies to every similar learning case",
    "compared with `main` and with open and closed issues",
    "If after abstraction, generalization, and dedupe nothing new remains, write no spec and say so.",
    "A surviving rule is filed under the #417 gate.",
    "/workspace/research/generalized-learning-rules-spec-2026-11-29.md",
)


class LearningIntake422424Test(unittest.TestCase):
    def test_learn_skill_states_the_intake_contract(self) -> None:
        text = LEARN.read_text(encoding="utf-8")
        for sentence in INTAKE:
            self.assertIn(sentence, text, sentence)
        self.assertLess(len(text.splitlines()), 150)

    def test_bigger_picture_has_one_pointer_line(self) -> None:
        text = BIGGER.read_text(encoding="utf-8")
        needle = "A learning request is an initial wish ([learn from external harnesses](../skills/learn-from-external-harnesses/SKILL.md))."
        self.assertEqual(1, text.count(needle))
        self.assertNotIn("does not promise a lessons spec", text)

    def test_claim_check_lives_on_the_return_contract(self) -> None:
        text = FIREWALL.read_text(encoding="utf-8")
        for sentence in CLAIM:
            self.assertIn(sentence, text, sentence)
        delegation = DELEGATION.read_text(encoding="utf-8")
        self.assertNotIn(CLAIM[0], delegation)

    def test_self_improve_generalizes_or_files_nothing(self) -> None:
        for path in (SELF, PROCEDURE):
            text = path.read_text(encoding="utf-8")
            for sentence in GENERALIZE:
                self.assertIn(sentence, text, f"{path.name}: {sentence}")
        procedure = PROCEDURE.read_text(encoding="utf-8")
        self.assertIn("full detailed markdown lessons file", procedure)
        self.assertIn("6b.", procedure)


if __name__ == "__main__":
    unittest.main()
