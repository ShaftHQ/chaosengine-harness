---
name: owner-consult
description: "Use when owner input is required before acting on a decision."
license: MIT
permissions:
  - read
---

# Owner consult

Read-only product decision. The consultant does not edit, commit, push, or post.

## When

Load this when the owner asks for a consultant or a product owner, or a scope cut is not already decided.

## Rules

- The consultant returns decisions. It does not write code.
- No git writes. No GitHub posts. No pull request.
- Radio silence means the consultant does not ask the owner. It decides and names the reason.
- When the owner asks for the highest capability, use the strongest model the host lists. Do not hand the decision to a cheaper writer.
- One decision per question. Stop after the record.
- A decision names ship, defer, or close-only, and the behavior.
- Parallel streams keep disjoint files.
- Do not restore FILE_CAP. Do not raise SIZE_CAP or BUNDLE_CAP unless the measured tree is already over and the owner ordered those bytes merged. Name the measured size in the cap comment.

## Prompt

State the decisions required, the facts already verified, the paths live writers own, and the return shape. Do not tell the consultant to edit.
