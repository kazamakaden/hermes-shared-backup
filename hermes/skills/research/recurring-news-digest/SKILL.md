---
name: recurring-news-digest
description: "Use when setting up a scheduled news briefing in chat."
version: 0.1.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [News, Digest, Cron, Monitoring, Discord]
    related_skills: [competitor-news-monitor, deep-research, grounded-citations]
---

# Recurring News Digest

Stand up a briefing that fires on a schedule and posts itself into a chat (Discord thread, Telegram, etc.): pin the filter contract, create one cron job whose prompt is fully self-contained, test-fire it, then verify the message actually landed. Use this for "send me world/macro news every morning", "daily AI news", "weekly must-know" — beats defined by a topic, not by a company watchlist (that is `competitor-news-monitor`).

## When to Use

- "Every morning tell me what happened in the world."
- "Auto-post X news to this channel daily."
- Changing cadence, filters, or formatting of a digest that already exists (update the job, never create a second one).

Don't use for: one-off research (`deep-research`), single-question lookups (`web_search`), company/competitor watchlists with a state file (`competitor-news-monitor`).

## Procedure

### 1. Pin the filter contract before scheduling

Get three things explicit, using defaults + a stated assumption instead of a question round when the user is terse:

1. **Inclusion test** — the class of event that counts. For world/macro: central-bank decisions (Fed/ECB/BOJ/PBoC), war escalation or ceasefire, sanctions/tariffs/trade policy, oil & OPEC, sovereign-debt or banking stress, big-tech/AI/chip regulation, health emergencies, elections with cross-border spillover, disasters that hit supply chains.
2. **Exclusion test** — what to drop. Say it in the prompt: domestic-only politics, crime, celebrity, sport, local accidents, regional news with no cross-border effect. "If unsure whether it has global impact, drop it" is the load-bearing sentence — without it the model pads with filler.
3. **Per-item shape** — headline, what happened (1-2 sentences), why it matters, and quantified market reaction when the beat is financial (indices, yields, DXY, gold, Brent/WTI, crypto, key FX), with an explicit "no clear market reaction" phrase so absence is stated rather than invented.

### 2. Create the job

```
cronjob(action="create",
        name="<Human Name>",
        schedule="every day at 8am",
        timezone="Asia/Bangkok",              # user's real timezone, not UTC
        deliver="origin",                     # posts back into the requesting thread
        attach_to_session=true,               # user can reply to the briefing
        continuity=true,                      # each run sees its own last output -> dedupe
        enabled_toolsets=["web"],
        prompt=<self-contained brief spec>)
```

`timezone` matters: "every morning" means the user's morning. Confirm the resolved `next_run_at` and report the local time plus its UTC equivalent (compute it with `TZ=<zone> date`, never in your head).

### 3. Write a self-contained prompt

Cron runs in a fresh session with no chat context and cannot ask questions. The prompt must carry, in this order: output language → filter contract (include/exclude) → per-item shape → format/length limits → link placement → dedupe rule → honesty guard. Rules that earn their place in every digest prompt:

- **Cite only what was actually fetched this run.** If a claim has no article behind it, cut the item. A digest that invents a plausible headline with a matching URL is worse than a short digest.
- **Stay silent or say "nothing" on quiet days** rather than padding with minor stories.
- **Language lock.** Name the output language explicitly and tell it to keep proper nouns/tickers in English. Check the delivered text for foreign-language fragments before accepting the format — mixed-language leakage happens in long multi-item Thai/Chinese output.
- **Dedupe line:** "you receive your own previous output — don't repeat items unless there is a material NEW development; mark repeats '(updated)'".

### 4. Test-fire and verify delivery

```
cronjob(action="run", job_id="<id>", prompt="test run: produce the brief normally")
```

The run is backgrounded and its completion message says "delivered to origin" — that is the job's self-report. Verify independently by reading the channel:

```
discord(action="fetch_messages", channel_id="<thread id>")
```

Look for the actual message content and its timestamp. For mention-sensitive posts, also read the message object itself (`GET /channels/<channel>/messages/<message_id>`) — `mention_everyone: false` means the `@everyone` shipped as plain text even though the body contains it and the run reports success; recipe in `references/discord-delivery-verification.md`. Long digests split across 2+ messages; if a link block or the closing section lands in a later part, shorten the body (`body under ~2500 characters`).

### 5. Iterate by updating, not duplicating

Format or timing changes go through `cronjob(action="update", job_id=...)` — only the changed fields. Two jobs covering the same beat means double pings and split dedupe history. Re-confirm `next_run_at` after every update.

## Formatting Rules (this user's standing preferences)

- **Thai for all substantive output**; keep tickers, company and person names in English. Short bullet lines, bold item titles, no markdown tables (Discord renders none).
- **Body first, links last.** No URL inside the brief body. Collect every source in one numbered block at the very bottom titled `🔗 แหล่งข่าว`, numbered to match the item numbers. The reader finishes the message before meeting a link.
- **`@everyone` on news posts**: allowed once, as the first token of the first message, and only when there is real news — a quiet-day "nothing happened" post goes out silently. Hermes' Discord adapter denies it by default: a delivered `@everyone` renders as literal text unless `discord.allow_mentions.everyone: true` is set in `~/.hermes/config.yaml` (or `DISCORD_ALLOW_MENTION_EVERYONE=true`) **and** the gateway is restarted, since `allowed_mentions` is built once at adapter boot. Server-side "Mention Everyone" permission is a different check and is usually already granted. Verify `mention_everyone` before promising the user a ping — recipe in `references/discord-delivery-verification.md`.
- Close with a short "what to watch next 24-48h" section plus a directional call (risk-on / risk-off) when the beat is markets.

## Pitfalls

- **A gateway config change that needs a restart cannot be applied from inside the gateway.** The terminal guard refuses `hermes gateway restart` / `systemctl restart` because SIGTERM kills the command mid-flight, and there is no auto-restart supervisor to recover it. Hand the user the one-liner (`PATH=/root/.local/bin:$PATH hermes gateway restart` in a separate shell), state the outage length, and re-verify after they confirm.
- **`@everyone` can ship as dead text with everything looking healthy**: Hermes denies everyone/here mentions by default (`allowed_mentions.everyone=false`), so bot permission, `last_status: ok`, `delivery outcome: delivered`, and the literal `@everyone` in the message body all look fine while nobody is notified. Read `mention_everyone` from the message object before claiming a ping.
- **`attach_to_session=true` on an explicit `platform:chat_id` target opens a NEW thread on that channel on every run** and seeds the brief inside it — the channel feed never shows the message, and `fetch_messages(channel_id)` returns almost nothing, so `discord(action="fetch_messages", channel_id=...)` shows only the starter message and the brief looks missing. When the user says "post it in #channel", set `attach_to_session=false` and verify with `message_id` + `thread=-` in the host log line `cron.scheduler: Job '<id>': delivered to <target> via live adapter thread=<id|-> message_id=<id>`.
- Creating a second job to change formatting, then wondering which one fired — always `action="update"` on the existing job_id.
- Scheduling in UTC because the schedule string looked absolute — `every day at 8am` without `timezone` fires in the profile zone, not the user's.
- Trusting the run's "delivered" status as proof; read the channel.
- Leaving the prompt dependent on conversation context ("the same filter as before") — the cron session cannot see this chat.
- Letting the digest restate yesterday's items as new; `continuity=true` plus an explicit dedupe/marker line is what stops it.
- Reporting the schedule in a foreign timezone only. State local time, UTC equivalent, and the concrete next fire date.

## Verification

- [ ] Job exists once, with the user's timezone, and `next_run_at` matches the time promised in chat.
- [ ] Test output was read back from the channel, not just reported as delivered.
- [ ] Every item in the delivered brief traces to a link in the bottom block.
- [ ] Links are all in one trailing block; no inline URLs in the body.
- [ ] Output is entirely in the requested language apart from proper nouns and tickers.
- [ ] Mention posts: `mention_everyone: true` read back from the delivered message object, or the ping was reported to the user as text-only.
