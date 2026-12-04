#!/usr/bin/env python3
"""Read-only context-window detection & small-window budget policy (#495 REQ-1).

Detection order (read-only; never mutates host config or server state):
1. ``CHAOS_ENGINE_CONTEXT_WINDOW`` env var
2. Host config (``limit.context`` / ``limit.input`` in OpenCode JSON/JSONC)
3. Loopback ``/props`` ``n_ctx`` (when ``CHAOS_ENGINE_LOOPBACK_URL`` is set on loopback)
4. Unknown (mode off + 1-line hint)
"""

from __future__ import annotations

import json
import os
import re
from collections.abc import Mapping
from pathlib import Path
from typing import Any

DEFAULT_SMALL_WINDOW_THRESHOLD = 256000
LOOPBACK_HOSTS = frozenset({"127.0.0.1", "localhost", "::1"})
_JSONC_LINE_COMMENT = re.compile(r"(?m)(^|[^:\\])//[^\n]*")
_JSONC_BLOCK_COMMENT = re.compile(r"/\*.*?\*/", re.DOTALL)


def _positive_int(value: object) -> int | None:
    if isinstance(value, bool):
        return None
    try:
        parsed = int(str(value).strip())
    except (TypeError, ValueError):
        return None
    return parsed if parsed > 0 else None


def small_window_threshold(environ: Mapping[str, str] | None = None) -> int:
    env = os.environ if environ is None else environ
    parsed = _positive_int(env.get("CHAOS_ENGINE_SMALL_WINDOW_THRESHOLD"))
    return parsed if parsed is not None else DEFAULT_SMALL_WINDOW_THRESHOLD


def _parse_json_lenient(text: str) -> Any:
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        cleaned = _JSONC_BLOCK_COMMENT.sub("", text)
        cleaned = _JSONC_LINE_COMMENT.sub(r"\1", cleaned)
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            return None


def _extract_limit_tokens(node: object) -> int | None:
    """Recursively pick the smallest positive limit.context or limit.input."""
    found: list[int] = []

    def walk(obj: object) -> None:
        if isinstance(obj, dict):
            limit = obj.get("limit")
            if isinstance(limit, dict):
                for key in ("context", "input"):
                    val = _positive_int(limit.get(key))
                    if val is not None:
                        found.append(val)
            for value in obj.values():
                walk(value)
        elif isinstance(obj, list):
            for item in obj:
                walk(item)

    walk(node)
    return min(found) if found else None


def _is_opencode_host(environ: Mapping[str, str]) -> bool:
    host = str(environ.get("CHAOS_ENGINE_HOST") or "").strip().casefold()
    if host == "opencode":
        return True
    return any(
        bool(str(environ.get(k) or "").strip())
        for k in ("OPENCODE", "OPENCODE_CONFIG", "OPENCODE_CONFIG_CONTENT", "OPENCODE_PID")
    )


def _host_config_candidates(project: Path | None, environ: Mapping[str, str]) -> list[Path]:
    explicit = str(environ.get("CHAOS_ENGINE_HOST_CONFIG") or "").strip()
    if explicit:
        return [Path(explicit).expanduser()]
    candidates: list[Path] = []
    if project is not None:
        for name in ("opencode.json", "opencode.jsonc", ".opencode/opencode.json"):
            candidates.append(project / name)
    if _is_opencode_host(environ):
        inline_cfg = str(environ.get("OPENCODE_CONFIG_CONTENT") or "").strip()
        explicit_cfg = str(environ.get("OPENCODE_CONFIG") or "").strip()
        if explicit_cfg:
            candidates.append(Path(explicit_cfg).expanduser())
        home = str(environ.get("HOME") or environ.get("USERPROFILE") or "").strip()
        base_home = Path(home).expanduser() if home else Path(os.path.expanduser("~"))
        xdg = str(environ.get("XDG_CONFIG_HOME") or "").strip()
        cfg_root = Path(xdg).expanduser() if xdg else (base_home / ".config")
        for name in ("opencode.json", "opencode.jsonc"):
            candidates.append(cfg_root / "opencode" / name)
        _ = inline_cfg
    return candidates


def _detect_from_host_config(project: Path | None, environ: Mapping[str, str]) -> int | None:
    if _is_opencode_host(environ):
        inline_cfg = str(environ.get("OPENCODE_CONFIG_CONTENT") or "").strip()
        if inline_cfg:
            tokens = _extract_limit_tokens(_parse_json_lenient(inline_cfg))
            if tokens is not None:
                return tokens
    for path in _host_config_candidates(project, environ):
        if not path.is_file():
            continue
        try:
            parsed = _parse_json_lenient(path.read_text(encoding="utf-8"))
        except OSError:
            continue
        tokens = _extract_limit_tokens(parsed)
        if tokens is not None:
            return tokens
    return None


def is_loopback_http_url(url: str) -> bool:
    from urllib.parse import urlsplit

    parsed = urlsplit(url)
    if parsed.scheme != "http" or parsed.username or parsed.password:
        return False
    host = (parsed.hostname or "").lower()
    return host in LOOPBACK_HOSTS


def _props_url_from_base(base: str) -> str | None:
    raw = base.strip().rstrip("/")
    if not raw or not is_loopback_http_url(raw):
        return None
    if raw.endswith("/v1"):
        raw = raw[:-3]
    if raw.endswith("/props"):
        return raw
    return raw + "/props"


def _detect_from_loopback_props(environ: Mapping[str, str]) -> int | None:
    base = str(environ.get("CHAOS_ENGINE_LOOPBACK_URL") or "").strip()
    if not base:
        return None
    url = _props_url_from_base(base)
    if url is None:
        return None
    import urllib.error
    import urllib.request

    req = urllib.request.Request(url, method="GET", headers={"Accept": "application/json"})
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with opener.open(req, timeout=0.5) as resp:
            payload = json.loads(resp.read(65536).decode("utf-8", errors="replace"))
    except (OSError, urllib.error.URLError, json.JSONDecodeError, ValueError):
        return None
    if not isinstance(payload, dict):
        return None
    # llama-server /props exposes default_generation_settings.n_ctx or top-level n_ctx.
    n_ctx = _positive_int(payload.get("n_ctx"))
    if n_ctx is not None:
        return n_ctx
    dgs = payload.get("default_generation_settings")
    if isinstance(dgs, dict):
        return _positive_int(dgs.get("n_ctx"))
    return None


def detect_context_budget(
    project: Path | None = None,
    *,
    environ: Mapping[str, str] | None = None,
) -> dict[str, object]:
    """Return read-only detection state: ``enabled``, ``window``, ``threshold``, ``source``, ``line``."""
    env = os.environ if environ is None else environ
    threshold = small_window_threshold(env)
    window = _positive_int(env.get("CHAOS_ENGINE_CONTEXT_WINDOW"))
    source = "env" if window is not None else ""
    if window is None:
        window = _detect_from_host_config(project, env)
        if window is not None:
            source = "host-config"
    if window is None:
        window = _detect_from_loopback_props(env)
        if window is not None:
            source = "loopback"
    if window is None:
        return {
            "enabled": False,
            "window": None,
            "threshold": threshold,
            "source": "unknown",
            "line": "context-budget: off (unknown window; set CHAOS_ENGINE_CONTEXT_WINDOW)",
        }
    enabled = window < threshold
    state = "on" if enabled else "off"
    return {
        "enabled": enabled,
        "window": window,
        "threshold": threshold,
        "source": source,
        "line": f"context-budget: {state} (window {window}, source {source})",
    }


def effective_token_budget(
    budget_info: Mapping[str, object],
    environ: Mapping[str, str] | None = None,
) -> tuple[str, bool]:
    """Return ``(token_budget_mode, overridden)`` prioritizing explicit env over small-window."""
    env = os.environ if environ is None else environ
    raw = str(env.get("CHAOS_ENGINE_TOKEN_BUDGET") or "").strip().casefold().replace("_", "-")
    aliases = {"lean": "ultra-lean", "ultra": "ultra-lean", "default": "balanced"}
    if raw:
        normalized = aliases.get(raw, raw)
        if normalized in {"ultra-lean", "balanced", "deep"}:
            return normalized, True
    if budget_info.get("enabled"):
        return "ultra-lean", False
    return "balanced", False


def protected_truth_block(identity_text: str) -> str:
    """Extract the verbatim Identity Truth anchor block from ``identity.md``."""
    start_marker = "<!-- CHAOSENGINE-IDENTITY-TRUTH:START -->"
    end_marker = "<!-- CHAOSENGINE-IDENTITY-TRUTH:END -->"
    start = identity_text.find(start_marker)
    end = identity_text.find(end_marker)
    if start != -1 and end != -1 and end >= start:
        return identity_text[start : end + len(end_marker)]
    return identity_text.strip()


def small_entry_bundle(
    installed_root: Path,
    budget_info: Mapping[str, object],
    retrieve_footer: str,
) -> str:
    """Compact entry bundle (<1,200 tokens) preserving exact safety blocks (#495 REQ-1)."""
    parts: list[str] = []
    try:
        from repo_layout import harness_root as _harness_root
    except ImportError:
        from runtime.repo_layout import harness_root as _harness_root
    identity_path = _harness_root(installed_root) / "identity.md"
    if not identity_path.is_file():
        identity_path = installed_root / "identity.md"
    if identity_path.is_file():
        parts.append(
            "<!-- identity.md -->\n"
            + protected_truth_block(identity_path.read_text(encoding="utf-8"))
            + "\n"
        )
    for relative in ("companions/ethics-card.md", "companions/micro-worker.md"):
        path = _harness_root(installed_root) / relative
        if not path.is_file():
            path = installed_root / relative
        if path.is_file():
            parts.append(f"<!-- {relative} -->\n{path.read_text(encoding='utf-8').strip()}\n")
    mode, overridden = effective_token_budget(budget_info)
    suffix = " (explicit CHAOS_ENGINE_TOKEN_BUDGET override)" if overridden else ""
    parts.append(str(budget_info.get("line") or "context-budget: on"))
    parts.append(f"Token budget: {mode}{suffix}")
    parts.append(retrieve_footer)
    return "\n".join(parts)


def entry_budget_footer(budget_info: Mapping[str, object]) -> list[str]:
    """Return standard footer lines for full entry output (#495 REQ-1)."""
    mode, overridden = effective_token_budget(budget_info)
    lines = [str(budget_info.get("line") or "context-budget: off")]
    if overridden:
        lines.append(f"Token budget: {mode} (explicit CHAOS_ENGINE_TOKEN_BUDGET override)")
    return lines


