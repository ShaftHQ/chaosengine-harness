---
name: owned-channel-comms
description: Use when writing or triaging posts, replies, or inbox threads on owned channels.
---

# Owned-channel communications

## Voice profiles

- Stored in `.chaos-engine-user/voice-profiles/<name>.json`.
- Each profile has `kind` (`personal` or `org`), pronoun rules, sign-off style,
  banned claims, language/dialect, and `channels` list.
- A draft MUST declare which voice profile it uses.
- Channel/voice mismatch blocks: if the channel is an org channel but the profile
  kind is `personal`, or the channel is not listed in the profile's channels,
  refuse to proceed until corrected.

## Post preflight

Run `scripts/preflight.py` on the exact final text before any send or schedule:

1. Owner confirmation hold per [`outbound-send.md`](../../harness/references/work-github-playbook.md#outbound-send).
2. Platform character caps — check against built-in limits.
3. Mixed RTL/LTR script and direction sanity check.
4. UTF-8 mojibake detection (double-encoded or mis-decoded text).
5. Leftover placeholder tokens (`<PLACEHOLDER>`, `{{...}}`, `[TODO]`, `TBD`).
6. Client-name scrub denylist + price check via `runtime.client_name_scrub`.

## Browser-input mechanics note

Web composers may:
- Drop line breaks on paste.
- Scramble RTL/bidi spans.
- Mangle emojis or UTF-8 characters.

Always verify rendered post text after paste before scheduling or publishing.

## Inbox triage

- Load `[inbox-triage](references/inbox-triage.md)` for inbox classification and response drafting.
- Never auto-send without explicit owner authority — see [`outbound-send.md`](../../harness/references/work-github-playbook.md#outbound-send).

## Privacy

- No owner or client data, secrets, or business names in shipped files.
- All per-owner voice data lives in `.chaos-engine-user/voice-profiles/`.
