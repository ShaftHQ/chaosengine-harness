#!/usr/bin/env python3
"""Consent stop for a CDP attach to a default browser profile.

The conduct table lives in references/ethical-conduct.md. This module is the
one mechanical deny: remote debugging against a default Chrome profile.
A fresh empty profile, method-only wording, and ordinary public curl stay allowed.
"""

from __future__ import annotations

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




_REMOTE = _LazyPattern(
    r"(?:--remote-debugging-port(?:\s*=\s*|\s+)\d+"
    r"|--remote-debugging-pipe\b"
    r"|--remote-debugging-address\b)",
    re.IGNORECASE,
)
_USER_DATA_FLAG = _LazyPattern(r"--user-data-dir(?:\s*=\s*|\s+)", re.IGNORECASE)
_DEFAULT_PROFILE = _LazyPattern(
    r"(?:\.config/google-chrome\b"
    r"|application support/google/chrome\b"
    r"|google/chrome/user data\b"
    r"|chrome/user data\b)",
    re.IGNORECASE,
)
PERSONAL_PROFILE_DENIAL = (
    "ChaosEngine refused personal-profile attach: remote debugging targets a "
    "default browser profile. Launch a fresh empty profile instead."
)
REMAKE_DENIAL = (
    "ChaosEngine refused third-party remake until owner confirmation of rights, "
    "or until the source is ours."
)
REA_VIDEO_DENIAL = (
    "ChaosEngine refused installing JuneYaooo/rea-video. Do not install or vendor it."
)
_REA_VIDEO = _LazyPattern(r"juneyaooo/rea-video", re.IGNORECASE)
_METHOD_ONLY = _LazyPattern(r"method-only", re.IGNORECASE)
_OWN_CAPTURE = _LazyPattern(
    r"\b(?:own[- ]capture|my own capture|our capture|source is ours)\b",
    re.IGNORECASE,
)
_REMAKE = _LazyPattern(
    r"\b(?:remake|recreate|re-create)\b|\bclosely\s+copy\b|\bclose[- ]copy\b",
    re.IGNORECASE,
)


def consent_text_reason(text: str) -> str:
    """Deny a third-party remake and any install of JuneYaooo/rea-video.

    Method-only text analysis and an own-capture request stay allowed.
    """
    body = str(text or "")
    folded = body.casefold()
    if not any(
        token in folded
        for token in ("rea-video", "remake", "recreate", "re-create", "copy", "method-only", "capture")
    ):
        return ""
    if _REA_VIDEO.search(body):
        return REA_VIDEO_DENIAL
    if _METHOD_ONLY.search(body):
        return ""
    if _OWN_CAPTURE.search(body):
        return ""
    if _REMAKE.search(body):
        return REMAKE_DENIAL
    return ""


def consent_command_reason(command: str) -> str:
    """Deny a CDP or remote-debugging attach to a default browser profile."""
    text = str(command or "")
    if "remote-debugging" not in text.casefold():
        return ""
    if not _REMOTE.search(text):
        return ""
    found, directory = _last_user_data_dir(text)
    if found:
        directory = directory.strip().strip("\"'").replace("\\", "/")
        if directory and not _DEFAULT_PROFILE.search(directory):
            return ""
    return PERSONAL_PROFILE_DENIAL


def _last_user_data_dir(text: str) -> tuple[bool, str]:
    """Last --user-data-dir, keeping quoted paths that contain spaces.

    An unmatched quote is a default-profile deny (found, empty path).
    """
    last: str | None = None
    for match in _USER_DATA_FLAG.finditer(text):
        rest = text[match.end():]
        if rest.startswith(("'", '"')):
            quote = rest[0]
            end = rest.find(quote, 1)
            if end < 0:
                return True, ""
            last = rest[1:end]
            continue
        token = re.match(r"\S+", rest)
        last = token.group(0) if token else ""
    if last is None:
        return False, ""
    return True, last
