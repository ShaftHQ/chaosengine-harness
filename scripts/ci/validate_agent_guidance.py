#!/usr/bin/env python3
"""Skill-listing counter used by harness_index and the skill-index parity tests.

The full SHAFT guidance validator is not this module. Callers here need the
listing counter, the small frontmatter parser, and the ghost-path check for
markdown this workstream owns.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

_REPO = Path(__file__).resolve().parents[2]
_HARNESS = _REPO / "harness"
if _HARNESS.is_dir() and str(_HARNESS) not in sys.path:
    sys.path.insert(0, str(_HARNESS))
if str(_REPO) not in sys.path:
    sys.path.insert(0, str(_REPO))
from runtime.repo_layout import harness_root, manifest_path, references_root, skills_root  # noqa: E402

_BLOCK_SCALAR_HEADER = re.compile(r"^[|>][+-]?\d*$")


def expand_globs(root: Path, patterns: list[str]) -> list[Path]:
    """Expand repository-relative files and globs."""
    paths: set[Path] = set()
    for pattern in patterns:
        if any(character in pattern for character in "*?["):
            paths.update(path for path in root.glob(pattern) if path.is_file())
        else:
            path = root / pattern
            if path.is_file():
                paths.add(path)
    return sorted(paths)


def parse_frontmatter(content: str) -> dict[str, str] | None:
    """Parse flat YAML frontmatter, including folded description scalars."""
    if not content.startswith("---\n"):
        return None
    marker = content.find("\n---\n", 4)
    if marker < 0:
        return None
    lines = content[4:marker].splitlines()
    values: dict[str, str] = {}
    index = 0
    while index < len(lines):
        raw_line = lines[index]
        index += 1
        if ":" not in raw_line or raw_line[:1].isspace():
            continue
        key, value = raw_line.split(":", 1)
        key = key.strip()
        value = value.strip()
        if _BLOCK_SCALAR_HEADER.match(value):
            folded = value.startswith(">")
            block_lines: list[str] = []
            while index < len(lines) and (lines[index][:1].isspace() or not lines[index].strip()):
                block_lines.append(lines[index].strip())
                index += 1
            if folded:
                paragraphs: list[str] = []
                current: list[str] = []
                for block_line in block_lines:
                    if block_line:
                        current.append(block_line)
                    elif current:
                        paragraphs.append(" ".join(current))
                        current = []
                if current:
                    paragraphs.append(" ".join(current))
                values[key] = "\n\n".join(paragraphs)
            else:
                values[key] = "\n".join(block_lines).strip()
        else:
            values[key] = value.strip("\"'")
    return values


def skill_listing_chars(root: Path, patterns: list[str]) -> int:
    """Count discovery metadata a host keeps resident for every matched skill."""
    characters = 0
    for path in expand_globs(root, patterns):
        frontmatter = parse_frontmatter(path.read_text(encoding="utf-8")) or {}
        characters += len(frontmatter.get("name", ""))
        characters += len(frontmatter.get("description", ""))
    return characters


_BACKTICK = re.compile(r"`([^`\n]+)`")
_FENCE_OPEN = re.compile(r"^\s*(`{3,}|~{3,})(.*)$")
_GHOST = re.compile(r"(?:^|[\s\"'=`])((?:chaos-engine/|scripts/ci/)\S+)")
_OWNED_REFERENCES = (
    "bot-entry.md",
    "router-contract.md",
    "delivery-cycle.md",
    "permanent-rules.md",
    "delegate-card.md",
    "catalog.md",
    "harness-map.md",
    "level-1-catalog.md",
    "rule-retirement.md",
    "graphify.md",
    "box-durability.md",
)


def owned_guidance_markdown(root: Path) -> list[Path]:
    """Markdown this policy stream can fix. Other references stay out of the gate."""
    paths: list[Path] = []
    skills = skills_root(root)
    if skills.is_dir():
        paths.extend(skills.rglob("*.md"))
    refs = references_root(root)
    for name in _OWNED_REFERENCES:
        path = refs / name
        if path.is_file():
            paths.append(path)
    if refs.is_dir():
        paths.extend(refs.glob("ce-*-SPEC.md"))
        details = refs / "details"
        if details.is_dir():
            paths.extend(details.rglob("*.md"))
    guides = root / "docs" / "guides"
    if guides.is_dir():
        paths.extend(guides.glob("*.md"))
        tools = guides / "tools"
        if tools.is_dir():
            paths.extend(tools.glob("*.md"))
    companions = harness_root(root) / "companions"
    if not companions.is_dir():
        companions = root / "companions"
    if companions.is_dir():
        paths.extend(companions.glob("*.md"))
    for name in (
        "host-parity-matrix.md",
        "hook-trigger-map.md",
        "lifecycle-hooks.md",
        "parallel-streams.md",
    ):
        path = refs / name
        if path.is_file():
            paths.append(path)
    return sorted(set(paths))


def _token_exists(root: Path, token: str) -> bool:
    token = token.rstrip(".,:;)")
    rest = token[len("chaos-engine/"):] if token.startswith("chaos-engine/") else token
    for candidate in (root / token, root / rest, harness_root(root) / rest):
        if candidate.exists():
            return True
    name = Path(token).name
    if name in {
        "always-loaded-budget.json",
        "dependencies.json",
        "distributions.json",
        "harness-index.json",
    }:
        return manifest_path(root, name).is_file()
    return False


def _scan_ghost_text(
    root: Path,
    relative: str,
    number: int,
    text: str,
    findings: list[str],
) -> None:
    for hit in _GHOST.finditer(text):
        token = hit.group(1).rstrip(".,:;)\"'`")
        if _token_exists(root, token):
            continue
        findings.append(f"ghost path: {relative}:{number}: {token}")


def ghost_findings(root: Path) -> list[str]:
    """Ghost chaos-engine/ or scripts/ci/ paths in inline backticks or fenced blocks.

    A line or fence tagged external-example or repo-only is an intentional outside path.
    A chaos-engine/ prefix that exists at the repo root after the prefix is real.
    """
    _ = harness_root(root), manifest_path(root, "always-loaded-budget.json")
    findings: list[str] = []
    for path in owned_guidance_markdown(root):
        text = path.read_text(encoding="utf-8", errors="replace")
        relative = path.relative_to(root).as_posix()
        fence_char: str | None = None
        fence_len = 0
        fence_exempt = False
        cont = ""
        cont_start = 0
        cont_exempt = False

        def _flush_cont() -> None:
            nonlocal cont, cont_start, cont_exempt
            if cont and not fence_exempt and not cont_exempt:
                _scan_ghost_text(root, relative, cont_start, cont, findings)
            cont = ""
            cont_start = 0
            cont_exempt = False

        for number, line in enumerate(text.splitlines(), 1):
            if fence_char is None:
                m_open = _FENCE_OPEN.match(line)
                if m_open:
                    marker, info = m_open.group(1), m_open.group(2)
                    if not (marker[0] == "`" and "`" in info):
                        fence_char = marker[0]
                        fence_len = len(marker)
                        fence_exempt = "external-example" in info or "repo-only" in info
                        cont = ""
                        cont_start = 0
                        cont_exempt = False
                        continue
                if "external-example" in line or "repo-only" in line:
                    continue
                for backtick in _BACKTICK.finditer(line):
                    _scan_ghost_text(root, relative, number, backtick.group(1), findings)
                continue

            if re.match(rf"^\s*{re.escape(fence_char)}{{{fence_len},}}\s*$", line):
                _flush_cont()
                fence_char = None
                fence_len = 0
                fence_exempt = False
                continue

            if fence_exempt:
                continue

            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                _flush_cont()
                continue

            line_exempt = "external-example" in line or "repo-only" in line
            if line_exempt:
                cont_exempt = True
            if not cont and stripped.startswith("$ "):
                stripped = stripped[2:].lstrip()
            if stripped.endswith("\\"):
                if not cont_start:
                    cont_start = number
                part = stripped[:-1].rstrip()
                cont = f"{cont} {part}".strip() if cont else part
                continue

            cmd = f"{cont} {stripped}".strip() if cont else stripped
            cmd_line = cont_start or number
            exempt = cont_exempt or line_exempt
            cont = ""
            cont_start = 0
            cont_exempt = False
            if not exempt:
                _scan_ghost_text(root, relative, cmd_line, cmd, findings)

        _flush_cont()
    return findings


def mandated_chain_bytes(root: Path, budget: dict, host: str) -> int:
    """Bytes a host always loads. The host argument selects the same chain today."""
    del budget, host
    total = 0
    for relative in ("AGENTS.md", "identity.md", "skills/chaos-engine/SKILL.md"):
        path = harness_root(root) / relative
        if not path.is_file():
            path = root / relative
        if relative.endswith("SKILL.md") and not path.is_file():
            path = skills_root(root) / "chaos-engine" / "SKILL.md"
        if path.is_file():
            total += path.stat().st_size
    return total


def mandated_chain_errors(root: Path, budget: dict) -> list[str]:
    chain = budget["mandated_chain"]
    cap = int(chain["max_bytes"])
    return [
        f"{host} always-loaded chain exceeds {cap}"
        for host in chain["hosts"]
        if mandated_chain_bytes(root, budget, host) > cap
    ]


def main(argv: list[str] | None = None) -> int:
    del argv
    root = Path(__file__).resolve().parents[2]
    findings = ghost_findings(root)
    for item in findings:
        print(item, file=sys.stderr)
    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
