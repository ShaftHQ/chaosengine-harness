#!/usr/bin/env python3
"""Deterministic architect intake. No LLM and no network.

A vague build or refactor prompt is scored from the prompt alone. A score at
or above BIG_OR_VAGUE marks the session. A later process denies Write, Edit,
and MultiEdit until a ce-plan/v1 plan for that session is approved.
"""

from __future__ import annotations

import json
import re

class _LazyPattern:
    """Compile this pattern on first use so other rule groups stay unbuilt."""

    __slots__ = ("_pattern", "_flags", "_compiled")

    def __init__(self, pattern, flags=0):
        self._pattern = pattern
        self._flags = flags
        self._compiled = None

    def _get(self):
        compiled = self._compiled
        if compiled is None:
            compiled = re.compile(self._pattern, self._flags)
            self._compiled = compiled
        return compiled

    def __getattr__(self, name):
        return getattr(self._get(), name)


from pathlib import Path

DIRECTIVE = (
    "Architect intake: Rephrase → Respec → Replan → Confirm. "
    "Load codebase-onboarding, architect, and product-discovery before edits. "
    "This session is intake-required until an approved ce-plan/v1 plan."
)
DENY = (
    "Architect intake: Rephrase → Respec → Replan → Confirm. "
    "Load codebase-onboarding, architect, and product-discovery before edits. "
    "Write is denied until a ce-plan/v1 plan for this session has approval.state approved."
)
BIG_OR_VAGUE = 5
_BYPASS = ("skip plan", "just patch", "--fast-track")
_BROAD_VERB = _LazyPattern(
    r"\b(?:design|architect|build|rewrite|migrate|overhaul|integrate|"
    r"redesign|refactor|improve|optimize)(?:s|d|es|ed|ing)?\b",
    re.IGNORECASE,
)
_NARROW = _LazyPattern(
    r"\bfix typo\b|\btypo\b|\brename\b|\bbump version\b", re.IGNORECASE
)
_DOMAIN = _LazyPattern(
    r"\b(?:auth|billing|database|schema|api|security|cli|installer|ci|multi-host|os)\b",
    re.IGNORECASE,
)
_FILE_PATH = _LazyPattern(
    r"[\w./-]+\.(?:py|pyi|md|json|jsonc|toml|ya?ml|txt|cfg|ini|conf|rst|sh|bash|"
    r"zsh|js|jsx|ts|tsx|mjs|cjs|go|rs|java|kt|rb|php|c|h|cc|cpp|hpp|cs|swift|"
    r"html?|css|scss|sql|bat|ps1|vue|svelte|lock|env)\b",
    re.IGNORECASE,
)
_PATH_LINE = _LazyPattern(r"\b[\w./-]+:\d+\b")
_SYMBOL = _LazyPattern(
    r"`[^`]+`|\b\w+\(\)|\b\w*[a-z]\w*_[a-z0-9]+\b|\b[a-z]+[A-Z][A-Za-z0-9]*\b"
)
_MEASURABLE = _LazyPattern(
    r"\b(?:test|tests|pytest|unittest|spec|acceptance|returncode|exit\s*code|"
    r"exits?|pass(?:es|ed|ing)?|fail(?:s|ed|ing)?|green|deliverable|"
    r"definition of done|done when)\b"
    r"|\b\d+(?:\.\d+)?\s*(?:ms|milliseconds?|s|secs?|seconds?|minutes?|mins?|"
    r"hours?|%|percent|x|kb|mb|gb|tb|rps|qps|fps|req/s|requests?)\b",
    re.IGNORECASE,
)
_SPEC_REF = _LazyPattern(
    r"\b(?:issue|spec|specification|adr|rfc)\s*#?\s*\d+"
    r"|\b(?:issue|spec|specification|adr|rfc)\b[^.\n]{0,40}\b(?:approved|reference|ref)\b"
    r"|\bapproved\s+(?:spec|specification|issue|adr|rfc|plan)\b"
    r"|#\d+\b",
    re.IGNORECASE,
)
_GOAL = _LazyPattern(
    r"\b(?:goal|so that|to make|deliverable|acceptance|definition of done|done when)\b",
    re.IGNORECASE,
)
_BROAD_NOUNS = frozenset(
    {
        "system",
        "systems",
        "service",
        "services",
        "module",
        "modules",
        "component",
        "components",
        "pipeline",
        "pipelines",
        "platform",
        "platforms",
        "application",
        "applications",
        "app",
        "apps",
        "feature",
        "features",
        "support",
        "adapter",
        "adapters",
        "layer",
        "layers",
        "backend",
        "frontend",
        "architecture",
        "performance",
        "codebase",
        "framework",
        "integration",
        "integrations",
        "workflow",
        "workflows",
        "process",
        "processes",
        "tool",
        "tools",
        "tooling",
        "infrastructure",
        "interface",
        "interfaces",
        "engine",
        "library",
        "libraries",
        "program",
        "software",
        "product",
        "project",
    }
)
_WRITE = frozenset({"write", "edit", "multiedit"})


def _has_broad_noun(text: str) -> bool:
    return any(
        token.casefold() in _BROAD_NOUNS
        for token in re.findall(r"[A-Za-z][A-Za-z0-9-]*", text)
    )


def score(prompt: str) -> int:
    """Pure weighted score for a prompt. No LLM, no network, no state."""
    text = str(prompt or "")
    folded = text.casefold()
    has_path = _FILE_PATH.search(text) is not None
    total = 0
    if _BROAD_VERB.search(text) and not has_path:
        total += 3
    if _MEASURABLE.search(text) is None:
        total += 2
    if _DOMAIN.search(text):
        total += 2
    if (
        len(re.findall(r"\S+", text)) < 25
        and _has_broad_noun(text)
        and not has_path
        and _SYMBOL.search(text) is None
    ):
        total += 2
    if _PATH_LINE.search(text) or _NARROW.search(text):
        total -= 3
    if any(token in folded for token in _BYPASS) or _SPEC_REF.search(text):
        total -= 4
    return total


def intake_required(prompt: str) -> bool:
    """True when the score is big or vague and no bypass phrase overrides it."""
    text = str(prompt or "")
    if any(token in text.casefold() for token in _BYPASS):
        return False
    return score(text) >= BIG_OR_VAGUE


def classify_tier(prompt: str) -> str:
    """Classify a prompt as TRIVIAL, SCOPED, or BIG_OR_VAGUE."""
    text = str(prompt or "")
    folded = text.casefold()
    if any(token in folded for token in _BYPASS) or _SPEC_REF.search(text):
        return "TRIVIAL"
    if intake_required(text):
        return "BIG_OR_VAGUE"
    if tier1(text):
        return "SCOPED"
    return "TRIVIAL"


def tier1(prompt: str) -> bool:
    """True for a scoped prompt naming 2-5 files and a concrete goal."""
    text = str(prompt or "")
    paths = {match.group(0).casefold() for match in _FILE_PATH.finditer(text)}
    if not 2 <= len(paths) <= 5:
        return False
    return bool(_MEASURABLE.search(text) or _GOAL.search(text) or _NARROW.search(text))


def _safe(session_id: str) -> str:
    cleaned = "".join(char for char in str(session_id) if char.isalnum() or char in "-_")[:80]
    return cleaned or "session"


def marker_path(project: Path, session_id: str) -> Path:
    return Path(project) / ".chaos-engine-state" / "architect-intake" / _safe(session_id)


def tier1_path(project: Path, session_id: str) -> Path:
    return (
        Path(project)
        / ".chaos-engine-state"
        / "architect-intake"
        / f"{_safe(session_id)}.tier1"
    )


def log_tier1(project: Path, session_id: str) -> None:
    """Append one tier1 line for the session, at most once."""
    if not str(session_id or "").strip():
        return
    path = tier1_path(project, session_id)
    if path.is_file():
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"tier1 {session_id}\n", encoding="utf-8")


def mark(project: Path, session_id: str) -> None:
    if not str(session_id or "").strip():
        return
    path = marker_path(project, session_id)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("required\n", encoding="utf-8")


def marked(project: Path, session_id: str) -> bool:
    if not str(session_id or "").strip():
        return False
    return marker_path(project, session_id).is_file()


def _plan_model():
    path = Path(__file__).resolve().parent / "plan_model.py"
    import importlib.util

    spec = importlib.util.spec_from_file_location("_ce_architect_plan_model", path)
    if spec is None or spec.loader is None:
        raise ImportError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def approved_for_session(session_id: str) -> bool:
    """True when a stored ce-plan/v1 plan for this session is approved at its revision."""
    if not str(session_id or "").strip():
        return False
    model = _plan_model()
    root = model.task_ledger.tasks_root()
    if not root.is_dir():
        return False
    for path in sorted(root.glob("*.plan.json")):
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
            plan = model.normalize(payload)
        except (OSError, UnicodeError, json.JSONDecodeError, model.PlanError, TypeError, ValueError):
            continue
        approval = plan.get("approval") or {}
        if str(approval.get("ref") or "") != session_id and plan.get("task") != session_id:
            continue
        if approval.get("state") == "approved" and not model.blocks(plan):
            return True
    return False


def write_block(tool_name: str, project: Path, session_id: str) -> str:
    kind = re.sub(r"[^a-z]", "", str(tool_name or "").casefold())
    if kind not in _WRITE:
        return ""
    if not marked(project, session_id):
        return ""
    if approved_for_session(session_id):
        return ""
    return DENY
