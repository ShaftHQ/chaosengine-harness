"""Post preflight for owned-channel communications.

Checks platform caps, voice-profile mismatches, placeholders, client-name
scrub denylist, prices, UTF-8 mojibake, and mixed RTL/LTR direction.

Stdlib only — zero network or subprocess send paths.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Iterable

PLATFORM_CAPS: dict[str, int] = {
    "linkedin": 3000,
    "x": 280,
    "facebook": 63206,
    "instagram": 2200,
    "youtube_description": 5000,
    "newsletter": 0,  # no hard cap — depends on provider
}


def detect_mojibake(text: str) -> list[str]:
    """Detect double-encoded or mis-decoded UTF-8 in *text*.

    Catches U+FFFD replacement characters and sequences that look like UTF-8
    bytes decoded as Latin-1 / cp1252 (e.g. ``cafÃ©`` instead of ``cafe``).
    """
    findings: list[str] = []

    # 1. Replacement character is always a red flag.
    if "\ufffd" in text:
        findings.append("utf8-mojibake: U+FFFD replacement character found")

    # 2. Typical mojibake sequences: common UTF-8 multibyte chars decoded as
    #    Latin-1 produce recognizable patterns like Ã, Â, Ø, Ù, â€™,
    #    f0a5 (emoji start bytes), etc.
    #    We try re-decoding the text as latin-1 back to bytes and see if those
    #    bytes form valid UTF-8.  If so, the original was likely double-encoded.
    #    Only trigger when text contains non-ASCII chars — pure ASCII will
    #    always round-trip through latin-1→UTF-8 harmlessly.
    has_non_ascii = any(ord(ch) > 127 for ch in text)
    if has_non_ascii:
        try:
            raw = text.encode("latin-1")
            raw.decode("utf-8")
            findings.append("utf8-mojibake: text appears to be UTF-8 decoded as latin-1 (re-encodable)")
        except (UnicodeDecodeError, UnicodeEncodeError):
            pass

    return findings


def _has_rtl(text: str) -> bool:
    """Return True if *text* contains any RTL characters."""
    rtl_ranges = [
        (0x0590, 0x08FF),  # Hebrew + Arabic + general Arabic block
        (0xFB50, 0xFDFD),  # Arabic presentation forms
        (0xFE70, 0xFEFF),  # Arabic presentation forms-b
    ]
    for ch in text:
        cp = ord(ch)
        for lo, hi in rtl_ranges:
            if lo <= cp <= hi:
                return True
    return False


def _has_ltr(text: str) -> bool:
    """Return True if *text* contains any LTR (non-whitespace C1) characters."""
    has_ltr = False
    for ch in text:
        if ch.isspace():
            continue
        cp = ord(ch)
        # Basic Latin, Latin-1 Supplement, etc. are LTR.
        if cp < 0x0600:
            has_ltr = True
    return has_ltr


def detect_mixed_rtl_ltr(text: str) -> list[str]:
    """Return findings when text mixes RTL and LTR scripts."""
    if _has_rtl(text) and _has_ltr(text):
        return ["rtl-ltr-direction: mixed RTL and LTR scripts detected"]
    return []


def validate_voice_profile(
    profile: dict,
    *,
    channel: str,
    draft_text: str = "",
) -> list[str]:
    """Validate *profile* against *channel* and *draft_text*.

    Returns a list of finding strings (empty == valid).
    """
    findings: list[str] = []

    kind = profile.get("kind", "")
    if kind not in ("personal", "org"):
        findings.append(f"voice-profile-invalid-kind: expected 'personal' or 'org', got {kind!r}")

    channels = profile.get("channels", [])
    is_org_channel = channel.startswith("org:") or any(
        ch.startswith("org:") for ch in channels
    )

    # personal profile on org channel → mismatch
    if kind == "personal" and is_org_channel:
        findings.append("voice-profile-mismatch: personal profile used on org channel")

    # channel not in declared channels → mismatch
    bare = channel.removeprefix("org:")
    if bare not in channels and channel not in channels:
        findings.append("voice-profile-mismatch: channel not listed in profile channels")

    # Pronoun mismatch check
    pronouns = profile.get("pronouns", "")
    if pronouns == "i" and draft_text:
        # Personal 'I' should not appear with plural org indicators
        has_we = bool(re.search(r"\bwe\b|\bour\b|\bours\b", draft_text, re.IGNORECASE))
        has_i = bool(re.search(r"\bi\b|\bmy\b|\bi'm\b|\bi've\b", draft_text, re.IGNORECASE))
        if has_we and has_i:
            findings.append("voice-profile-pronoun-mismatch: mixed 'I' and 'we' in draft")

    # Banned claims check
    banned = profile.get("banned_claims", [])
    for claim in banned:
        if claim.lower() in (draft_text or "").lower():
            findings.append(f"voice-profile-banned-claim: '{claim}' found in draft")

    return findings


def preflight_post(
    text: str,
    *,
    platform: str,
    voice_profile: dict,
    channel: str,
    denylist: Iterable[str] = (),
    allow_prices: bool = False,
    project_root: Path | None = None,
) -> dict:
    """Run the full preflight on *text* for the given platform/profile/channel.

    Returns ``{"status": "PASS"|"FAIL", "findings": [...], "hold": "awaiting-owner"}``.
    """
    findings: list[dict] = []

    # 1. Voice profile mismatch
    vp_findings = validate_voice_profile(voice_profile, channel=channel, draft_text=text)
    for f in vp_findings:
        if "voice-profile-mismatch" in f or "voice-profile-invalid-kind" in f:
            findings.append({"code": "voice-profile-mismatch", "detail": f})

    # 2. Platform length cap
    cap = PLATFORM_CAPS.get(platform)
    if cap is not None and cap > 0 and len(text) > cap:
        findings.append({"code": "length-cap", "detail": f"platform '{platform}' cap is {cap}, text is {len(text)}"})

    # 3. Placeholder tokens
    placeholder_patterns = [
        r"<PLACEHOLDER>",
        r"\{\{.*?\}\}",
        r"\[TODO\]",
        r"\bTBD\b",
    ]
    for pat in placeholder_patterns:
        for m in re.finditer(pat, text, re.IGNORECASE):
            findings.append({"code": "placeholder-leftover", "detail": f"found '{m.group()}' at pos {m.start()}"})

    # 4. Client-name scrub denylist
    for token in denylist:
        if token.casefold() in text.casefold():
            findings.append({"code": "denylist-hit", "detail": f"denied marker '{token}' found"})

    # 5. Price check
    price_pattern = r"\$[\d,]+(?:\.\d{2})?\b"
    has_prices = bool(re.search(price_pattern, text))
    profile_allow = voice_profile.get("allow_prices", False)
    if has_prices and not allow_prices and not profile_allow:
        findings.append({"code": "disallowed-price", "detail": "prices found but not allowed"})

    # 6. Mojibake check
    mojibake_findings = detect_mojibake(text)
    for f in mojibake_findings:
        if "utf8-mojibake" in f:
            findings.append({"code": "utf8-mojibake", "detail": f})

    # 7. Mixed RTL/LTR direction sanity
    dir_findings = detect_mixed_rtl_ltr(text)
    for f in dir_findings:
        if "rtl-ltr-direction" in f:
            findings.append({"code": "rtl-ltr-direction", "detail": f})

    status = "PASS" if not findings else "FAIL"
    return {"status": status, "findings": findings, "hold": "awaiting-owner"}


def main(argv: list[str] | None = None) -> int:
    """CLI entry point."""
    parser = argparse.ArgumentParser(description="Post preflight for owned-channel comms")
    parser.add_argument("--text-file", type=Path, help="File containing the draft text")
    parser.add_argument("--platform", required=True, help="Platform name (e.g. x, linkedin)")
    parser.add_argument("--channel", required=True, help="Channel identifier")
    parser.add_argument("--profile-json", type=Path, help="Voice profile JSON file")
    parser.add_argument("--json", action="store_true", help="Output JSON")
    args = parser.parse_args(argv)

    text = ""
    if args.text_file:
        if args.text_file == Path("-"):
            text = sys.stdin.read()
        else:
            text = args.text_file.read_text(encoding="utf-8")
    else:
        text = sys.stdin.read()

    profile: dict = {}
    if args.profile_json:
        profile = json.loads(args.profile_json.read_text(encoding="utf-8"))

    result = preflight_post(
        text,
        platform=args.platform,
        voice_profile=profile,
        channel=args.channel,
    )

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"Status: {result['status']}")
        for f in result["findings"]:
            print(f"  [{f['code']}] {f['detail']}")
        print(f"Hold: {result['hold']}")

    return 1 if result["status"] == "FAIL" else 0


if __name__ == "__main__":
    raise SystemExit(main())
