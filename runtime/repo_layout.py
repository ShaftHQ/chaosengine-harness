"""Dual-layout path helpers for flat and harness/ checkouts."""

from __future__ import annotations

from pathlib import Path


def harness_root(repo: Path) -> Path:
    """Return repo/harness when identity.md lives there, else repo."""
    repo = Path(repo)
    candidate = repo / "harness"
    if (candidate / "identity.md").is_file():
        return candidate
    return repo


def installer_root(repo: Path) -> Path:
    """Return repo/installer when install.py lives there, else repo."""
    repo = Path(repo)
    candidate = repo / "installer"
    if (candidate / "install.py").is_file():
        return candidate
    return repo


def installer_entry(repo: Path, name: str) -> Path:
    """Prefer installer/<name> when present, else repo/<name>."""
    repo = Path(repo)
    preferred = repo / "installer" / name
    if preferred.is_file():
        return preferred
    return repo / name


def manifest_path(repo: Path, name: str) -> Path:
    """Resolve a manifest under harness/manifests, then manifests/, then repo root."""
    repo = Path(repo)
    filename = Path(name).name
    preferred = repo / "harness" / "manifests" / filename
    nested = repo / "manifests" / filename
    legacy = repo / filename
    for candidate in (preferred, nested, legacy):
        if candidate.is_file():
            return candidate
    if preferred.parent.is_dir():
        return preferred
    if nested.parent.is_dir():
        return nested
    return legacy


def find_manifest(start: Path, name: str) -> Path:
    """Walk parents from ``start`` until manifest_path finds a file."""
    start = Path(start).resolve()
    here = start if start.is_dir() else start.parent
    for parent in (here, *here.parents):
        path = manifest_path(parent, name)
        if path.is_file():
            return path
    return manifest_path(here, name)


def evals_experiments_root(repo: Path) -> Path:
    """Return evals/experiments when present, else experiments."""
    repo = Path(repo)
    preferred = repo / "evals" / "experiments"
    if preferred.is_dir():
        return preferred
    return repo / "experiments"


def install_doc(repo: Path) -> Path:
    """Return docs/install.md when present, else root install markdown."""
    repo = Path(repo)
    preferred = repo / "docs" / "install.md"
    if preferred.is_file():
        return preferred
    legacy = repo / "INSTALL.md"
    if legacy.is_file():
        return legacy
    return preferred


def brand_root(repo: Path) -> Path:
    """Return docs/brand when present, else assets/brand."""
    repo = Path(repo)
    preferred = repo / "docs" / "brand"
    if preferred.is_dir():
        return preferred
    return repo / "assets" / "brand"


def skills_root(repo: Path) -> Path:
    """Prefer harness_root/skills, else repo/skills."""
    repo = Path(repo)
    preferred = harness_root(repo) / "skills"
    if preferred.is_dir():
        return preferred
    return repo / "skills"


def references_root(repo: Path) -> Path:
    """Prefer harness_root/references, else repo/references."""
    repo = Path(repo)
    preferred = harness_root(repo) / "references"
    if preferred.is_dir():
        return preferred
    return repo / "references"
