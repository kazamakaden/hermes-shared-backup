---
name: content-prompt-briefs
description: "Use when Kamin asks for a post or content prompt."
version: 1.0.0
author: Hermes Agent (for Kamin)
license: Apache-2.0
platforms: [linux]
metadata:
  hermes:
    tags: [content, prompts, facebook, dog-business, kamin, thai]
---

# Content prompt briefs — the deliverable is a prompt, not the article

Kamin writes social content for his dog business (puppy sales) and works through a numbered
topic list. Each brief arrives as: topic + proposed caption + a comment CTA + why the topic
works. He wants a paste-ready prompt back so he can run it in his own harness (`dsh`) or any
model, not an article written for him.

## When to Use

- He sends a numbered content item (topic, caption, CTA, reason) and says "เขียน prompt".
- He asks to rewrite a prompt for a platform ("i gonna put post to facebook", "make easily
  understand", "keep be <persona>").
- He asks for a story/article prompt in a named writer's style with a topic list.

## Procedure

1. **Write the prompt, not the post.** Deliver a file at
   `/shared/orders/PROMPT_<topic>_<variant>.md` (= host `/root/hermes_shared/orders/`) and paste
   the prompt body in chat so he can copy it without opening the file. Verify on the host with
   `ssh root@172.17.0.1 'ls -la /root/hermes_shared/orders/<file>'` before claiming it exists.
2. **Ground every number before writing a word of the prompt.** `web_search` then `web_extract`
   the primary pages (OFA, BVA/KC, breed-club or veterinary sources), and put a
   `ข้อมูลที่ใช้ได้เท่านั้น (ห้ามเพิ่มตัวเลขอื่น)` block inside the prompt listing exactly those
   facts plus an end-of-file source list with links actually opened. A founder-facing post with
   an invented number is worse than no post. Verified anchors: `references/dog-facts.md`.
3. **Build the prompt in this order**: role line in the persona's voice → 8 numbered signature
   rules → topic / audience / length → mandatory section-by-section structure (with heading names
   spelled out) → hard bans → required output shape (post + caption + checklist + sources).
4. **Keep his three-part brief and improve it.** Reproduce his caption and CTA in the file, then
   add a tuned version ≤220 characters with the hook in the first sentence. Keep his "why this
   works" and add the honesty constraint that protects it (see step 6).
5. **Facebook variant rules** when the target is a post: 700–900 words; average sentence ≤15
   words, never >25; paragraphs 1–3 lines with a blank line between; 5 headings of 3–5 words;
   hook inside the first two lines because the feed truncates at "ดูเพิ่มเติม"; ≤3 emoji and none
   mid-sentence; gloss every English term in Thai at first use; no link in the post body (reach) —
   put it in the first comment and answer comments in the first hour. List what to cut from the
   long-form version instead of just shrinking it.
6. **Regulated topics need a guardrail, not just a disclaimer.** Health/orthopaedic content must
   tell the reader not to change food, medication or surgery decisions from the post, and that a
   good screening result reduces but does not remove risk. Fiction must be labelled
   `เรื่องเล่าสมมติ` with the medical sources named. Never write that a named seller cheated —
   keep the breeder sincere; the article is about documents, not villains.
7. **Report what you verified vs derived.** Say plainly which figures came off a fetched page and
   which you derived (e.g. a % -of-adult-weight table computed from a published chart), and offer
   to re-check the derived ones against the breed-standard source before he publishes.

## Comment on someone else's video (his own account, not a post)

He asks for comments to place under a creator's video ("write comment to her", "give me idea 10 comment …
be role <persona>"). The deliverable is a menu of ready-to-paste comments in **his** voice, plus a verdict on
which to use — not one polished paragraph.

1. **Read the whole video first, and read it to the end.** Ask nothing the creator already answered: a
   comment that re-asks an on-screen fact reads as "this person did not watch", which is worse than a plain
   compliment. If a detail is thin in the transcript, re-read that timestamp rather than filling the gap.
2. **Verify any number or incident you plan to quote** against a primary source before drafting (vendor
   report, CVE record, standards text). Then keep the wording exactly as narrow as the source: "affected
   $6.34B, $2.85B frozen" is not "lost $6.3B", and a vulnerability patched two months ago is not "still
   dangerous today".
3. **Read the existing comment section** (`youtube-content` → *Read the comments*) before drafting: what is
   already asked, what the creator actually replies to, what earns likes. Never duplicate an existing
   comment; fill the gap instead.
4. **Deliver 8–10 variants, each with a one-line angle label**, then one short verdict: which one to post and
   why. Vary the openers — six comments starting with the same address formula read as copy-paste even when
   each is good.
5. **Human-feel mechanics that held up:** his own particles (ครับ / พี่ / 5555), exactly one personal detail,
   one verifiable specific (a timestamp, a figure, a product version), and — when he wants a reply — one
   question at the end that the creator can answer in two sentences from memory.
6. **Flag the lines that assert something he did** ("ผมเปิด 2FA แล้ว", "ผมเลิกใช้ cloud sync แล้ว"). Offer
   the softened form (a question, or "ใครใช้แบบนี้อยู่ครับ") so he can keep whichever is true.
7. **Gate the whole set** with `python3 /root/hermes_shared/bin/check_output.py --file <txt> --nums <each>`
   before sending (FAIL = rewrite, never ship-and-explain).

Gate quirks when the text is a list of comments:

- The numbering itself trips the number rule: `1)` … `10)` are digits. Replace them with `•` in the copy
  you gate (or gate a numerated-free copy) instead of whitelisting every index.
- Thai laughter is digits too — pass one `--nums` flag per allowed number (`--nums 5555 --nums 555 --nums 2`
  for 2FA), never one comma-joined list.
- Superlatives slip in through praise ("เห็นอะไรผิดปกติไวที่สุด" → "…ได้ไว"); the gate catches them, so
  expect one rewrite pass on any praise-heavy set.

## Pitfalls

- **A comment menu is not a post.** He edits what you give him: keep each comment short enough to paste as
  one block, and never bury it inside explanation. He reads the comments first and the reasoning second.
- **Do not advise on how a creator will react before reading their replies.** Reply cadence, tone and which
  topics they engage with are all in the comment section; guessing "they'll love it" without that pass is
  the same failure as inventing a number.
- Do not hand him the finished article "as a bonus". It reads as ignoring his standing request to
  run prompts himself; offer to run it as a separate, optional step.
- OFA certification requires radiographs at **24 months or older**; preliminary evaluation from 4
  months; PennHIP from 16 weeks; BVA/KC hip score 0–106 (lower better, compare with breed median).
  Swapping these ages in copy destroys the credibility the post is built on.
- A derived growth table is a population average: label it ±10–15% and tell the reader to look at
  body condition too, otherwise the numbers read as a breed standard.
- When he asks for "the best person in the world" at something, state the selection criterion and
  name the runner-up with the reason they lost — there is usually no objective ranking to quote.
- Keep the tone polite Thai: ครับ, "พี่", softeners on judgements ("ผมคิดว่าน่าจะยังไม่คุ้มครับ"),
  no bare imperatives. He has said blunt phrasing embarrasses him.
- The persona itself lives in `/shared/personas/` (see `team-personas`); read the seat file and the
  style fingerprint before writing signature rules so the voice matches what was already approved.
