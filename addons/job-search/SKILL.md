---
name: job-search
description: Use when searching for a role, choosing the application channel (email, LinkedIn, or ATS), or drafting one application.
license: MIT
---

# Job search

One skill for finding roles, choosing a channel, and drafting one application. Send and share authority is [outbound-send.md](../../references/work-github-playbook.md#outbound-send).

**Applicant profile (private):** identity, education, experience counts, form defaults, cover-letter priorities, title exclusions, base country, remote rule, seniority targets, excluded regions, currency preferences, and tracker paths live in a **private per-user store**. Never copy them into this skill tree or its references.

Full evidence: [RETRO-job-search.md](references/RETRO-job-search.md) (attach the full detailed markdown to every ChaosEngine improvement PR that comes from a reflection — see [reflection](references/reflection.md)).

Before searching or drafting, run:

```bash
python3 .chaos-engine/tool.py retrieve --store graphify "job search guest API recruiter posts"
python3 .chaos-engine/tool.py retrieve --store mempalace "job search guest API recruiter posts"
```

Record `retrieve: used|skipped(<reason>)` on the receipt. Then run the one abstraction check ([check_abstraction.py](scripts/check_abstraction.py)):

```bash
python3 addons/job-search/scripts/check_abstraction.py
```

## Search

Load this section when the deliverable is **find job openings** (guest jobs API, recruiter posts, external apply URLs) before any apply/draft work. Hand a ready role to [Apply](#apply).

### Process

1. **Two-channel discovery**
   - **Channel A — guest jobs API seed:** LinkedIn guest endpoint
     `jobs-guest/jobs/api/seeMoreJobPostings/search` with `f_WT=2` (remote)
     works without login. Treat it as a **seed list only**. The remote flag
     usually means remote *within the posting's country*; combine with the
     candidate's "outside home country" rule and filter early on **stated
     eligible countries**, not the remote flag alone.
   - **Channel B — recruiter posts:** email-apply and external-apply roles
     often live in hiring posts. Posts search results rarely expose stable
     permalinks. Open the poster's profile → **Activity → Posts**, then use
     **Copy link to post** for a `posts/{slug}-share-{id}` permalink. Store
     that permalink as the primary tracker URL; short links (for example
     lnkd.in) are secondary references only.
2. **Eligibility-first filter.** Extract nationality / residency / country-list
   lines **verbatim** into Fit Flags. Do not drop a role silently; mark it.
   Before adding a row, check the tracker for the same agency + contact + client
   to avoid double-apply on repeat postings.
3. **Verify work mode on the job page.** Listing cards and snippets can disagree
   with the current job page (for example "fully remote" vs "Hybrid, city").
   The job detail page — and ideally the employer's external apply page — is the
   source of truth. Record work mode as `unverified` when sources disagree; never
   claim remote eligibility in the tracker or a later cover letter until the
   employer page confirms it.
4. **Browser scroll: End / Page Down, never wheel loops.** On infinite feeds and
   search results, repeated mouse-wheel scroll hangs the remote desktop browser
   (heavy DOM + lazy load). Prefer the `End` key or `Page Down`, wait briefly,
   extract in batches. See [browser](references/browser.md).
5. **Share-profile apply dialog = write step.** Do not confirm it. Follow
   [approval-gate](references/approval-gate.md) and
   [outbound-send.md](../../references/work-github-playbook.md#outbound-send). Read the external URL
   without applying when the user has not approved the share.
6. **Tracker hygiene.** One row per opening: stable ID | status
   (Found / Applied / Not applied / ...) | source permalink | contact | apply
   method | fit flags. Add rows as Found at discovery; move to Applied only after
   an actual send/submit with read-back verification. **Read back after every
   write** to the tracker.
7. **Hand off to Apply** only for roles that pass eligibility and verified
   work mode and that the user wants drafted or submitted. The apply procedure
   and the send rule live in [Apply](#apply), not in search.

Detail cards: [channels](references/channels.md),
[browser](references/browser.md), [approval-gate](references/approval-gate.md),
[tracker](references/tracker.md), [gate](references/gate.md),
[lessons](references/lessons.md), [reflection](references/reflection.md),
[RETRO-job-search.md](references/RETRO-job-search.md).

### Search hard rules

- Never confirm a LinkedIn share-profile dialog without explicit user approval.
- Never wheel-scroll-loop LinkedIn feeds; use End / Page Down.
- Never invent eligibility or remote status; quote Fit Flags; mark unverified.
- Never put applicant identity, contacts, employers, or personal stats into this
  skill tree; private per-user store only.
- Before claiming this skill tree is clean, run [check_abstraction.py](scripts/check_abstraction.py).

## Channels

This section only routes the channel. Research, the gate, and the draft are [Apply](#apply). Finding and ranking openings is [Search](#search).

Apply through whichever route the posting offers. Email, LinkedIn, and web forms are all in scope. Do not drop a fitting role because it has no email.

### Route

| Route | Do |
| --- | --- |
| `email` | CV attached, to an address printed on the official posting or careers page only. The send rule is outbound-send. |
| `linkedin` | Prefer Easy Apply. Read the resume file name and date LinkedIn will attach and use the current CV. A recruiter or hiring-manager note uses the reviewed text word for word. |
| `form` | Open the posting in the browser the user chose, or the host's own browser. Fill from the user's form answers and upload the CV. Salary and demographic answers come only from facts the user gave. Leave optional demographic fields at "prefer not to say" or blank unless the user chose an answer. Screenshot the filled form, then submit only when the send rule allows that form. Capture the confirmation page. |

A sign-in, captcha, one-time code, or new ATS account that needs the user is one step for them. Do the rest of the batch and come back. Do not restart the user's browser. Open a new tab. Do not prescribe an OS input API. A run stays on local tools unless the user approves a named cloud agent or an extra machine.

### Log

One tracker row per application: id, company, role, remote terms, route, recipient or URL, date and time in the user's zone, source URL, message id or confirmation text, and status. Keep a dated checkpoint of what went out, the shortfall, and blocked items. Report each application with its proof.

### Guardrails

- Never invent qualifications, postings, salaries, or deadlines. Never put secrets, client names, prices, or trainee data in outbound text.
- Do not re-apply through a channel already on the tracker. A different channel for the same role is fine when the user wants every channel used.
- One submit per form. If a submit looks like it failed, check for a confirmation or email before a retry.
- Never use AI-written answers where the posting forbids them. Ask the user for their own words.

## Apply

Load this section when the deliverable is **apply for a job** (email a recruiter, ATS form, Easy Apply, or similar). Default is draft only. The 13-step procedure is [references/apply-steps.md](references/apply-steps.md).

### Decide

| Question | Move |
| --- | --- |
| No standing send permission for this channel | Draft only. Stop before send. |
| The permission names the channel class | Send only after the shared gate passes on the exact final text. |
| A form, share, or publish the permission did not name | Ask first. |
| A hiring quiz or answer-on-your-own assessment | Person-only. Do not sit it. See the [ethics card](../../companions/ethics-card.md). |
| Two identical ATS verification errors | Stop. Draft the next channel. |

### Iron rules

- Distinct contacts or channels are separate drafts. A draft-scope order is not a send permission.
- Two independent reviewers each record PASS on the exact final text, and neither is the writer. A review sign-off is not a send license.
- Read the Sent folder back after a send. Search Sent before any resend.
- Never invent achievements, features, or metrics. Never put applicant names, emails, phones, employers, or personal stats into this skill tree.
- The ledger is a cache. Read the tracker back after every write.
- Run [check_abstraction.py](scripts/check_abstraction.py) before claiming this skill tree is clean.

Detail cards: [research](references/research.md), [template](references/template.md), [gate](references/gate.md), [lessons](references/lessons.md).
