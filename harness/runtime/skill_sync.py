#!/usr/bin/env python3
"""Bidirectional privacy-gated skill sync (`tool.py skill-sync`, #710)."""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from pathlib import Path
from typing import Any

from runtime import client_name_scrub

_SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
_MACHINE_PATH_RE = re.compile(r"(?:/workspace/(?!research/generalized-)(?=[A-Za-z0-9_-])|/home/(?=[A-Za-z0-9_-])|/Users/(?=[A-Za-z0-9_-])|[A-Za-z]:\\Users\\(?=[A-Za-z0-9_-]))")
_EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@(?!example\.(?:com|invalid|org)\b)[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
_SECRET_RE = re.compile(r"(?:ghp_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]{16,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]+PRIVATE KEY-----)")
_NON_COMMERCIAL_RE = re.compile(r"\b(?:non[-_\s]?commercial|cc-by-nc|proprietary|all rights reserved)\b", re.IGNORECASE)
_FM_NAME_RE = re.compile(r"(?m)^name:\s*(.+?)\s*$")
_FM_LICENSE_RE = re.compile(r"(?m)^license:\s*(.+?)\s*$")
_SLUG_ALIASES: dict[str, str] = {
    "architecture": "architect",
    "subagent-orchestration": "kanban",
    "verification-loop": "ci-cd",
    "github-backlog-groomer": "work-item",
    "github-issue-creator": "work-item",
    "github-pr-ci-triage": "ci-cd",
    "chaosengine-arch-epic": "architect",
    "chaosengine-mega-pr-prompt": "kanban",
}


def import_skills_and_additive_references(
    import_from: Path,
    dest_root: Path,
    names: set[str],
    ref_stems: set[str],
    *,
    dry_run: bool = False,
    blocked: bool = False,
) -> tuple[list[str], list[str]]:
    """Import brand-new skills with SKILL.md AND additive references/*.md into existing canonical skills,
    never creating orphan directories without SKILL.md."""
    imported: list[str] = []
    skipped_duplicates: list[str] = []

    for candidate_dir in sorted(p for p in import_from.iterdir() if p.is_dir() and not p.is_symlink() and not p.name.startswith(".")):
        raw_slug = candidate_dir.name.casefold()
        target_slug = _SLUG_ALIASES.get(raw_slug, raw_slug)
        skill_md = candidate_dir / "SKILL.md"

        if target_slug not in names:
            if not skill_md.is_file() or skill_md.is_symlink():
                skipped_duplicates.append(f"rejected-orphan:{candidate_dir.name}")
                continue
            imported.append(target_slug)
            if not dry_run and not blocked:
                shutil.copytree(candidate_dir, dest_root / target_slug, dirs_exist_ok=True, symlinks=False)
            continue

        if skill_md.is_file():
            skipped_duplicates.append(candidate_dir.name)

        refs_dir = candidate_dir / "references"
        addons_skill_dir = dest_root.parents[1] / "addons" / target_slug if dest_root.parent.name == "harness" else dest_root.parent / "addons" / target_slug
        dest_skill_dir = dest_root / target_slug
        if not (dest_skill_dir / "SKILL.md").is_file() and (addons_skill_dir / "SKILL.md").is_file():
            dest_skill_dir = addons_skill_dir
        if refs_dir.is_dir() and (dest_skill_dir / "SKILL.md").is_file():
            for ref_md in sorted(refs_dir.rglob("*.md")):
                if ref_md.is_symlink():
                    continue
                rel_ref = ref_md.relative_to(candidate_dir)
                target_ref = dest_skill_dir / rel_ref
                if target_ref.is_file() or (ref_md.name.casefold() != "index.md" and f"{target_slug}/{ref_md.name.casefold()}" in ref_stems):
                    skipped_duplicates.append(f"{target_slug}/{rel_ref.as_posix()}")
                else:
                    imported.append(f"{target_slug}/{rel_ref.as_posix()}")
                    if not dry_run and not blocked:
                        target_ref.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(ref_md, target_ref)

    return imported, skipped_duplicates


def _repo_root(start: Path | None = None) -> Path:
    here = (start or Path(__file__).resolve()).resolve()
    for p in (here, *here.parents):
        if (p / "harness" / "manifests" / "harness-index.json").is_file() or (p / "manifests" / "harness-index.json").is_file():
            return p
    return Path.cwd()


def _existing_inventory(root: Path) -> tuple[set[str], set[str]]:
    """Return existing skill slugs and scoped `(skill/file)` reference keys."""
    names: set[str] = set()
    ref_stems: set[str] = set()
    for idx_cand in (root / "harness" / "manifests" / "harness-index.json", root / "manifests" / "harness-index.json"):
        if idx_cand.is_file():
            doc = json.loads(idx_cand.read_text(encoding="utf-8"))
            for row in doc.get("entries", []):
                if row.get("name"):
                    names.add(str(row["name"]).strip().casefold())
            for row in doc.get("references", []):
                if row.get("path"):
                    rp = Path(str(row["path"]))
                    slug = str(row.get("parent_skill") or rp.parts[1] if len(rp.parts) > 1 else "").strip().casefold()
                    if slug:
                        ref_stems.add(f"{slug}/{rp.name.casefold()}")
            break
    addons_dir = root / "addons"
    if addons_dir.is_dir():
        for skill_md in addons_dir.glob("*/SKILL.md"):
            names.add(skill_md.parent.name.casefold())
        for md in addons_dir.glob("*/references/**/*.md"):
            rel = md.relative_to(addons_dir)
            if rel.parts:
                ref_stems.add(f"{rel.parts[0].casefold()}/{md.name.casefold()}")
    return names, ref_stems


def audit_privacy_and_policy(target_dir: Path, *, root: Path | None = None, denylist: tuple[str, ...] | None = None) -> list[str]:
    """Audit markdown/script files under target_dir for privacy, path, slug, and license violations."""
    violations: list[str] = []
    if not target_dir.is_dir():
        return [f"missing directory: {target_dir}"]
    deny = denylist if denylist is not None else client_name_scrub.load_denylist(root)
    for path in sorted(target_dir.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in {".md", ".py", ".sh", ".ps1", ".json", ".txt", ""}:
            continue
        if ".git" in path.parts or "__pycache__" in path.parts:
            continue
        rel = path.relative_to(target_dir).as_posix()
        text = path.read_text(encoding="utf-8", errors="replace")
        if _MACHINE_PATH_RE.search(text):
            violations.append(f"machine-path: {rel}")
        if _EMAIL_RE.search(text):
            violations.append(f"pii-email: {rel}")
        if _SECRET_RE.search(text):
            violations.append(f"secret-token: {rel}")
        if deny:
            violations.extend(f"{hit} ({rel})" for hit in client_name_scrub.findings_in_text(text, deny, surface=rel))
        if path.name in {"LICENSE", "LICENSE.md", "LICENSE.txt"} and _NON_COMMERCIAL_RE.search(text):
            violations.append(f"non-commercial-license: {rel}")
        if path.name == "SKILL.md":
            m_name = _FM_NAME_RE.search(text)
            slug = m_name.group(1).strip().strip("\"'") if m_name else path.parent.name
            if not _SLUG_RE.fullmatch(slug) or len(slug) > 64:
                violations.append(f"invalid-skill-slug: {rel} ({slug!r})")
            m_lic = _FM_LICENSE_RE.search(text)
            if m_lic and _NON_COMMERCIAL_RE.search(m_lic.group(1)):
                violations.append(f"non-commercial-license: {rel}")
    return violations


def run_skill_sync(
    *,
    root: Path | None = None,
    import_from: Path | None = None,
    export_to: Path | None = None,
    verify_privacy: bool = False,
    dry_run: bool = False,
    denylist: tuple[str, ...] | None = None,
) -> tuple[int, dict[str, Any]]:
    """Run privacy check + subtract-before-add import/export."""
    repo = _repo_root(root)
    names, ref_stems = _existing_inventory(repo)
    violations: list[str] = []
    if import_from is not None and (verify_privacy or not dry_run):
        violations.extend(audit_privacy_and_policy(import_from, root=repo, denylist=denylist))
    if verify_privacy and import_from is None:
        skills_dir = repo / "harness" / "skills" if (repo / "harness" / "skills").is_dir() else repo / "skills"
        violations.extend(audit_privacy_and_policy(skills_dir, root=repo, denylist=denylist))

    imported: list[str] = []
    skipped_duplicates: list[str] = []
    if import_from is not None and import_from.is_dir():
        dest_root = repo / "harness" / "skills" if (repo / "harness" / "skills").is_dir() else repo / "skills"
        imported, skipped_duplicates = import_skills_and_additive_references(
            import_from,
            dest_root,
            names,
            ref_stems,
            dry_run=dry_run,
            blocked=bool(violations),
        )

    exported: list[str] = []
    if export_to is not None:
        skills_dir = repo / "harness" / "skills" if (repo / "harness" / "skills").is_dir() else repo / "skills"
        if verify_privacy or not dry_run:
            violations.extend(audit_privacy_and_policy(skills_dir, root=repo, denylist=denylist))
        for skill_md in sorted(skills_dir.glob("*/SKILL.md")):
            sdir = skill_md.parent
            exported.append(sdir.name)
            if not dry_run and not violations:
                shutil.copytree(sdir, export_to / "skills" / sdir.name, dirs_exist_ok=True)
        # Also include new L2 references in export
        for ref_md in sorted(skills_dir.glob("*/references/*.md")):
            rel = ref_md.relative_to(skills_dir)
            if not dry_run and not violations:
                target = export_to / "skills" / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(ref_md.read_text(encoding="utf-8"), encoding="utf-8")

    code = 2 if violations else 0
    payload = {
        "status": "blocked" if violations else ("dry-run" if dry_run else "ok"),
        "exit_code": code,
        "violations": violations,
        "already_covered": skipped_duplicates,
        "imported": imported,
        "exported": exported,
    }
    return code, payload


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="tool.py skill-sync", description=__doc__)
    p.add_argument("--import-from", type=Path, default=None)
    p.add_argument("--export-to", type=Path, default=None)
    p.add_argument("--verify-privacy", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--json", action="store_true")
    a = p.parse_args(argv)
    if a.import_from is None and a.export_to is None and not a.verify_privacy:
        print("usage: tool.py skill-sync [--import-from DIR] [--export-to DIR] [--verify-privacy] [--dry-run]", file=sys.stderr)
        return 2
    code, payload = run_skill_sync(import_from=a.import_from, export_to=a.export_to, verify_privacy=a.verify_privacy, dry_run=a.dry_run)
    print(json.dumps(payload, indent=2) if a.json else f"{payload['status']}: imported={len(payload['imported'])} skipped={len(payload['already_covered'])} exported={len(payload['exported'])} violations={len(payload['violations'])}")
    for v in payload["violations"]:
        print(f"PRIVACY/POLICY BLOCK: {v}", file=sys.stderr)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
