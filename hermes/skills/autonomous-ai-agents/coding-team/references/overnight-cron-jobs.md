# Overnight research / measurement loops (Hermes cron, $0)

Purpose: Kamin says "go research X until I wake up, don't waste storage" — build a loop that costs no tokens, keeps
one capped file, and hands him a summary at wake-up time instead of a night of chat messages.

## Shape

| Slot | Setting |
|---|---|
| Collector loop | `every 30m`, `repeat: 13` (≈6.5 h), `no_agent: true`, `deliver: "local"`, `timezone: Asia/Bangkok` |
| Wake-up summary | `0 6 * * *`, `repeat: 1`, `no_agent: true`, `deliver: "discord:<channel_id>` |
| Growth review (optional) | `15 6 * * *`, `repeat: 1`, `no_agent: true`, same channel |

Both scripts live in `/root/.hermes/scripts/` and are referenced by filename only.

## Collector script rules

- **Rotate a fixed topic list instead of asking an LLM what to research next.** A JSON state file holds the cycle
  counter; `idx = cycle % len(TOPICS)`. Deterministic, resumable, no tokens.
- **One file, one append.** `research/<TOPIC>_LOG.md` with a `## <date time> · <topic>` header per cycle and ≤2.5 KB of
  bullets. Cap the whole log (200 KB) and `return 0` once it is reached — the loop then idles cheaply instead of
  filling the disk.
- **Collect with a search API, not a model.** Brave (`BRAVE_API_KEY`, `api.search.brave.com/res/v1/web/search?q=…&count=3`)
  returns title/url/description; keep the top 2 results per query and record the URLs as sources. No digest files.
- **Self-guard the window** (`hour >= 22 or hour < 6`, bypass with `--force` for a manual test): a `repeat: N` job that
  is re-created later then cannot run in the middle of the day.
- **Delete scratch before exit** and never write a per-cycle file — the cap and the single log are the storage policy.

## Wake-up summary script rules

- Split the log on `\n## ` to count rounds, sum referenced URLs, write `research/<TOPIC>_SUMMARY.md` (≤40 KB) and post a
  ≤1,900-char caption via the Discord REST API (`allowed_mentions: {parse: []}`).
- State in the caption that the summary was produced by a script, not by a model — it lists what was collected; the
  analysis pass is a separate job.
- Delete the state file at the end and say so; a stale counter makes the next night restart mid-list.

## Growth review script rules (deterministic)

Read real state, then map measured weaknesses to actions:

- `agents/*.md` count, `skills/**/SKILL.md` count, `growth/ledger.jsonl` (orders + rework → M3 %), research log rounds and
  KB, `df --output=pcent /`.
- A rule table, one entry per known weakness, each with **evidence → action → how it is measured**, capped at 4 items
  and ordered by impact. "Do this first" is the first row, not a new sentence.
- Skip a row automatically when its evidence no longer holds (e.g. research rounds already 12/12) so the report does not
  nag about finished work.
- Write `growth/GROWTH_<YYYYMMDD>.md` and post a short caption; no LLM anywhere in the path.

## Verify before trusting the schedule

1. Run each script by hand once (`--force` for the collector) and read the produced file — a cron that fires into a
   broken script wastes the whole window.
2. Confirm `next_run_at` in the `cronjob` list output is in ICT, not UTC.
3. Keep the loop silent: `deliver: "local"` means no chat noise while Kamin sleeps.
