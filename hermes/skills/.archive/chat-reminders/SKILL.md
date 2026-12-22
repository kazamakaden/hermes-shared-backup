---
name: chat-reminders
description: "Use when the user asks to be reminded or alarmed at a time."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [cron, reminder, alarm, scheduling, timezone, thai]
    related_skills: [recurring-news-digest, product-price-monitor, competitor-news-monitor]
---

# Chat Reminders

One job: the user says "remind me / alarm me / แจ้งเตือน … <when>", and a message actually appears in the chat at that time. Delete-proof detail: an unverified `next_run_at` is how reminders silently land 7 hours late, so every reminder ends with the resolved fire time read back from the job, not computed in your head.

## When to Use

- "remind me about X on Wednesday / in 2 hours / at 9" ("alarm me", "เตือน", "แจ้งเตือนหน่อย").
- Changing or cancelling an existing reminder — `cronjob_manage(action="update"|"remove", job_id=...)`, never a second job.
- Garbled or voice-transcribed requests that contain a day/time and a topic.

Not for: recurring briefings and digests (`recurring-news-digest`), price/stock watches (`product-price-monitor`), company watches (`competitor-news-monitor`).

## Procedure

### 1. Extract (topic, when, where) — don't interview the user

Voice notes from a Thai speaker arrive as rough English ("report me cousmter get dog alarm me wensady"). Decode in this order, then act:

1. **Read the thread** — `discord(action="fetch_messages", channel_id=<thread>)`. The transcription pipeline often leaves the bot's own cleaned line (e.g. "Dog alarm customer report for Wednesday") in the thread; that line is the correct parse. Cheaper than asking.
2. **Resolve mentions** — an unnamed `<@id>` is usually the user themselves; `discord_admin(action="member_info")` settles it before you reply to the wrong person.
3. **Default, don't interrogate.** Missing hour → 09:00 local. Missing channel → `deliver="origin"`. Then state the assumption and move on.

### 2. Create the one-shot job

```
cronjob_manage(action="create",
               name="<human name, Thai is fine>",
               schedule="<ISO or 'in 2h'>",
               deliver="origin",
               repeat=1,
               enabled_toolsets=[],           # reminder = speak, never call tools
               prompt=<the exact Thai sentence to deliver>)
```

- `enabled_toolsets=[]` keeps the fired run from spending tokens on anything; a reminder is one sentence.
- Put the **verbatim message** in the prompt ("ตอบเป็นข้อความนี้เท่านั้น … ห้ามเพิ่มข้อมูลใหม่") — the cron session has no chat context and will otherwise pad or invent.
- Include one line telling the reader the time can be changed; that kills the follow-up round-trip.

### 3. Verify the resolved time — mandatory

Read `next_run_at` from the create/update response. It comes back with a UTC offset (`+00:00`); the timestamp you typed is **not** shifted by a `timezone` argument on an absolute ISO schedule.

- Want 09:00 Asia/Bangkok (UTC+7)? Fire at `2026-01-14T02:00:00`.
- If `next_run_at` shows the local clock value with `+00:00`, the job fires 7 hours late: `action="update"` with the offset-corrected ISO and re-read `next_run_at` until it matches the intended local time.
- `TZ=Asia/Bangkok date` to convert; never do the arithmetic silently and never quote a fire time you have not read back.
- **A bare postponement needs no interview.** "เลื่อน" / "later" with no new time is an instruction, not a question:
  pick the next slot that fits the reason given (after the busy window they named, or just before a known off-peak /
  cheaper window), `action="update"` the same `job_id` with the offset-corrected ISO, read `next_run_at` back, and say
  the new local time plus the unchanged job id in one line. Asking "what time do you want?" for a one-word deferral
  costs a round-trip the user does not have — and if they dislike the slot they will say so in one word too.

### 4. Report in one short block

Thai, four lines max: what is being reminded, the day + local time, where it lands, and the job id. Then one offer ("ถ้าอยากเลื่อนเวลาหรือเพิ่มรายละเอียด บอกได้") — no essay.

### 5. Follow the user's correction instead of defending the first build

If the user replies "แค่แจ้งหน่อย" / "just remind me", the reminder is the whole deliverable: update the prompt text, drop any invitation to draft reports or documents, and don't re-propose the artifact. Reminders are the cheapest request this user makes — over-building them reads as not listening.

## Pitfalls

- **Absolute ISO + `timezone=` does not shift the timestamp.** `next_run_at` returns the same clock time with `+00:00`, so a 09:00 Bangkok reminder fires at 16:00 Bangkok. Compute the UTC instant yourself and verify.
- **A bare `schedule="2026-…T09:00:00"` created with `repeat=1` is one-shot only if the ISO has no cron fields** — check the returned `schedule` line says "once at …"; a recurring job that keeps pinging every week is the failure users notice.
- **Never delete/recreate to fix a time** — `action="update"` on the same `job_id`; duplicate reminder jobs double-ping.
- **Don't paraphrase the reminder into a task.** "ลูกค้ารับหมา แค่แจ้งหน่อย" means a ping, not a drafted report. Ask what the reminder should say only if the topic is genuinely unknown.
- **Don't confirm a fire time in text before reading `next_run_at`** — the silent 7-hour drift is undetectable from the chat side.
- **Skip a job listing round-trip** when creating the first reminder; but do `action="list"` when the user mentions an existing one or asks about duplicates.

## Verify

- [ ] Exactly one job, `repeat: once`, `next_run_at` read back and equal to the promised local time.
- [ ] Delivered text is the verbatim Thai sentence, no invented detail.
- [ ] Reply states local time (and UTC) plus the job id.
- [ ] User's follow-up correction applied to the same `job_id`.
