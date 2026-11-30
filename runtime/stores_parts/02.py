"""Project MemPalace config aligned to the palace that is already on disk.

The installer writes ``chaos-engine/mempalace-config/config.json`` next to the
shared git dir. ``tool.py retrieve`` points ``MEMPALACE_CONFIG_DIR`` there.
The embedder in that file is the palace identity (MiniLM unless the drawers
were built with another model). This module never switches a palace onto
EmbeddingGemma 2 and never downloads a model.
"""

from __future__ import annotations

import json
import os
import sqlite3
from pathlib import Path

PALACE_EMBEDDERS = frozenset(
    {"minilm", "embeddinggemma", "embeddinggemma2", "openai-compat"}
)
_DRAWERS_KEY = "embedder_model:mempalace_drawers"


def mempalace_project_config_dir(cwd: Path) -> Path:
    """Directory retrieve exports as ``MEMPALACE_CONFIG_DIR``."""
    common = resolve_common_dir(cwd)
    if common is not None:
        return common / "chaos-engine" / "mempalace-config"
    return Path(cwd).resolve() / "chaos-engine" / "mempalace-config"


def palace_embedder_identity(palace: Path) -> str | None:
    """Embedder recorded on the drawers collection, or None when it is absent."""
    database = Path(palace) / "sqlite_exact.sqlite3"
    if not database.is_file():
        return None
    try:
        connection = sqlite3.connect(f"{database.resolve().as_uri()}?mode=ro", uri=True)
    except sqlite3.Error:
        return None
    try:
        try:
            rows = connection.execute(
                "SELECT key, value FROM meta WHERE key LIKE 'embedder_model:%'"
            ).fetchall()
        except sqlite3.Error:
            return None
    finally:
        connection.close()
    found: dict[str, str] = {}
    for key, value in rows:
        text = str(value or "").strip().lower()
        if text:
            found[str(key)] = text
    chosen = found.get(_DRAWERS_KEY) or next(iter(found.values()), "")
    if chosen not in PALACE_EMBEDDERS:
        return None
    return chosen


def _read_config(path: Path) -> dict[str, object]:
    try:
        loaded = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError):
        return {}
    return loaded if isinstance(loaded, dict) else {}


def ensure_mempalace_project_config(cwd: Path) -> dict[str, object]:
    """Write backend and embedder so they match the palace. Palace identity wins.

    A missing palace keeps MiniLM, which is the model MemPalace uses until a
    palace records another identity. An existing ``embedding_model`` that names
    a different model is replaced. Other keys are left in place.
    """
    palace = resolve_palace(cwd)
    identity = palace_embedder_identity(palace) or "minilm"
    directory = mempalace_project_config_dir(cwd)
    path = directory / "config.json"
    if path.is_symlink():
        return {"status": "skipped", "reason": "config-symlink", "embeddingModel": identity}
    current = _read_config(path) if path.is_file() else {}
    updated = dict(current)
    updated["backend"] = PALACE_BACKEND
    updated["embedding_model"] = identity
    if path.is_file() and updated == current:
        return {"status": "aligned", "embeddingModel": identity, "wrote": False}
    directory.mkdir(parents=True, exist_ok=True)
    temporary = directory / f".config.json.{os.getpid()}.tmp"
    temporary.write_text(json.dumps(updated, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    os.replace(temporary, path)
    return {"status": "aligned", "embeddingModel": identity, "wrote": True}


def mempalace_config_gap(cwd: Path) -> str | None:
    """``missing`` or ``disagree`` when the project config does not match the palace.

    No palace identity yet is not a gap: install has not recorded an embedder.
    """
    identity = palace_embedder_identity(resolve_palace(cwd))
    if identity is None:
        return None
    path = mempalace_project_config_dir(cwd) / "config.json"
    if path.is_symlink() or not path.is_file():
        return "missing"
    loaded = _read_config(path)
    backend = str(loaded.get("backend") or "").strip().lower()
    model = str(loaded.get("embedding_model") or "").strip().lower()
    if backend != PALACE_BACKEND or model != identity:
        return "disagree"
    return None
