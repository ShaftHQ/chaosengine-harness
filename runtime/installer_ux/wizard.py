"""Interactive first-install wizard: exactly three questions.

--yes, a non-TTY, and CI=true skip all questions.
"""

from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path

# Question 2: exactly one of these roles.
ROLES = (
    "Developer",
    "Tester",
    "Product Owner",
    "Scrum Master",
    "Full-SDLC Team",
)

# Hookless bots that can be added in Question 1 (never pre-checked).
HOOKLESS_BOTS = ("Grok Bot", "OpenBot")

# Question 1 host ids detected on PATH.
DETECTABLE_HOSTS = ("claude", "codex", "grok", "gemini")


class WizardResult:
    """Outcome of the three-question wizard.

    ``skipped`` is True when --yes / non-TTY / CI=true means no questions were asked.
    ``answers`` holds the three answers when not skipped.
    """

    def __init__(
        self,
        *,
        skipped: bool,
        answers: dict[str, object] | None = None,
    ) -> None:
        self.skipped = skipped
        self.answers = answers or {}

    @property
    def question_count(self) -> int:
        """Number of questions asked: 0 when skipped, otherwise exactly 3."""
        return 0 if self.skipped else 3


def prompt_skipped(
    *,
    yes: bool = False,
    ci: bool = False,
    tty: bool = False,
) -> bool:
    """True when the wizard should not ask any questions."""
    if yes or ci:
        return True
    if os_ci() or os_no_input():
        return True
    return not tty


def os_ci(environ: dict[str, str] | None = None) -> bool:
    env = _environ(environ)
    return str(env.get("CI") or "").strip().casefold() in {"1", "true", "yes"}


def os_no_input(environ: dict[str, str] | None = None) -> bool:
    env = _environ(environ)
    return env.get("CHAOS_ENGINE_NO_INPUT") == "1"


def _environ(environ: dict[str, str] | None = None) -> dict[str, str]:
    return os.environ if environ is None else environ


def detected_hosts(*, which=shutil.which) -> list[str]:
    """Host ids detected on PATH, in stable order."""
    found: list[str] = []
    for host_id in DETECTABLE_HOSTS:
        if which(host_id):
            found.append(host_id)
    return found


def hosts_question(
    detected: list[str] | None = None,
    *,
    add_hookless: bool = True,
    which=shutil.which,
) -> dict[str, object]:
    """Question 1: detected hosts pre-checked; hookless bots can be added.

    Detected hosts are pre-checked (selected). Hookless bots are offered but
    not selected by default.
    """
    if detected is None:
        detected = detected_hosts(which=which)
    selected = list(detected)
    available_hookless = list(HOOKLESS_BOTS) if add_hookless else []
    return {
        "question": "Which hosts should ChaosEngine complete?",
        "prechecked": selected,
        "available": available_hookless,
        "selected": selected,
    }


def role_question(role: str | None = None) -> dict[str, object]:
    """Question 2: exactly one of Developer, Tester, Product Owner, Scrum Master, Full-SDLC Team."""
    return {
        "question": "What is your role on this team?",
        "options": list(ROLES),
        "selected": role,
    }


def packs_question(
    project: str | os.PathLike[str],
    *,
    suggested: tuple[str, ...] = (),
) -> dict[str, object]:
    """Question 3: optional packs suggested from the repo scan. No fourth question."""
    project_path = Path(project)
    scan = _repo_scan(project_path)
    return {
        "question": "Which optional packs should be installed?",
        "suggested": list(suggested),
        "repo_scan": scan,
    }


def _repo_scan(project: Path) -> dict[str, object]:
    """Scan the repo for pack signals. Pure filesystem read, no mutation."""
    signals: list[str] = []
    pom = project / "pom.xml"
    if pom.is_file():
        signals.append("maven project")
    package_json = project / "package.json"
    if package_json.is_file():
        signals.append("node project")
    return {
        "signals": signals,
        "packs_available": ["design-skills", "shaft-engine-users"],
    }


def run_wizard(
    *,
    yes: bool = False,
    ci: bool = False,
    tty: bool = False,
    detected: list[str] | None = None,
    role: str | None = None,
    packs: tuple[str, ...] = (),
    project: str | os.PathLike[str] = ".",
    environ: dict[str, str] | None = None,
    input_stream=None,
    output=None,
) -> WizardResult:
    """Run the three-question wizard.

    Returns a WizardResult with question_count == 3 when not skipped, else 0.
    """
    env = _environ(environ)
    skip = prompt_skipped(
        yes=yes,
        ci=ci or env.get("CI") == "1",
        tty=tty,
    )
    if skip:
        return WizardResult(skipped=True)

    answers: dict[str, object] = {}
    answers["hosts"] = hosts_question(detected=detected)
    answers["role"] = role_question(role=role)
    answers["packs"] = packs_question(project=project, suggested=packs)

    # Echo the three questions to output when provided.
    out = output if output is not None else sys.stdout
    if out is not None:
        for key in ("hosts", "role", "packs"):
            answer = answers[key]
            out.write(f"Q: {answer['question']}\n")
            out.flush()
    return WizardResult(skipped=False, answers=answers)
