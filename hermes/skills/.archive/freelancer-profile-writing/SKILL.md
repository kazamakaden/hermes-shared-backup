---
name: freelancer-profile-writing
description: "Marketplace profiles written from verified self-evidence."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [Profile, Freelance, Marketplace, Thai, Copywriting, Evidence]
    category: productivity
    related_skills: [blocked-page-recovery, grounded-citations, content-prompt-briefs]
---

# Freelancer / Marketplace Profile Writing

Building a seller profile (fastwork, Upwork, LinkedIn-services, a page's "About")
from what the person has ACTUALLY done. The deliverable is copy-ready text in
their voice, every claim traceable to something you read, and an explicit
`[placeholder]` wherever evidence is missing.

**The failure mode is invention.** Profiles are judged on clients, numbers and
results, so the temptation is to fill those slots with plausible names and
figures. One invented client destroys the whole document — the user has to hunt
it down. A `[placeholder]` costs them ten seconds and keeps the profile honest.

## When to Use

- The user asks for a profile, "About" section, seller page or service listing
  for a marketplace (fastwork, Upwork, Fiverr) or a business page.
- The user says "write my profile from what you already know about me" — you
  must still go read their own channels before writing.
- You are converting real work history into portfolio entries, services, tags
  or pricing copy.

Do not use it for a single marketing post or caption (use
`content-prompt-briefs`) or for a CV with citations to outside sources (use
`grounded-citations`).

## Non-negotiables

- **Every fact comes from a source you loaded this session** — the user's own
  profile page, portfolio/resume site, or their past conversations and memory.
  If you did not read it, it does not go in.
- **No invented clients, numbers, testimonials or results.** Not even
  "approximately". No "20+ happy customers".
- **Never inflate age, tenure or seniority — not even when the user proposes it.**
  When they say "I'll claim 22–24" or "say I have three years", refuse and give
  the mechanism, not a lecture: marketplace identity checks and payout accounts
  must match the ID card, so a false age surfaces exactly when money is about to
  move, and the account can be frozen after the work is delivered. Offer the true
  line that *reads* mature instead — current study level + "working since high
  school" + the concrete counts (years of family-business responsibility, an
  internship that shipped real print work, N clips). And never open the profile
  with "student, N years old": evidence first, age only if asked.
- **Label the role correctly.** A family business is `family business`, an
  internship is `internship`, a student-committee post is an
  `organisational role`. None of them is a client — say so in the profile, or
  the user gets caught out in an interview.
- **Prices are proposals, not facts.** Starting prices and delivery times are
  the seller's decision: present them clearly as your suggestion ("เริ่มต้น
  ฿500 — ปรับได้") and never dress them as market data. Reuse ranges already
  discussed in past sessions rather than inventing a new ladder.
- **Ask one question, then stop asking.** When the user hands you a channel to
  research, ask exactly that and nothing else — explaining in one or two
  sentences WHY you want it (so you can pick real work and match their voice),
  and offering an explicit `skip` route. A second question is a workflow
  correction waiting to happen.
- **Language follows the user.** For a Thai-speaking user write Thai first and
  the English version alongside; they pick per part, not one translation blob.

## Procedure

① **Read the source they gave you.** Social links are usually login-walled: go
straight to the mobile subdomain and read bio, work/education, pinned post and
content counts (see `blocked-page-recovery` → "Login-walled profiles").
`m.facebook.com/<handle>` renders the bio, intro card, work/education and the
Photos/Reels counts without a login, and `/about` adds the work-and-education
block, while `mbasic` bounces straight to the login form — expect individual
posts and albums to stay gated, so report counts rather than claiming you read
the feed. Chase any pinned/self-linked portfolio or resume site, and click
through its section tabs — a JS resume renders one section at a time.

② **Write the evidence list first, in plain lines**, before any prose. Name,
location, contact, education, each role with its duration and what they
literally did, tools they actually use, content volume (reel/photo counts),
anything they shipped and can link. Everything not on this list becomes a
placeholder.

③ **Choose the 2–3 services the evidence supports**, strongest first — pick the
  ones where you can point at a delivered artefact, not the ones that sound most
profitable. Each service needs a title, three concrete inclusions, a delivery
time and a starting price.

④ **Build the portfolio list from real artefacts, strongest first.** Captions
are one line, describing what the piece IS and what it proves. Where the piece
exists but the file/link does not, keep the entry and mark the asset
  `[placeholder: รูป/ลิงก์]` — never drop a real piece, never illustrate it with
stock.

⑤ **Name the cover explicitly.** Pick the piece that answers the buyer's biggest
fear (for print work: that it prints wrong; for video: that it looks amateur).
Give one fallback for when the ideal asset is missing.

⑥ **Verify the constrained fields with code, not by eye.** Headlines and bios
have hard limits (60 chars for a fastwork headline); Thai characters count one
each but are easy to miscount. Run `len()` on every candidate and print it.

⑦ **Deliver the fixed output order**, both languages per part: display name +
headline · about · skills/tags (8–12 searchable keywords) · services ·
portfolio + cover · clients · placeholder list · platform checklist in the
order to fill it in.

⑧ **Close with the honesty note.** One short line on what you could actually
see (public bio, resume site) versus what was gated (the feed behind a login)
so the user knows which parts rest on thin evidence.

## Delivery on chat platforms

A full bilingual profile is 10–16k characters; Discord caps a message at 2000.
Write the complete document to a file, attach it with `MEDIA:/abs/path.md`, and
put a condensed but complete version (every part, every placeholder, the
checklist) in the chat itself. Do not rely on automatic splitting for the
primary deliverable — one truncated message loses the middle of the document.

## Pitfalls

- **Listing the user's own idea as delivered work.** Ideas you proposed in an
  earlier session (a bot, an automation, a subscription service) are not
  portfolio pieces until they exist. Use them as service offerings at most.
- **Selling a skill the evidence does not show.** A tool name on a resume means
  they can open it, not that they have shipped with it; phrase as "ทำงานด้วย X"
  rather than claiming outcomes you cannot cite.
- **Sloppy identity fields.** Two different surnames on Facebook vs. the resume
  is a real blocker for payouts and ID checks — surface it as a placeholder the
  user must settle, and point out that the payout account name must match their
  ID card.
- **A profile with no portfolio links reads like an empty CV.** Every portfolio
  line needs either a working link or an explicit `[placeholder]` for the asset,
  and the checklist must include uploading it.
- **Filler adjectives instead of facts.** "Creative, passionate, hard-working"
  is noise; "ตั้ง CMYK และระยะตัดให้พิมพ์ได้จริง" is the reason a buyer messages.
  No superlatives without a number behind them.

## When they ask for a verdict on themselves

"Does this show talent or just hard work?", "I'm 19 — how is this possible?" is a
request for an honest read, not applause. Answer from the evidence list in two
columns and keep them separate:

- **Proves skill** — artefacts they shipped and can link: a self-built bilingual
  site deployed and live, a print job where CMYK/bleed were handled correctly,
  sustained content volume (N clips on a page).
- **Proves reliability only** — long service in a family business, volunteering,
  internships, event shooting. These show they turn up and finish; they are not a
  claim about craft, and saying so is the useful part.

Then name the gap in one line: with no paying client and no measured before/after,
the profile sells work habits rather than outcomes — and give the single cheapest
action that closes it (one spec job made for a real local shop, one clip measured
before/after). Apply the same honesty to the tooling: assembling existing models
and writing the operating rules is system design/operations, not "built an AI",
and a practitioner spots the difference in one question.

## Platform checklist shape (fastwork-style)

Sign up → verify email + SMS-capable phone → profile photo → display name and
headline → about → skills tags → create each service with price + delivery →
upload portfolio and set the cover → clients/experience → payout account →
response time and availability → review the profile in buyer view → publish.
