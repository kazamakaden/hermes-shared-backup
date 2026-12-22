---
name: social-analytics-review
description: "Use when analyzing page/social analytics screenshots."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [facebook, instagram, analytics, content-plan, thai, reports]
    related_skills: [thai-docx-report, data-analysis, google-workspace]
---

# Social / page analytics review

The user sends screenshots of a page dashboard (Facebook Professional Dashboard, IG/TikTok insights,
YouTube Studio) and wants "วิเคราะห์ให้หน่อย" — and usually, minutes later, the plan that follows from it.
The value is not restating the numbers, it is naming the one thing the numbers hide (a single viral post,
a conversion leak) and turning it into deliverables.

## When to Use

- The user sends dashboard screenshots (Facebook Professional Dashboard, IG/TikTok insights, YouTube Studio)
  with "วิเคราะห์ให้หน่อย" / "analyze this" and no further instruction.
- A page owner wants a content plan or a periodic performance report built from those numbers.
- A single post's numbers need explaining (why it spiked, why nobody followed).

Not for: scraping public profiles you have no login for (use `web-scraping`), or paid-ads dashboards you
were not given access to.

## Procedure

### 1. Get numbers you can defend before analyzing anything

- A phone photo of a monitor loses the small Thai labels under the big metrics first. Ask for a real
  capture (`Win+Shift+S`, or the platform's export) *while* analyzing what is legible — never block.
- Read what you can: see `references/metrics-and-benchmarks.md` for the PIL crop/upscale recipe and the
  Thai metric glossary.
- **Never guess a metric label.** Report the number with "ป้ายชื่ออ่านไม่ชัด" and move it into the report's
  limitations section. Mislabeling (e.g. calling 3-second views "engagement") flips the whole diagnosis.
- Sanity-check the screen before trusting it: which tab/date range is selected, is it one post or the page,
  cumulative or per-day.

### 2. Compute rates, not raw numbers

Run the arithmetic through `execute_code`, never in your head (`execute_code` also keeps the numbers you
quote identical to the ones you checked). Minimum set: engagement/views, engagement/viewers,
views per viewer, and each action's share of engagement. Formulas and benchmark bands live in the
reference file.

### 3. Diagnose the shape, then the leak

- Growth of +1,000% or more plus one spike day = **one viral item on a flat base**. Say what the base was
  (`views ÷ (1+growth)`) so the user sees the real trajectory, not the percentage.
- A page line that stays flat next to the winning post = the page has no engine; when the spike ends the
  numbers return to base.
- Conversion at zero while views are huge = content is consumed, not subscribed: no CTA, no reason to follow.
- Judge the content type by where the engagement sits, not by how it feels (decision table in the reference).

### 4. Deliverables

This user wants finished artifacts, not commentary:

- **Thai**, always.
- Two files when asked for "ทั้งสอง" / "เอาสองอัน": a **content series plan** (N posts, each with
  ภาพ / แคปชันที่พร้อมโพสต์ / CTA / ทำไมภาพนี้ได้ผล) and a **1-page report** (สรุปผู้บริหาร → ตารางตัวเลข →
  วิเคราะห์ → จุดรั่ว → แผน 4 สัปดาห์พร้อม KPI → สิ่งที่ต้องวัดทุกสัปดาห์ → ข้อจำกัดของข้อมูล).
- Build both with the `thai-docx-report` writer from **one** build script, verify by `read_file` extraction.
- **Ask about platform-policy limits before drafting the sell post.** One sentence from the user ("มันแบนได้") invalidates a whole price-table post; check for it up front.
- **Kamin wants Google Docs links, not attachments.** Send the `.docx` only as the fallback; create the
  Docs through `google-workspace` and post the `webViewLink`. If Google auth is not set up yet, say plainly
  that nothing has been uploaded yet and offer the two-click manual path (upload → right-click → Open with
  Google Docs) instead of implying a link exists.

## Pitfalls

- **Percentages hide the base.** "+4,527%" on a page doing ~180 views/day is a first viral post, not growth;
  quote the implied previous-period number.
- **Spec/reference content is not judged by likes.** Clicks dominating engagement means people are zooming
  in to read the specs — the highest buyer-intent audience of the page. Recommend series-ifying it, not
  changing the format.
- **Put the uncertainty inside the file.** A `ข้อจำกัดของข้อมูล` section listing unreadable labels and the
  missing tabs beats a caveat that only exists in chat — the report gets forwarded.
- **Standards-bearing claims need an owner check.** Breed/product/technical standards the customer can look
  up must be flagged in the document as "ให้เจ้าของยืนยันกับมาตรฐาน X ก่อนโพสต์" — the page owner is the
  authority, not you.
- **Never put a price in the plan for a pet/livestock page.** Kamin's rule: a post carrying ราคา gets the page restricted — Meta treats buying/selling animals as restricted commerce. Write every caption as สอบถามข้อมูล / ทักแชท, move price talk into Messenger, and give the "sell" post a no-number angle (สิ่งที่ได้เมื่อรับลูกหมา, สัญญา, รับประกัน). Ship a policy section in both deliverables instead of a price table.
- **Don't rename the user's brand.** Use the page name and product names exactly as they appear on screen.

## Verify

- [ ] Every number in the deliverable traces to a crop you actually read.
- [ ] Rates recomputed with a tool, not mentally.
- [ ] Both files open and extract cleanly (`.docx` via `read_file`).
- [ ] If a link was promised, the token existed and the file's `webViewLink` was read back.
