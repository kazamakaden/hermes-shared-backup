# Comparison and status reports (team vs model, roster, charts)

Two recurring asks: "us vs <model>, good and con, what can each not do" and "write the team, who do we have".
Both are report shapes, not research tasks — answer from measurements you already hold and label what you do
not have.

## Answering "us vs X"

- **Three configs minimum:** our pipeline, the bare model our pipeline runs on, and the competitor. Add our own
tier rows (free arm / paid arm / pro arm) when they behave differently; they are separate products.
- **Hold the input constant.** Same digest file, same brief, same output contract for every arm. Reuse the exact
digest of the run you are quoting instead of regenerating it — a fresh search returns different sources and the
arms stop being comparable.
- **Tokens are dominated by the digest, not by the seat count.** A search stage (MCP/API) and a gate stage
  (scripts) cost **0 tokens**; only the writing pass is billed. So a team does **not** save tokens per job against
  one call on the same digest — it saves *rework rounds*. State that plainly rather than implying the team is
  cheaper per token, because the token table will show both at the same number.
- **Report cost per job, and per 100 jobs.** Derive both from the measured input/output tokens and the provider's
  published per-1M price; per-1M alone says nothing a reader can act on.
- **A cell you could not run is `not measured` + the reason** (no key, quota wall). A vendor benchmark may sit in
  the same table only when labelled `vendor-reported` with its page named — never silently promoted to a measured
  result, and never used to fill a latency or quality cell.
- **Shape per config:** tokens · cost/job · cost per 100 jobs · measured latency · gate verdict · benchmark (source).
  Then exactly three lists: **pros**, **cons**, **cannot do**. The "cannot do" list is the one Kamin reads for the
  decision, so make it concrete (long-horizon coding, vision, real 1M context, self-checking) rather than abstract.
- **Close with a per-scenario verdict**, not one winner: cheapest, best per job, best absolute — each with the
  number that earns it.

## Numbers that decided our defaults (reusable evidence)

| Comparison | Result |
|---|---|
| single call vs 3-role chain, same task | 25.0 s vs 65.6 s, identical gate outcome — chain is for critique-bearing work only |
| flash writer vs pro writer, same digest | 36 s / 14,255 chars vs 107 s / 8,097 chars, both 0 invented figures — pro for whole-project and cross-team merges |
| team pipeline vs one call at equal tokens | same tokens and cost; the team's edge is 0 fabricated figures shipped (2 of 3 ungated drafts carried invented numbers) |

## Team roster and org-chart artifacts

- **One data list generates every artifact** — `TEAM_INFO.md`, the HTML page and the PNG come from one script. Never
  hand-edit the markdown and the picture separately: they diverge within the same session, and then a later report
  quotes a stale roster.
- **Count from the filesystem, not from a literal.** Seat/card totals read `agents/*.md` at build time; a hardcoded
  "19 cards" survives the card being archived and makes the report wrong on the next line.
- **Retiring a seat is a multi-site edit:** the chart data list, the central roster table, the team inventory, the
  persona index, the seat card and its persona file (move both to `_archive/<batch>/`), plus the engine chain. Keep
  the retired name in the router **blocklist** — that is what stops an old ORDER from resurrecting it.
- **Render with HTML + a browser screenshot, then verify the DOM**, not the pixels: card count, retired name absent,
  KPI values. Confirm the file landed where the gateway can serve it before attaching it — the browser workspace and
  the agent's `/shared` can be different mounts, so a probe file written from the browser may not be visible to the
  shell.

## Posting long reports into chat

- **A Discord connector account is bound to ONE server.** Sending to a channel id in another server fails with
  `PROVIDER_ERROR … One Discord Bot connection covers one server`, while `discord_admin` still reads that channel
  fine (it has no send action) — reads succeed, every send fails. Fix: connect the same connector with a new
  `alias` (`manage_connections` → `connect`, the user authorizes the link, then check `status`); the previous
  account keeps working. One identical retry is the diagnostic that the failure is account-scoped, not
  message-scoped — do not retry a third time.
- **Prove a post by the returned payload** — it carries `channel_id` and the new message `id`; quote the id in the
  chat reply instead of saying "posted".
- **Discord hard-caps 2000 characters per message**; keep a report message under ~900 characters. Longer payloads
  fail to post and the failure surfaces as a malformed tool call rather than a length error — split on `## `
  section boundaries and send sequentially.
- Chat renders no tables: put numeric comparisons in fenced code blocks with aligned columns.
- Lead with the count that answers the question (e.g. seats and active seats), then the per-seat lines; a wall of names
  without totals gets asked again.
