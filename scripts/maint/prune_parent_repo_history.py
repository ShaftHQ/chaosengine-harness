#!/usr/bin/env python3
"""Dry-run & owner-audited parent-repo history pruning (#709)."""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess  # nosec B404
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LEGACY_TAG_PREFIX = "0.4.20261115."
RETAIN_PATHS = ("AGENTS.md", "CHANGELOG.md", "CONTRIBUTING.md", "CONTRIBUTORS.md", "GEMINI.md", "LICENSE", "README.md", "THIRD_PARTY_NOTICES.md", "VERSION", "chaosengine_harness.py", "install.ps1", "install.sh", "package.json", "pyproject.toml", ".chaos-engine", ".github", ".gitignore", "addons", "agent-plugins/chaos-engine", "chaos-engine", "docs", "harness", "installer", "scripts", "skills", "tests")


def _author_counts(repo: Path, extra: tuple[str, ...] = ()) -> Counter[str]:
    counts: Counter[str] = Counter()
    seen: set[str] = set()
    for line in subprocess.check_output(["git", "log", "-m", "--format=%H\t%ae\t%an", "HEAD", *extra], cwd=repo, text=True, errors="replace").splitlines():
        p = line.split("\t", 2)
        if len(p) == 3 and p[0] not in seen:
            seen.add(p[0])
            counts[f"{p[2]} <{p[1]}>"] += 1
    return counts


def analyze_history(repo: Path) -> dict[str, object]:
    all_a, kept_a = _author_counts(repo), _author_counts(repo, ("--", *RETAIN_PATHS))
    tags = subprocess.check_output(["git", "tag", "--list"], cwd=repo, text=True).splitlines()
    tot, ret = sum(all_a.values()), sum(kept_a.values())
    return {"totalCommits": tot, "retainedCommits": ret, "prunedCommits": max(0, tot - ret), "retainedAuthors": dict(kept_a.most_common()), "prunedParentRepoOnlyAuthors": {a: c for a, c in all_a.items() if a not in kept_a}, "legacyTags": sorted(t for t in tags if t.startswith(LEGACY_TAG_PREFIX))}


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    for f, kw in (("--repo", {"type": Path, "default": ROOT}), ("--execute", {"action": "store_true"}), ("--mirror-dir", {"type": Path, "default": None}), ("--remote", {"default": "ShaftHQ/chaosengine-harness"}), ("--branch", {"default": "main"}), ("--json", {"action": "store_true"})):
        p.add_argument(f, **kw)
    a = p.parse_args(argv)
    repo = a.repo.resolve()
    rep = analyze_history(repo)
    if not a.execute:
        print(json.dumps(rep, indent=2) if a.json else f"dry-run: {rep['retainedCommits']}/{rep['totalCommits']} kept; legacyTags={rep['legacyTags']}")
        return 0
    if not shutil.which("git-filter-repo") or a.mirror_dir is None or a.mirror_dir.resolve() == repo or a.mirror_dir.exists() or subprocess.check_output(["git", "status", "--porcelain"], cwd=repo, text=True).strip():
        print("refusing --execute: requires git-filter-repo, clean repo, fresh --mirror-dir", file=sys.stderr)
        return 2
    m = a.mirror_dir.resolve()
    subprocess.check_call(["git", "clone", "--no-local", str(repo), str(m)])
    snap = subprocess.run(["gh", "api", f"repos/{a.remote}/branches/{a.branch}/protection"], capture_output=True, text=True, check=False)
    if snap.returncode == 0 and snap.stdout.strip():
        (m.parent / f"{a.branch}-protection-snapshot.json").write_text(snap.stdout, encoding="utf-8")
    for t in rep["legacyTags"]:
        subprocess.check_call(["git", "tag", "-d", str(t)], cwd=m)
    subprocess.check_call(["git-filter-repo"] + [x for path in RETAIN_PATHS for x in ("--path", path)], cwd=m)
    print(f"filtered mirror ready at {m}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
