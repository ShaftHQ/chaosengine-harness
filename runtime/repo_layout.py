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
    """Resolve a manifest under harness/manifests, then repo root."""
    repo = Path(repo)
    preferred = harness_root(repo) / "manifests" / name
    if preferred.is_file():
        return preferred
    return repo / name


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
