---
name: daily-time-budget-planning
description: "Use when planning daily/weekly time: sleep, study, work."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [schedule, timetable, time-budget, sleep, study, workout, ics, calendar, planning]
    related_skills: [google-workspace, weekly-review-planning]
---

# Daily & Weekly Time-Budget Planning

Designing a real timetable from a user's constraints: class credits, fixed morning commitments, commute, paid work, training, screen time and sleep — then shipping it as a calendar they will actually use.

## When to use

- "plan time for me", "how many hours should I sleep / play / study / work out", "make me a schedule", "I have N credits this term".
- Re-planning after one constraint changes (class ends later, commute longer, new job).

## Step 1 — Harvest the immovable constraints first

Ask at most 2-3 short questions, and only for what is genuinely unknown:

- **Contact hours.** Course credits ≈ hours/week of class in Thai universities (a 3-credit course ≈ 3 h lecture/week), so "19 credits" ≈ 19 h/week. Say the assumption out loud so the user can correct it.
- **Fixed morning obligation:** the ceremony/check-in *start* time AND the *be-there-by* time. They differ, and the arrival deadline is what drives everything.
- **One-way commute** in minutes.
- **Class end time as a range** ("17:00-18:00"), not a single number — the evening must survive the latest end.
- Current wake/sleep times, paid work hours per week, training goal.
- **Where they train** (home vs campus gym) and whether attire blocks it — "I must work out in my student uniform" relocates the session, it does not cancel it. Ask this before re-timing anything.

Do not wait for a full timetable. Start with defaults, then fold each fragment in as the user corrects you ("8 เข้าเสาธง", "ไปก่อน 7:30", "10-20 นาที", "เลิก 17:00-18:00") and re-issue only the blocks that changed.

## Step 2 — Compute the 168-hour budget in code, never mentally

One `execute_code` call with a dict of lines that must sum to 168 and print the remainder as an explicit **buffer** line:

- sleep (7.5-7.75 h/night), contact hours, self-study ≈ 0.5 × contact hours
- commute × 2 × days, meals/hygiene ≈ 2 h/day
- training sessions, paid work, screen/play time

Show the table in the reply. A budget that visibly adds to 168 with ~30-40 h of buffer left is what makes the plan credible; a plan with no buffer line is the first thing that collapses in week two.

## Step 3 — Anchor the day on the fixed point, build backwards

- Report time → be-there time → **departure = be-there − commute** → wake = departure − 45-60 min.
- Everything after that is built **backwards from bedtime**, not forwards from dinner.
- Put training where the space actually is. With a 07:00 departure and 22:30 bedtime, training belongs in the evening or the weekend; a 06:00 session that steals sleep is not a workout plan, it is a broken sleep plan.
- An attire/uniform constraint resolves to a **home session right after arriving home** (change clothes → train → shower): no kit to carry, no change-room, no extra morning time. Rebuild the evening block around that instead of dropping training.
- If class ends at the late end of the range, the standard evening does not fit: compress the session (30 min) and the screen block (1 h) rather than pushing bedtime. The plan must survive the worst day, not the average one.

## Step 4 — Discipline without harshness

The request is usually "be disciplined but don't push too hard" — that is a design spec, not a softener:

- 4-5 training slots, of which 1-2 are deliberately light (20-min walk / stretch).
- One full rest morning per week; Friday lighter than Monday-Thursday.
- Screen time as a capped block ("play freely, ends at 22:15"), never a ban the user will quietly break.
- Exactly **one** hard rule, stated as the load-bearing one (screens off at bedtime) — several absolutes read as a lecture and get ignored.

## Step 5 — Deliver in the user's language, short

For Kamin (Thai-speaking): answer in Thai, labeled bullet lines (no markdown tables — Discord does not render them), and this order: weekly hour budget → weekday schedule → weekend → 3-4 rules → offer of the calendar artifact. Long English prose is not read; numbers and times are.

## Step 6 — Ship it into their calendar

- Google authorised → create the recurring events **directly through the API** (see `google-workspace` →
  "Calendar — recurring schedules created directly"), not one `calendar create` per instance and not an
  `.ics` the user still has to import. Print the resolved grid first (`title | weekday time | BYDAY`) as a
  dry run, insert, then re-list the first week with `singleEvents=True` and count occurrences.
  - Spec shape that works: one object per block with `title`, `days` (`MO,TU,WE,TH,FR`), `start`, `end`,
    `desc`, `alarm`; a `start` date that falls on the first weekday, `until` at end of term, and a per-block
    `RRULE:FREQ=WEEKLY`.
  - Dedupe by `summary` against the existing week before inserting, so a re-run tops up instead of doubling.
- Google **not** authorised → say so plainly in one line, then build an importable `.ics` and give the two import paths (desktop `Settings → Import & export`; mobile = tap the attachment).
- Generate with `scripts/build_schedule_ics.py` (spec JSON → `.ics`): weekly `RRULE` with `UNTIL` at end of term, `TZID`/`VTIMEZONE` for the user's zone, `VALARM` 5-15 min before.
- Validate before attaching: parse with `icalendar`, VEVENT count matches the spec, every event has DTSTART/DTEND/SUMMARY/UID.
- Attach from a **host-visible** path. On a Docker terminal backend the sandbox `/root` is not the host's `/root`: locate the real path with `ssh root@172.17.0.1 "find / -xdev -name <file>.ics"`, `scp` the file to a host directory, and `md5sum` both sides before attaching.
- Close with the cheap iteration question: which event collides with the real timetable. Users answer that in one line and the plan converges.

## Pitfalls

- A sleep block that starts at 22:30 and ends 06:15 crosses midnight: roll `DTEND` to the next day. Calendar apps silently drop negative-duration events.
- Emit `BYDAY=MO,WE,FR` with no spaces; a spec that passes `"MO, WE"` through unnormalised produces an RRULE clients reject.
- The Monday-first DTSTART plus `BYDAY=MO,TU,WE,TH,SU` is what gives the Sunday-night sleep instance — drop `SU` and Sunday night has no bedtime reminder.
- Never end a study block after 21:00 when bedtime is 22:30; the last hour is the wind-down the whole plan rests on.
- Do not create an event block for the class timetable itself unless the user gave the real timetable — a guessed 08:00-17:00 block collides with every real class and gets deleted wholesale.
- To overlap-check a recurring plan, parse `BYDAY=` out of the RRULE and match whole codes. Substring-testing the rule text makes `WE` hit `WEEKLY` and `FR` hit `FREQ`, so every event appears to run Wednesday and Friday and the check reports dozens of phantom clashes.
- When re-issuing a plan, name the single file to import and how to remove the earlier import (Google Calendar → the imported calendar → Settings → Remove calendar). Two versions imported side by side duplicate every block and the user deletes the whole calendar.
- After an API import, the user's calendar shows the grid only from the first matching weekday. Say which date the plan starts so an empty "this week" view is not read as a failed import.
- An empty calendar response is a valid result: report it as "no events in that window yet", then offer to create the plan. Do not re-authorise on an empty list.

## Files

- `scripts/build_schedule_ics.py` — JSON spec → validated `.ics` (recurring weekly + one-off events, alarm, midnight rollover).
- `references/screen-time-and-recovery.md` — adult screen-time caps, break cadence, overuse signals, and training load / a no-equipment home session.
