#!/usr/bin/env python3
"""Skill roots the harness lints. Layout is the repository root, not chaos-engine/."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
_HARNESS = ROOT / "harness"
if _HARNESS.is_dir() and str(_HARNESS) not in sys.path:
    sys.path.insert(0, str(_HARNESS))
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from runtime.repo_layout import harness_root, skills_root  # noqa: E402

SKILLS_ROOTS = ("skills", "vendor/*/skills", "harness/skills", "harness/vendor/*/skills")


def skill_dirs(root: Path = ROOT) -> list[Path]:
    """Every skill directory under the configured roots (globs allowed)."""
    bases = [root, harness_root(root)]
    found: list[Path] = []
    seen: set[Path] = set()
    primary = skills_root(root)
    if primary.is_dir():
        for path in sorted(p for p in primary.iterdir() if p.is_dir()):
            if path not in seen:
                seen.add(path)
                found.append(path)
    for base in bases:
        for pattern in SKILLS_ROOTS:
            for skills_dir in sorted(base.glob(pattern)):
                if not skills_dir.is_dir():
                    continue
                for path in sorted(p for p in skills_dir.iterdir() if p.is_dir()):
                    if path not in seen:
                        seen.add(path)
                        found.append(path)
    return found


def _skill_listing_chars():
    """The shipped counter. Insert the repo root so a direct script run can import it."""
    repo = str(ROOT)
    if repo not in sys.path:
        sys.path.insert(0, repo)
    from scripts.ci.validate_agent_guidance import skill_listing_chars

    return skill_listing_chars


def check_listing_budget(root: Path = ROOT) -> list[str]:
    """Return listing-budget findings. Empty means every configured host is within the cap.

    Counts frontmatter ``name`` and ``description`` with the agent-guidance counter
    over ``host_skill_metadata_globs``. Vendor trees stay out of those globs.
    """
    budget_path = root / "scripts/ci/agent_guidance_budget.json"
    if not budget_path.is_file():
        return ["missing skill listing budget: scripts/ci/agent_guidance_budget.json"]
    budget = json.loads(budget_path.read_text(encoding="utf-8"))
    ceiling = budget.get("max_skill_listing_chars")
    hosts = budget.get("host_skill_metadata_globs")
    if not isinstance(ceiling, int) or not isinstance(hosts, dict) or not hosts:
        return [
            "skill listing budget is not configured: "
            "max_skill_listing_chars and host_skill_metadata_globs"
        ]
    count_chars = _skill_listing_chars()
    findings: list[str] = []
    for host, patterns in hosts.items():
        if not isinstance(patterns, list) or not patterns:
            findings.append(f"listing budget: host={host} has no skill metadata globs")
            continue
        count = count_chars(root, patterns)
        if count > ceiling:
            findings.append(f"listing overflow: host={host} count={count} ceiling={ceiling}")
    return findings


_MD_LINK = re.compile(r"\[[^\]]+\]\(([^)#\s]+)")


def check_l2_index_and_links(root: Path = ROOT) -> list[str]:
    """Verify every L2 skill reference card is indexed and skill links resolve."""
    findings: list[str] = []
    hroot = harness_root(root)
    idx_path = hroot / "manifests" / "harness-index.json"
    if not idx_path.is_file():
        idx_path = root / "manifests" / "harness-index.json"
    if idx_path.is_file():
        try:
            payload = json.loads(idx_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            payload = {}
        indexed_refs = {
            str(item.get("path") or "")
            for item in (payload.get("references") or [])
            if isinstance(item, dict)
        }
        sroot = skills_root(root)
        if sroot.is_dir():
            for md in sorted(sroot.glob("*/references/**/*.md")):
                rel = f"skills/{md.relative_to(sroot).as_posix()}"
                if rel not in indexed_refs:
                    findings.append(f"unindexed L2 skill reference: {rel}")
    sroot = skills_root(root)
    if sroot.is_dir():
        for md in sorted(sroot.rglob("*.md")):
            rel = md.relative_to(root).as_posix()
            for lineno, line in enumerate(md.read_text(encoding="utf-8").splitlines(), 1):
                for target in _MD_LINK.findall(line):
                    if "://" in target or target.startswith("mailto:") or "{" in target or "}" in target:
                        continue
                    if not (md.parent / target).exists():
                        findings.append(f"broken skill link: {rel}:{lineno}:{target}")
    return findings


def check_docs_sync_and_links(root: Path = ROOT) -> list[str]:
    """Verify non-archival docs have zero broken relative links and cover flagship CLI commands."""
    findings: list[str] = []
    docs_dir = root / "docs"
    if docs_dir.is_dir():
        for md in sorted(docs_dir.rglob("*.md")):
            if "research" in md.parts or "evidence" in md.parts:
                continue
            rel = md.relative_to(root).as_posix()
            for lineno, line in enumerate(md.read_text(encoding="utf-8").splitlines(), 1):
                for target in _MD_LINK.findall(line):
                    if "://" in target or target.startswith(("mailto:", "#")) or any(c in target for c in "<>{}"):
                        continue
                    if not (md.parent / target).exists():
                        findings.append(f"broken doc link: {rel}:{lineno}:{target}")
        readme = docs_dir / "README.md"
        if readme.is_file():
            readme_text = readme.read_text(encoding="utf-8")
            for cmd in ("tool.py intake", "tool.py kb", "tool.py guide-video", "ce-plan"):
                if cmd not in readme_text:
                    findings.append(f"docs/README.md missing documented CLI entrypoint: {cmd}")
    return findings


def check_harness_map_and_l1_catalog_parity(root: Path = ROOT) -> list[str]:
    """Verify harness-map.md freshness and level-1-catalog.md / catalog.md coverage for on-demand skills (#752)."""
    findings: list[str] = []
    hroot = harness_root(root)
    idx_path = hroot / "manifests" / "harness-index.json"
    l1_path = hroot / "references" / "level-1-catalog.md"
    cat_path = hroot / "references" / "catalog.md"
    map_path = hroot / "references" / "harness-map.md"
    if idx_path.is_file() and l1_path.is_file() and cat_path.is_file():
        try:
            index_doc = json.loads(idx_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            index_doc = {}
        by_path = {
            str(entry.get("path") or ""): entry
            for entry in (index_doc.get("entries") or [])
            if isinstance(entry, dict)
        }
        l1_text = l1_path.read_text(encoding="utf-8")
        cat_text = cat_path.read_text(encoding="utf-8")
        sroot = skills_root(root)
        if sroot.is_dir():
            for sk in sorted(sroot.glob("*/SKILL.md")):
                rel = sk.relative_to(hroot).as_posix()
                if rel == "skills/chaos-engine/SKILL.md":
                    continue
                entry = by_path.get(rel, {})
                if entry.get("family") == "on-demand" and entry.get("name") != "security-audit":
                    if f"../{rel}" not in l1_text:
                        findings.append(f"on-demand skill missing from level-1-catalog.md: {rel}")
                    if f"../{rel}" not in cat_text:
                        findings.append(f"on-demand skill missing from catalog.md: {rel}")
    if map_path.is_file() and (hroot / "runtime" / "harness_map.py").is_file():
        from runtime import harness_map

        rendered = harness_map.render(hroot)
        if rendered != map_path.read_text(encoding="utf-8"):
            findings.append("references/harness-map.md is stale: run python3 harness/runtime/harness_map.py --write")
        overflow = harness_map.overflow_finding(root, rendered)
        if overflow:
            findings.append(overflow)
    return findings


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if args != ["--check"]:
        print("usage: python3 scripts/ci/validate_skills.py --check", file=sys.stderr)
        return 2
    findings = [
        *check_listing_budget(),
        *check_l2_index_and_links(),
        *check_docs_sync_and_links(),
        *check_harness_map_and_l1_catalog_parity(),
    ]
    for item in findings:
        print(item, file=sys.stderr)
    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
