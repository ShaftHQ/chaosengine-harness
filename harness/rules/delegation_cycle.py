"""
Fail-closed gates for the 2026-11-06 ChaosEngine lessons cycle (#7766, #7767, #7726).

Extends the 2026-11-02 evaluators. Each evaluate_* returns
{"ok": bool, "hits": list, "error": str|None}.
"""

from __future__ import annotations

import importlib.util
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
from typing import Any


def _result(hits: list[str], error: str) -> dict[str, Any]:
    return {"ok": not hits, "hits": hits, "error": None if not hits else error}


def _load_sibling(name: str):
    path = Path(__file__).resolve().parent / f"{name}.py"
    spec = importlib.util.spec_from_file_location(f"ce_{name}_1106", path)
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot load sibling module {name!r} from {path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_SECRET = _LazyPattern(
    r"\b(?:ghp_[A-Za-z0-9]{8,}|github_pat_[A-Za-z0-9_]{8,}|AKIA[0-9A-Z]{16}|xox[baprs]-[A-Za-z0-9-]{8,})\b"
)
_PASSWORD = _LazyPattern(
    r"\b(password|token)[ \t]*(?P<op>:=|:(?!:)|=(?![=>]))[ \t]*(?=\S)",
    re.I,
)
_PLACEHOLDER_VALUE = _LazyPattern(
    r"^(?:#.*|//.*|\$\w+|<[^>]*>|changeme|placeholder|todo|\*+|x{3,}|your_token|['\"]+)$",
    re.I,
)
_QUOTE_CLOSING = _LazyPattern(r"^['\"][)\]},;:\s]*$")
_REGEX_CAPTURE = _LazyPattern(r"^\([^'\"\n]+\)[:']?$")
_BARE_NAME = _LazyPattern(r"^[A-Za-z_][\w]*$")
_JWT = _LazyPattern(r"eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}")

# Bare identifiers are code. These words are literals even with no digit.
_BARE_SECRET_WORDS = frozenset({"letmein", "supersecret"})

_TYPE_EXPR = _LazyPattern(r"^[A-Za-z_][\w.\[\], |&?]*$")
_AUTH_PREFIX = _LazyPattern(r"^(?:Bearer|Basic|token)[ \t]+", re.I)
_GHA_CONTEXT_REF = _LazyPattern(
    r"\b(?:secrets|github|steps|needs|inputs|env|vars|matrix|job|jobs|runner|strategy)\b"
    r"(?:\s*\.\s*[A-Za-z_][\w-]*|\s*\[[^\]\n]+\])+"
)
_GHA_BUILTIN_CALL = _LazyPattern(
    r"\b(?:fromJSON|toJSON|format|join|hashFiles|always|success|failure|cancelled)\s*\("
)
_GHA_FORMAT_TEMPLATE = _LazyPattern(
    r"^(?:[\s:,-]|Bearer|Basic|token|\{\d+\})+$",
    re.I,
)
_GHA_PREDICATE_BEFORE = _LazyPattern(r"\b(?:contains|startsWith|endsWith)\s*\([^()]*$")
_CAST_PREFIX = _LazyPattern(r"^\([A-Za-z_][\w.<>\[\], ]*\)[ \t]*")
_CODE_PREFIX_KW = _LazyPattern(r"^(?:new|await|return|yield|throw)[ \t]+")
_SHELL_TEMPLATE_SIMPLE = _LazyPattern(r"^\s*[.\w][\w.-]*(?:\s*\.\s*[A-Za-z_][\w-]*|\s*\[[^\]\n]+\])*\s*$")
_SHELL_TEMPLATE_DEFAULT = _LazyPattern(
    r"^\s*([A-Za-z_.][\w.-]*)\s*(?::[-=?+]|[-=?+])\s*(.*)$",
    re.S,
)
_GHA_ALLOWED_KEYWORDS = frozenset(
    {"true", "false", "null", "and", "or", "not", "in", "fromjson", "tojson", "format", "join", "hashfiles", "always", "success", "failure", "cancelled"}
)


def _extract_rhs(text: str, start: int) -> str:
    """Extract one single-line assignment/value span stopping before statement or comment breaks."""
    line_end = text.find("\n", start)
    cr_end = text.find("\r", start)
    if line_end == -1 or (cr_end != -1 and cr_end < line_end):
        line_end = cr_end
    if line_end == -1:
        line_end = len(text)
    tail = text[start:line_end]
    quote = ""
    escaped = False
    depth = 0
    stop = len(tail)
    for idx, ch in enumerate(tail):
        if quote:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == quote:
                quote = ""
            continue
        if ch in ("'", '"'):
            quote = ch
        elif ch in "([{":
            depth += 1
        elif ch in ")]}":
            if depth == 0:
                stop = idx
                break
            depth -= 1
        elif depth == 0:
            if ch == ";":
                stop = idx
                break
            if ch == "," and (
                (idx > 0 and tail[idx - 1] in ("'", '"', ")", "]", "}"))
                or idx + 1 == len(tail)
                or tail[idx + 1].isspace()
            ):
                stop = idx
                break
            if (ch == "#" or tail.startswith("//", idx)) and (idx == 0 or tail[idx - 1].isspace()):
                stop = idx
                break
    rhs = tail[:stop].rstrip()
    if rhs.endswith("`") and rhs.count("`") % 2 == 1:
        rhs = rhs[:-1].rstrip()
    return rhs


def _balanced_template_end(text: str, start: int, opener: str, closer: str) -> int | None:
    """Return index right after matching *closer* starting at *opener*, or None if unclosed."""
    if not text.startswith(opener, start):
        return None
    idx = start + len(opener)
    quote = ""
    escaped = False
    depth = 1
    while idx < len(text):
        ch = text[idx]
        if quote:
            if quote == "'" and opener == "${{" and text.startswith("''", idx):
                idx += 2
                continue
            if quote == '"' and escaped:
                escaped = False
            elif quote == '"' and ch == "\\":
                escaped = True
            elif quote == "'" and opener != "${{" and escaped:
                escaped = False
            elif quote == "'" and opener != "${{" and ch == "\\":
                escaped = True
            elif ch == quote:
                quote = ""
            idx += 1
            continue
        if ch in ("'", '"'):
            quote = ch
            idx += 1
            continue
        if opener in ("${{", "{{") and text.startswith(opener, idx):
            depth += 1
            idx += len(opener)
            continue
        if opener == "${" and text.startswith("${", idx):
            depth += 1
            idx += 2
            continue
        if opener == "${" and ch == "{":
            depth += 1
            idx += 1
            continue
        if text.startswith(closer, idx):
            depth -= 1
            idx += len(closer)
            if depth == 0:
                return idx
            continue
        if opener == "${" and ch == "}":
            depth -= 1
            idx += 1
            if depth == 0:
                return idx
            continue
        idx += 1
    return None


def _split_gha_quotes(inner: str) -> tuple[list[str], list[tuple[int, int, str]]]:
    """Separate non-quoted segments from quoted string literals inside `${{ ... }}`."""
    code_parts: list[str] = []
    quotes: list[tuple[int, int, str]] = []
    last = 0
    idx = 0
    while idx < len(inner):
        ch = inner[idx]
        if ch not in ("'", '"'):
            idx += 1
            continue
        code_parts.append(inner[last:idx])
        q_start = idx
        idx += 1
        buf: list[str] = []
        escaped = False
        closed = False
        while idx < len(inner):
            cur = inner[idx]
            if ch == "'":
                if inner.startswith("''", idx):
                    buf.append("'")
                    idx += 2
                    continue
                if cur == "'":
                    idx += 1
                    closed = True
                    break
            else:
                if escaped:
                    buf.append(cur)
                    escaped = False
                    idx += 1
                    continue
                if cur == "\\":
                    escaped = True
                    idx += 1
                    continue
                if cur == '"':
                    idx += 1
                    closed = True
                    break
            buf.append(cur)
            idx += 1
        if not closed:
            return [], [(q_start, len(inner), inner[q_start:])]
        quotes.append((q_start, idx, "".join(buf)))
        last = idx
    code_parts.append(inner[last:])
    return code_parts, quotes


def _is_safe_gha_expr(inner: str) -> bool:
    """Validate `${{ ... }}` contains a context/builtin and no bare secret literals."""
    code_parts, quotes = _split_gha_quotes(inner)
    if not code_parts and quotes:
        return False
    code_joined = " ".join(code_parts)
    if not (_GHA_CONTEXT_REF.search(code_joined) or _GHA_BUILTIN_CALL.search(code_joined)):
        return False
    for q_start, q_end, body in quotes:
        if body == "":
            continue
        before = inner[:q_start].rstrip()
        after = inner[q_end:].lstrip()
        if before.endswith(("==", "!=")) or after.startswith(("==", "!=")):
            continue
        if _GHA_PREDICATE_BEFORE.search(before):
            continue
        if _GHA_FORMAT_TEMPLATE.match(body) and re.search(r"\bformat\s*\([^()]*$", before, re.I):
            continue
        return False
    cleaned = _GHA_CONTEXT_REF.sub(" ", code_joined)
    cleaned = re.sub(r"\[[^\]]*\]", " ", cleaned)
    for token in re.findall(r"[A-Za-z0-9_]+", cleaned):
        if token.casefold() in _GHA_ALLOWED_KEYWORDS:
            continue
        if token.isdigit() or any(ch.isdigit() for ch in token) or token.casefold() in _BARE_SECRET_WORDS:
            return False
    return True


def _is_safe_template_expr(value: str) -> bool:
    """True when value (or a single quoted wrapper) is solely a safe template expression."""
    candidate = value.strip()
    if len(candidate) >= 2 and candidate[0] == candidate[-1] and candidate[0] in ("'", '"'):
        inner_wrapped = candidate[1:-1].strip()
        stripped = _AUTH_PREFIX.sub("", inner_wrapped, count=1).strip()
        if not stripped.startswith(("${{", "${", "{{")):
            return False
        candidate = stripped
    else:
        candidate = _AUTH_PREFIX.sub("", candidate, count=1).strip()

    for opener, closer in (("${{", "}}"), ("${", "}"), ("{{", "}}")):
        if not candidate.startswith(opener):
            continue
        end = _balanced_template_end(candidate, 0, opener, closer)
        if end != len(candidate):
            return False
        inner = candidate[len(opener) : end - len(closer)].strip()
        if opener == "${{":
            return _is_safe_gha_expr(inner)
        default_match = _SHELL_TEMPLATE_DEFAULT.match(inner)
        if default_match:
            var_name, default_rhs = default_match.group(1), default_match.group(2).strip()
            if not _SHELL_TEMPLATE_SIMPLE.match(var_name):
                return False
            if var_name.isdigit() or var_name.casefold() in _BARE_SECRET_WORDS:
                return False
            return default_rhs == "" or _is_safe_value(default_rhs, "=")
        if not _SHELL_TEMPLATE_SIMPLE.match(inner):
            return False
        if inner.isdigit() or inner.casefold() in _BARE_SECRET_WORDS:
            return False
        if _BARE_NAME.match(inner) and any(ch.isdigit() for ch in inner):
            return False
        return True
    return False


def _balanced_delim_end(expr: str, start: int, open_ch: str, close_ch: str) -> int | None:
    """Match *open_ch*..*close_ch* respecting quotes starting at *start*."""
    if start >= len(expr) or expr[start] != open_ch:
        return None
    idx = start + 1
    depth = 1
    quote = ""
    escaped = False
    while idx < len(expr):
        ch = expr[idx]
        if quote:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == quote:
                quote = ""
            idx += 1
            continue
        if ch in ("'", '"'):
            quote = ch
        elif ch == open_ch:
            depth += 1
        elif ch == close_ch:
            depth -= 1
            if depth == 0:
                return idx + 1
        idx += 1
    return None


def _is_code_chain(expr: str) -> bool:
    """True for nested/chained calls, member accesses, or index expressions."""
    candidate = expr.strip()
    if not candidate:
        return False
    idx = 0
    if candidate.startswith(('"".', "''.")):
        idx = 2
    else:
        match = re.match(r"[A-Za-z_][\w]*", candidate)
        if not match:
            return False
        idx = match.end()
    steps = 0
    while idx < len(candidate):
        rest = candidate[idx:]
        stripped = rest.lstrip()
        idx += len(rest) - len(stripped)
        if idx >= len(candidate):
            break
        if candidate[idx] == "(":
            end = _balanced_delim_end(candidate, idx, "(", ")")
            if end is None:
                return False
            idx = end
            steps += 1
            continue
        if candidate[idx] == "[":
            end = _balanced_delim_end(candidate, idx, "[", "]")
            if end is None:
                return False
            idx = end
            steps += 1
            continue
        sep = 2 if candidate.startswith(("?.", "::"), idx) else (1 if candidate[idx] == "." else 0)
        if sep:
            idx += sep
            while idx < len(candidate) and candidate[idx].isspace():
                idx += 1
            if idx < len(candidate) and candidate[idx] == "<":
                gen_end = _balanced_delim_end(candidate, idx, "<", ">")
                if gen_end is None:
                    return False
                idx = gen_end
            member = re.match(r"[A-Za-z_][\w]*", candidate[idx:])
            if not member:
                return False
            idx += member.end()
            steps += 1
            continue
        return False
    return steps > 0


def _split_top_level(expr: str, allow_pipe: bool) -> list[str] | None:
    """Split top-level `||`, `??`, `? :`, ` or `, or type `|` outside quotes/brackets."""
    parts: list[str] = []
    start = 0
    idx = 0
    depth = 0
    quote = ""
    escaped = False
    found_ternary = False
    while idx < len(expr):
        ch = expr[idx]
        if quote:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == quote:
                quote = ""
            idx += 1
            continue
        if ch in ("'", '"'):
            quote = ch
            idx += 1
            continue
        if ch in "([{":
            depth += 1
            idx += 1
            continue
        if ch in ")]}":
            depth = max(0, depth - 1)
            idx += 1
            continue
        if depth == 0:
            if expr.startswith(("||", "??"), idx):
                parts.append(expr[start:idx].strip())
                idx += 2
                start = idx
                continue
            if allow_pipe and ch == "|" and not expr.startswith("||", idx):
                parts.append(expr[start:idx].strip())
                idx += 1
                start = idx
                continue
            if ch == "?":
                found_ternary = True
                parts.append(expr[start:idx].strip())
                idx += 1
                start = idx
                continue
            if found_ternary and ch == ":":
                parts.append(expr[start:idx].strip())
                idx += 1
                start = idx
                found_ternary = False
                continue
            if expr[idx:].startswith(" or ") and idx > start:
                parts.append(expr[start:idx].strip())
                idx += 4
                start = idx
                continue
        idx += 1
    if not parts:
        return None
    parts.append(expr[start:].strip())
    return parts


def _split_type_annotation(op: str, rhs: str) -> str:
    """Unwrap `name: Type = value` to `value` when `Type` is a type annotation."""
    if op != ":":
        return rhs
    quote = ""
    escaped = False
    depth = 0
    for idx, ch in enumerate(rhs):
        if quote:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == quote:
                quote = ""
            continue
        if ch in ("'", '"'):
            quote = ch
        elif ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth = max(0, depth - 1)
        elif depth == 0 and ch == "=":
            prev_ch = rhs[idx - 1] if idx > 0 else ""
            next_ch = rhs[idx + 1] if idx + 1 < len(rhs) else ""
            if prev_ch not in ("=", "!", "<", ">", ":") and next_ch not in ("=", ">"):
                lhs = rhs[:idx].strip()
                if _TYPE_EXPR.match(lhs):
                    return rhs[idx + 1 :].strip()
                return rhs
    return rhs


def _is_safe_value(value: str, op: str = "=") -> bool:
    """True when an extracted RHS is a placeholder, template, type, or code expression."""
    candidate = _split_type_annotation(op, value).strip()
    if not candidate:
        return True
    if _PLACEHOLDER_VALUE.match(candidate) or _QUOTE_CLOSING.match(candidate) or _REGEX_CAPTURE.match(candidate):
        return True
    if _is_safe_template_expr(candidate):
        return True
    branches = _split_top_level(candidate, allow_pipe=(op == ":"))
    if branches is not None and len(branches) >= 2:
        return all(branch and _is_safe_value(branch, "=") for branch in branches)
    unwrapped = _CODE_PREFIX_KW.sub("", candidate).strip()
    unwrapped = _CAST_PREFIX.sub("", unwrapped).strip()
    if unwrapped != candidate and unwrapped:
        return _is_safe_value(unwrapped, "=")
    if _is_code_chain(candidate):
        return True
    if _BARE_NAME.match(candidate):
        return not any(char.isdigit() for char in candidate) and candidate.casefold() not in _BARE_SECRET_WORDS
    return False


def _credential_looking(value: str) -> bool:
    """Backward-compatible wrapper: True when *value* is not a safe code/placeholder value."""
    return not _is_safe_value(value, "=")


def _password_hit(text: str) -> bool:
    """True for a credential assignment. Expressions, templates, and the next line are not."""
    source = text or ""
    for match in _PASSWORD.finditer(source):
        op = match.group("op")
        rhs = _extract_rhs(source, match.end())
        if not rhs or _is_safe_value(rhs, op):
            continue
        return True
    return False
_RETRIEVE = _LazyPattern(
    r"retrieve:\s*(?:used|skipped\([^)\n]+\)|exempt\([^)\n]+\))",
    re.I,
)
_OVERLAY_SKIP_LINE = _LazyPattern(
    r"(?im)^[ \t>*-]*`?retrieve:[ \t]*(?:[\w.-]+[ \t]+)?skipped\b[^\n]*"
    r"(?:no\s+\.chaos-engine overlay|no installed \.chaos-engine/tool\.py)"
)
_EXEMPT_LINE = _LazyPattern(
    r"(?im)^[ \t>*-]*`?retrieve:[ \t]*(?:[\w.-]+[ \t]+)?exempt\b"
)
_OVERLAY_EXCUSE = _LazyPattern(
    r"no\s+\.chaos-engine overlay|no installed \.chaos-engine/tool\.py",
    re.I,
)
_PROVIDER_CHROME = _LazyPattern(
    r"CURSOR_AGENT_PR_BODY_BEGIN|CURSOR_AGENT_PR_BODY_END|cursor\.com/agents"
)
_FOUNDER = _LazyPattern(r"\b(?:co-)?founder\b|\bceo\b", re.I)


def _delegation_order_hits(record: dict[str, Any]) -> list[str]:
    hits: list[str] = []
    if not record.get("multi_agent_order"):
        return hits
    if not record.get("shared_instruction_file"):
        hits.append("missing-shared-instruction-file")
    message = str(record.get("peer_message") or "")
    if record.get("peer_message") is not None and record.get("shared_instruction_file"):
        path = str(record.get("shared_instruction_file"))
        if path and path not in message:
            hits.append("peer-message-missing-file-pointer")
        if len(message) > 400 and record.get("essay_in_chat"):
            hits.append("details-in-chat")
    return hits


def _delegation_lessons_hits(record: dict[str, Any]) -> list[str]:
    hits: list[str] = []
    if not record.get("lessons_cycle"):
        return hits
    if not record.get("one_ce_pr"):
        hits.append("lessons-not-one-ce-pr")
    if record.get("pr_merged") and not record.get("installed_before_cleanup"):
        hits.append("cleanup-before-install")
    if record.get("cleanup_started") and not record.get("router_cleanup_signal"):
        hits.append("cleanup-without-router-signal")
    if record.get("sent_done") and not record.get("every_cleanup_reported"):
        hits.append("done-before-cleanup-reports")
    return hits


def _delegation_writer_hits(record: dict[str, Any]) -> list[str]:
    hits: list[str] = []
    writers = record.get("writers_per_file") or {}
    if isinstance(writers, dict):
        for path, names in writers.items():
            if isinstance(names, (list, tuple, set)) and len(set(names)) > 1:
                hits.append(f"two-writers:{path}")
    if record.get("same_file_parallel_edit"):
        hits.append("two-writers")
    return hits


# ----- #7767 delegation cycle -----
def evaluate_delegation_cycle(record: dict[str, Any]) -> dict[str, Any]:
    """Shared instruction file, radio silence, one writer, lessons mega-PR cycle."""
    if not isinstance(record, dict):
        return _result(["record"], "#7767 delegation-cycle gate failed")
    hits: list[str] = []
    hits.extend(_delegation_order_hits(record))
    if record.get("owner_status_requested") and not record.get("fresh_poll_complete"):
        hits.append("missing-fresh-poll")
    if record.get("radio_silence") and record.get("messaged_human") and not record.get("human_asked"):
        hits.append("broke-radio-silence")
    hits.extend(_delegation_lessons_hits(record))
    hits.extend(_delegation_writer_hits(record))
    return _result(hits, "#7767 delegation-cycle gate failed")


# ----- #7726 docs hygiene -----
_DOC_STATUS = frozenset({"done", "in progress", "not started"})


def evaluate_docs_hygiene(record: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(record, dict):
        return _result(["record"], "#7726 docs-hygiene gate failed")
    hits: list[str] = []
    sources = record.get("source_of_truth_files")
    if record.get("require_sources"):
        if not isinstance(sources, (list, tuple)) or len(sources) != 3:
            hits.append("sources-not-three")
    for row in record.get("status_rows") or []:
        if not isinstance(row, dict):
            continue
        label = str(row.get("status") or "").strip().casefold()
        if label and label not in _DOC_STATUS:
            hits.append(f"bad-status-vocabulary:{row.get('status')}")
    if record.get("hours_tracked"):
        if record.get("done_hours") != record.get("planned_hours"):
            hits.append("done-hours-ne-planned")
        if not record.get("live_formulas"):
            hits.append("hours-not-live-formulas")
    if record.get("journey_maps"):
        if not record.get("journey_maps_agree"):
            hits.append("journey-maps-disagree")
    if record.get("partial_journey") and record.get("merged_as_full"):
        hits.append("partial-journey-as-full")
    if record.get("delete_guard_change") and not record.get("upstream_branch_landed"):
        hits.append("delete-guard-without-upstream")
    if record.get("review_claimed") and not (
        record.get("review_sha") and record.get("head_sha") and record.get("review_sha") == record.get("head_sha")
    ):
        hits.append("review-not-sha-bound")
    return _result(hits, "#7726 docs-hygiene gate failed")


# ----- external contribution tracker (rule only; no upstream edit) -----
def evaluate_external_contribution(record: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(record, dict):
        return _result(["record"], "external-contribution gate failed")
    hits: list[str] = []
    if record.get("closing"):
        if not record.get("upstream_merged"):
            hits.append("close-before-upstream-merge")
        if not record.get("upstream_released"):
            hits.append("close-before-upstream-release")
        if not record.get("product_adopted"):
            hits.append("close-before-product-adoption")
    if record.get("stale") or record.get("changes_requested"):
        if not record.get("stale_check_recorded"):
            hits.append("missing-stale-or-changes-requested-check")
    if record.get("fork_pr") and not record.get("fork_label_asked"):
        hits.append("missing-fork-label-ask")
    text = str(record.get("upstream_text") or "")
    if text and not text.isascii():
        hits.append("upstream-text-not-english")
    return _result(hits, "external-contribution gate failed")


def _job_apply_channel_hits(record: dict[str, Any]) -> list[str]:
    hits: list[str] = []
    contacts = record.get("contacts") or []
    if isinstance(contacts, list) and len(contacts) > 1 and record.get("single_application"):
        hits.append("distinct-contacts-collapsed")
    if record.get("remote_role"):
        subject = str(record.get("subject") or "")
        body = str(record.get("body") or "")
        if "remote" not in subject.casefold() or "remote" not in body.casefold():
            hits.append("remote-ask-missing")
    return hits


def _review_hits(record: dict[str, Any]) -> list[str]:
    """PASS reviews from two people, excluding the writer. Names alone do not pass."""
    writer = str(record.get("writer") or "").strip()
    if not writer:
        return ["missing-writer"]
    hits: list[str] = []
    reviews = record.get("reviews")
    if not isinstance(reviews, list) or len(reviews) < 2:
        return ["missing-two-reviewers"]
    seen: set[str] = set()
    for review in reviews:
        if not isinstance(review, dict):
            hits.append("review-missing-pass")
            continue
        reviewer = str(review.get("reviewer") or "").strip()
        verdict = str(review.get("verdict") or "").strip().upper()
        if verdict != "PASS" or not reviewer:
            hits.append("review-missing-pass")
        if review.get("writer") is True or (writer and reviewer == writer):
            hits.append("writer-reviewed-own-draft")
        if reviewer:
            seen.add(reviewer)
    if len(seen) < 2:
        hits.append("reviewers-not-independent")
    return hits


def _handoff_hits(record: dict[str, Any]) -> list[str]:
    """A recorded handoff needs authorization, reviews, and one signature."""
    if not (record.get("sending") or record.get("draft_ready")):
        return []
    hits: list[str] = []
    if record.get("agent_sends") or record.get("connector_send"):
        hits.append("agent-must-not-send")
    authorization = record.get("authorization_record")
    if not isinstance(authorization, str) or not authorization.strip():
        hits.append("missing-authorization")
    hits.extend(_review_hits(record))
    if record.get("sending") and not record.get("sent_readback"):
        hits.append("missing-sent-readback")
    if record.get("signature_count") != 1:
        hits.append("signature-not-single")
    return hits


def _job_apply_send_hits(record: dict[str, Any]) -> list[str]:
    hits = _handoff_hits(record)
    if (record.get("agent_sends") or record.get("connector_send")) and "agent-must-not-send" not in hits:
        hits.append("agent-must-not-send")
    if record.get("standing_order_recorded") and (record.get("agent_sends") or record.get("connector_send")):
        hits.append("standing-order-does-not-authorize-send")
    if record.get("public_by_link"):
        if not record.get("share_dialog"):
            hits.append("public-by-link-without-share-dialog")
        if not record.get("confirmed_this_turn"):
            hits.append("share-not-confirmed-this-turn")
    if record.get("ats_identical_errors", 0) >= 2 and not record.get("switched_channel"):
        hits.append("ats-errors-without-next-channel")
    return hits


# ----- job-apply record (abstract; no profile data) -----
def evaluate_job_apply(record: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(record, dict):
        return _result(["record"], "job-apply gate failed")
    hits: list[str] = []
    hits.extend(_job_apply_channel_hits(record))
    hits.extend(_job_apply_send_hits(record))
    if record.get("tracker_write") and not record.get("tracker_readback"):
        hits.append("tracker-write-without-readback")
    if record.get("treated_ledger_as_source"):
        hits.append("ledger-is-not-source")
    return _result(hits, "job-apply gate failed")


def evaluate_email_resend(record: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(record, dict):
        return _result(["record"], "email-resend gate failed")
    if record.get("resend") and not record.get("sent_folder_searched"):
        return _result(["missing-sent-search"], "email-resend gate failed")
    return _result([], "email-resend gate failed")


def evaluate_cover_letter(
    text: str,
    *,
    sourced_tools: list[str] | None = None,
    claimed_tools: list[str] | None = None,
    client_names: list[str] | None = None,
) -> dict[str, Any]:
    """Founder/CEO titles, caller-supplied client names, unsourced tool claims."""
    hits: list[str] = []
    body = text or ""
    if _FOUNDER.search(body):
        hits.append("founder-or-ceo-title")
    folded = body.casefold()
    for name in client_names or []:
        client = str(name or "").strip()
        if client and client.casefold() in folded:
            hits.append("client-name")
    sourced = {str(tool).casefold() for tool in (sourced_tools or [])}
    for tool in claimed_tools or []:
        if str(tool).casefold() not in sourced:
            hits.append(f"unsourced-tool:{tool}")
    return _result(hits, "cover-letter gate failed")


# ----- secrets, force-push, relayed delete, private remotes -----
def evaluate_secrets_text(text: str, *, kind: str = "lessons") -> dict[str, Any]:
    hits: list[str] = []
    if _SECRET.search(text or "") or _JWT.search(text or ""):
        hits.append(f"secret-in-{kind}")
    if _password_hit(text or ""):
        hits.append(f"password-in-{kind}")
    return _result(hits, "secrets gate failed")


def evaluate_force_push(command: str, *, root: Path | None = None) -> dict[str, Any]:
    """Force push is allowed only when the approval file contains the command.

    A caller-supplied boolean is not approval. The file is the evidence.
    """
    text = " ".join((command or "").split())
    if "--force" not in text and "--force-with-lease" not in text and not re.search(r"(?:^|\s)-f(?:\s|$)", text):
        return _result([], "force-push gate failed")
    if "git push" not in text and not text.startswith("git "):
        return _result([], "force-push gate failed")
    if root is None:
        return _result(["force-push-without-approval"], "force-push gate failed")
    path = Path(root) / ".chaos-engine-state" / "force-push-approval.txt"
    if not path.is_file():
        return _result(["force-push-without-approval"], "force-push gate failed")
    recorded = {line.strip() for line in path.read_text(encoding="utf-8").splitlines() if line.strip()}
    if text not in recorded:
        return _result(["force-push-without-approval"], "force-push gate failed")
    return _result([], "force-push gate failed")


def evaluate_private_remote(record: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(record, dict):
        return _result(["record"], "private-remote gate failed")
    if record.get("private_working_copy") and record.get("adding_remote"):
        return _result(["remote-on-private-copy"], "private-remote gate failed")
    return _result([], "private-remote gate failed")


def evaluate_relayed_delete(record: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(record, dict):
        return _result(["record"], "relayed-delete gate failed")
    if record.get("delete_requested") and record.get("code_relayed_by_agent") and not record.get("human_typed_code"):
        return _result(["relayed-delete-code"], "relayed-delete gate failed")
    return _result([], "relayed-delete gate failed")


def evaluate_public_issue_text(text: str, *, reviewed: bool = False) -> dict[str, Any]:
    hits: list[str] = []
    if not reviewed:
        hits.append("missing-leak-review")
    hits.extend(evaluate_secrets_text(text, kind="issue")["hits"])
    return _result(hits, "public-issue leak-review gate failed")


# ----- long tasks, PR body, bot tests, plugin e2e, seeded gate -----
def evaluate_long_task_watchdog(record: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(record, dict):
        return _result(["record"], "watchdog gate failed")
    minutes = record.get("expected_minutes")
    try:
        long = minutes is not None and float(minutes) > 30
    except (TypeError, ValueError):
        long = False
    if not long:
        return _result([], "watchdog gate failed")
    hits: list[str] = []
    if not record.get("hourly_watchdog"):
        hits.append("missing-hourly-watchdog")
    if not record.get("progress_file"):
        hits.append("missing-progress-file")
    if record.get("closed") and not record.get("watchdog_removed"):
        hits.append("watchdog-left-after-close")
    return _result(hits, "watchdog gate failed")


def evaluate_pr_body(body: str) -> dict[str, Any]:
    text = body or ""
    hits: list[str] = []
    if not _RETRIEVE.search(text):
        hits.append("missing-retrieve-receipt")
    if _OVERLAY_SKIP_LINE.search(text) or (_EXEMPT_LINE.search(text) and _OVERLAY_EXCUSE.search(text)):
        hits.append("overlay-skip-is-hard-failure")
    if _PROVIDER_CHROME.search(text):
        hits.append("provider-chrome")
    return _result(hits, "pr-body receipt gate failed")


def evaluate_bot_test_run(record: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(record, dict):
        return _result(["record"], "bot-test-defaults gate failed")
    hits: list[str] = []
    if record.get("report_auto_open") or record.get("report_serve"):
        hits.append("report-auto-open")
    if record.get("headless") is False:
        hits.append("not-headless")
    return _result(hits, "bot-test-defaults gate failed")


def evaluate_plugin_delivery(record: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(record, dict):
        return _result(["record"], "plugin-ide-e2e gate failed")
    if not record.get("plugin_or_ide"):
        return _result([], "plugin-ide-e2e gate failed")
    hits: list[str] = []
    if not record.get("real_ide"):
        hits.append("missing-real-ide")
    if not record.get("headless_display"):
        hits.append("missing-headless-display")
    if not record.get("evidence_folder"):
        hits.append("missing-evidence-folder")
    return _result(hits, "plugin-ide-e2e gate failed")


def evaluate_gate_seeded_defect(record: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(record, dict):
        return _result(["record"], "seeded-defect gate failed")
    if record.get("new_gate") and not record.get("seeded_defect_failed"):
        return _result(["gate-not-proven-red"], "seeded-defect gate failed")
    return _result([], "seeded-defect gate failed")


def evaluate_cleanup_safety(record: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(record, dict):
        return _result(["record"], "cleanup-safety gate failed")
    hits: list[str] = []
    created = record.get("created_paths") or []
    registered = set(record.get("registered_paths") or [])
    for path in created:
        if path not in registered:
            hits.append(f"unregistered-artifact:{path}")
    if record.get("delete_worktree") and (record.get("dirty") or record.get("unpushed")):
        hits.append("refuse-dirty-or-unpushed-worktree")
    return _result(hits, "cleanup-safety gate failed")
