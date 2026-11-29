#!/usr/bin/env python3
"""Consent stop for a CDP attach to a default browser profile.

The conduct table lives in references/ethical-conduct.md. This module is the
one mechanical deny: remote debugging against a default Chrome profile.
A fresh empty profile, method-only wording, and ordinary public curl stay allowed.
"""

from __future__ import annotations

import re


_REMOTE = re.compile(
    r"(?:--remote-debugging-port(?:\s*=\s*|\s+)\d+"
    r"|--remote-debugging-pipe\b"
    r"|--remote-debugging-address\b)",
    re.IGNORECASE,
)
_USER_DATA = re.compile(r"--user-data-dir(?:\s*=\s*|\s+)(\S+)", re.IGNORECASE)
_DEFAULT_PROFILE = re.compile(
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
_REA_VIDEO = re.compile(r"juneyaooo/rea-video", re.IGNORECASE)
_METHOD_ONLY = re.compile(r"method-only", re.IGNORECASE)
_OWN_CAPTURE = re.compile(
    r"\b(?:own[- ]capture|my own capture|our capture|source is ours)\b",
    re.IGNORECASE,
)
_REMAKE = re.compile(r"\bremake\b", re.IGNORECASE)
_THIRD_PARTY = re.compile(r"third[-\s]?party", re.IGNORECASE)


def consent_text_reason(text: str) -> str:
    """Deny a third-party remake and any install of JuneYaooo/rea-video.

    Method-only text analysis and an own-capture request stay allowed.
    """
    body = str(text or "")
    if _REA_VIDEO.search(body):
        return REA_VIDEO_DENIAL
    if _METHOD_ONLY.search(body):
        return ""
    if _OWN_CAPTURE.search(body):
        return ""
    if _REMAKE.search(body) and _THIRD_PARTY.search(body):
        return REMAKE_DENIAL
    return ""


def consent_command_reason(command: str) -> str:
    """Deny a CDP or remote-debugging attach to a default browser profile."""
    text = str(command or "")
    if not _REMOTE.search(text):
        return ""
    match = _USER_DATA.search(text)
    if match is not None:
        directory = match.group(1).strip("\"'").replace("\\", "/")
        if not _DEFAULT_PROFILE.search(directory):
            return ""
    return PERSONAL_PROFILE_DENIAL
