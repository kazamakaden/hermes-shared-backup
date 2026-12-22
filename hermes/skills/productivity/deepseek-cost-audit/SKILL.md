---
name: deepseek-cost-audit
description: Audit DeepSeek/Hermes spend; compare cost vs other models.
version: 1.1.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [cost, pricing, deepseek, billing]
    related_skills: [data-analysis, grounded-citations]
---

# DeepSeek cost audit

## When to Use

Use when asked "how much am I spending / cost per chat / cost per day / cost per month / compare vs Claude or Gemini / how much do I save / per year", or when asked to rank DeepSeek against other models on token price or capability-per-dollar. Answer with measured token counts, never estimates from vibes.

**Reporting shape for Kamin (always-on):** reply in Thai; Discord renders no tables, so use bullet lists and labeled lines. Every money figure appears as BOTH USD and THB, and the same answer should be reusable at four scales — per chat, per day, per month, per year. All-in totals always include the VPS. Always state where DeepSeek loses, not only where it wins: he checks the counter-case and distrusts one-sided numbers. Anchor every figure to its unit ("$7/month = $0.23/day = $84/year"); he reads a monthly total as a daily one at least once per session, and the ambiguity costs a whole turn.

**Answer shape is part of the cost advice — short by default.** He tracks spend against his own income, so a wall of
prose reads as the thing that is costing him money. Default to ≤6 lines; put any long deliverable (report, audit table,
roster) in a file under the shared tree and attach it instead of typing it into chat; batch every open question into one
turn rather than a chain of small ones; when he asks how to spend less, answer with the levers in order of effect
(off-peak > shorter thread > free engine > paid seat > cache), not with an explanation of the pricing model. Say what he
he can type to shrink the next answer (`สั้น`, `งานเดียว`, `จบ`) — a brevity promise he cannot trigger is not a promise.

**Price a multi-phase brief before you start it.** A pasted "PHASE 1–6, audit the whole system, do not modify anything"
brief can be a probe rather than a work order, and reading it costs real tokens. Reply with the split (how many rounds, what
the report will and will not be able to verify, an estimated dollar range) and get a one-word go — then take the smallest
reversible step first (read files, no writes) so a cancellation leaves nothing to undo. When it is cancelled anyway, delete
what you added for it (tags, draft artifacts) and keep only genuine work; say plainly which commit or tag you left in place
and why.

## 1. Hermes agent spend (per session, per day, per model)

Host path: `/root/.hermes/state.db`, table `session_model_usage` (columns: `session_id, model, task, api_call_count, input_tokens, output_tokens, cache_read_tokens, reasoning_tokens, estimated_cost_usd, first_seen, last_seen`).

```python
import sqlite3, datetime, collections
c = sqlite3.connect('/root/.hermes/state.db')   # scp it into the sandbox to iterate
rows = c.execute("select session_id,model,task,api_call_count,input_tokens,output_tokens,"\
                 "cache_read_tokens,estimated_cost_usd,first_seen,last_seen from session_model_usage")
```

Copy it out before iterating — but check which channel you actually have. From the sandbox the host is reachable only
through a forced-command bridge that serves files under the shared tree, so `scp` to `/root/.hermes` fails and any
`op=read` outside `/root/hermes_shared` is refused. The working path is one line the owner runs himself, then reading
the copy through the shared mount (`/shared` on the sandbox side is `/root/hermes_shared` on the host):

```
cp /root/.hermes/state.db /root/hermes_shared/tmp/state.db
```

Never present a number you could not read: with no copy, answer in three labelled tiers — measured (our own
`growth/ledger.jsonl`), computed (price × stated context size), unknown (the account bill) — and hand over the copy
command so the next turn can be exact.

**Check the copy before trusting it.** `ls -l /shared/tmp/state.db`: a **0-byte file** is the leftover of an earlier
request and is worse than no file at all — `sqlite3.connect()` opens it without error and only fails later with
`no such table: session_model_usage`, which reads like an empty account. Treat size 0, or an mtime older than the
request, as "no copy yet" and ask for the copy command again instead of reporting "no data". Also skip the
`ssh root@172.17.0.1 '…'` route entirely: the bridge speaks JSON and answers `{"ok": false, "error": "bad json"}`, and
its `op=read` is confined to `/root/hermes_shared`, so `state.db` can never be pulled back that way.

- 1 session ≈ 1 chat/thread → "cost per chat" = sum by `session_id`; report median, not just the max.
- Break down by `task`: `(main)` vs `background_review` vs `approval` vs `title_generation`. The background reviewer can be 20%+ of spend.
- Use `last_seen` for day buckets.

## 2. dsh (DeepSeek Harness) spend

Sessions: `/root/.dsh/sessions/<slug>/session-<uuid>/session.v4.jsonl.zstd`, compressed with zstd (`zstd` binary exists on host; python `zstandard` is NOT installed).

```bash
ssh root@172.17.0.1 'for f in $(find /root/.dsh/sessions -name "session.v4.jsonl.zstd"); do zstd -dc "$f"; done > /tmp/dsh_all.jsonl'
```

Token counts live on `type == "assistant/message"` events under `data.usage`:
`{inputTokens, outputTokens, cacheReadTokens, cacheWriteTokens, totalTokens}`. There is no `usage`/cost event type — do not grep for one and conclude data is missing.

## 3. Pricing (verify at https://api-docs.deepseek.com/quick_start/pricing before quoting)

Per 1M tokens, deepseek-flash (off-peak / peak):
- cache hit 0.003 / 0.006 · cache miss 0.15 / 0.30 · output 0.60 / 1.20

deepseek-v4-pro: 0.022 / 0.044 · 0.66 / 1.32 · 1.98 / 3.96.

**Peak = 01:00–04:00 and 06:00–10:00 UTC, Mon–Fri** (08:00–11:00 and 13:00–17:00 Thai time). Everything else off-peak. Quote both numbers if the run straddles peak. Peak is DeepSeek's own Chinese business day (09:00–12:00 and 14:00–18:00 Beijing): the halving is capacity/queue pricing — same model, same quality — so "why is it cheaper at night?" answers as load-shifting, not a cheaper cost of compute. Practical rule: work that does not need a human waiting (cron digests, indexing, scrapes, test runs) belongs after 17:00 Thai or overnight.

## 4. Unit-price comparison against any other model

Weight competitor prices by the MEASURED token mix, not by a flat input/output guess:

```python
cost = inp/1e6*p_in + cache_read/1e6*p_cache + out/1e6*p_out   # from section 1 totals
```

Then `tokens_per_budget = budget / cost * total_tokens` for "who gives more for the same money".

Produce TWO rankings, because the winner flips:
- **Agent mix** (measured: cache read ~96% of tokens) — DeepSeek flash wins against every flagship, 9.7x to 132x, because its cache-hit price is the cheapest in the market and agent loops re-send context every turn.
- **Plain chat mix** (1,000 in / 400 out, no cache) — nano/luna-tier models (Claude Haiku 5.5, gpt-6-luna, both $0.10/$0.50) beat flash ~1.3x. Say so.

Savings must be reported as `alternative - all_in`, in USD and THB, per month and per year, plus the % saved. Compare against one subscription only with the subscription caveat in Pitfalls.

## 5. Capability-per-dollar ("is it as good, not just cheaper")

Pull the Artificial Analysis Intelligence Index (procedure + last-known scores in `references/capability-vs-cost.md`) and report three things side by side: raw index, $/task, and index per dollar. DeepSeek flash is behind Claude on raw intelligence and ahead ~9x on index per dollar; state that gap plainly rather than implying parity.

**Turn the price ratio into a break-even before recommending anything.** If model A costs R× per token what model B does, A is worth paying for only when it removes at least R× the retries. A 2.7× price gap against a 12% board gap means the cheap model wins unless you can name work where the cheap one actually gets re-prompted repeatedly. Report both halves — the ratio and the measured quality delta — and let the user choose; a bare "X scores 12% higher" invites the wrong purchase, and a bare "X is cheaper" hides the case where X loses three rounds.

**Model vs agent — split the question.** "Is model X better than you?" is two questions. Answer both: the **model** (index, speed, context, price) and the **harness** (tools on the user's own machine, cron, persistent memory, skills, file delivery, multi-platform chat). A weaker model inside a real harness completes tasks a stronger bare model cannot reach at all; the honest answer gives the model-level loss AND the agent-level win, plus the complementary split (harness plans/orchestrates/reviews, the strong model does heavy code execution). Never claim parity or superiority on vibes — name which axis wins.

**Free tier is per model and per modality, not per family.** Read the exact model row on the vendor pricing page: in the Gemini 4 family only Hydrogen has API free-tier access while Argon and Carbon are paid-only, so "is Gemini free?" has no family-wide answer. Image and TTS models on that same free key typically report `limit: 0` and answer `429` — probe the exact model before promising pictures or audio. Also surface the non-price cost — free tiers commonly train on the user's content, which rules out private code and client data.

### Multi-criteria verdict ("who wins overall", "who wins cheap + code + all of it")

When the ask is a full head-to-head rather than a price question, score it explicitly instead of narrating:

1. Fix dimensions and weights to the user's actual constraints, not to a generic benchmark — for a
   student on a hard budget a usable weighting was coding 25, research 15, volume/quota 15, cost 20,
   images 10, automation 10, ecosystem 5.
2. Score each candidate 0-10 per dimension, compute the weighted total in code, and report the gap as a
   percentage ("+23.7% vs Claude Pro") instead of an adjective.
3. Name the dimensions the winner LOSES, score beside each. A verdict that lists only wins reads as
   marketing and gets re-asked.
4. Normalise cost on one job mix (100 jobs at 20k in / 5k out) before comparing paid API, flat
   subscription and a self-built multi-engine stack, and state the free-tier share that shrinks the paid
   part.

### Stack vs one frontier model ("we all of us vs model X")

When the question is the whole stack (planner + coding seat + free engines + search) against a single
frontier model, a blended price per job is the wrong answer — price each job class at the seat that
actually carries it, then give the multiple per class:

- light/boilerplate jobs → free engine: `$0`, so the multiple is unbounded, say "free" and stop.
- heavy coding → the paid coding seat's measured cost per job (~$0.001–0.008).
- planning/writing → the planner's own per-job cost (~$0.005 on flash with cache reads).
- Multiply each by a realistic monthly volume (100 jobs) before quoting savings; the owner reads a
  per-job figure as a monthly one at least once.

Keep a **separate `untested` column** for the frontier model wherever you have no key: Thai writing
quality, figure accuracy, coding pass rate and latency stay literally `untested` or `❓`, never inferred
from its benchmark reputation or price. Estimating a competitor's quality from a leaderboard row is the
one thing that turns a cost comparison into marketing and gets re-asked. Do name — with the measurement
that proves it — the axis where the stack **loses**: long agent loops and multi-file projects are where a
frontier model's advantage is real, so the honest verdict is "60–268× cheaper on recurring work, loses
on long-horizon coding", not "we win".

When a comparison doc already exists (`TEAM_VS_*_52.md` and friends), append a dated update section to
it and recompute only the rows whose inputs changed; a second parallel doc makes the older numbers
unfalsifiable. Say at the top whether the update included new runs or only recorded ones.

Prefer the vendor-independent normalised figure when it exists: Artificial Analysis publishes
`Cost per Intelligence Index task` per model page (Carbon ≈ $5.48/task, DeepSeek V4.1 Flash ≈ $0.60/task),
which ranks models better than a hand-rolled token estimate — keep the 20k/5k job mix for the user's own
budget question, where the answer must be in their units.

Quote a model's intelligence number only from the board that published it, and say plainly when a new
model has no coding score yet — several 2026 launches publish agentic/OSWorld/Terminal-Bench rows with no
coding index at all.

## 6. Verify real spend against the account

```bash
# ON THE HOST (owner's shell or console) — the .env is only readable there:
set -a; . /root/.hermes/.env; set +a
curl -s https://api.deepseek.com/user/balance -H "Authorization: Bearer $DEEPSEEK_API_KEY"
```

Do **not** wrap this in `ssh root@… '<shell command>'` from a sandbox that talks to the host through a forced-command
bridge: the bridge expects a JSON request, so a plain shell string comes back as `{"ok": false, "error": "bad json"}`
and reads like a dead endpoint. Two working routes: (a) the owner runs the snippet above himself — on Windows the same
call is `curl.exe -s https://api.deepseek.com/user/balance -H "Authorization: Bearer <his key>"` — and reports only the
`total_balance` number; or (b) copy `state.db` into the shared tree (section 1) and compute from tokens. Never ask him to
paste the API key into chat to save a step; a key pasted there is burned and has to be rotated.

Returns `total_balance`, `granted_balance`, `topped_up_balance`. That is remaining credit, NOT a usage history — never present it as spend per day. It is the only account-side evidence available, so quote it as a balance check, not a bill.

### Balance → runway ("how many jobs can my credit do?")

Convert the balance into capacity instead of leaving it as a number. Cost one job as
`(miss_in*(1-c)*p_miss + miss_in*c*p_hit + out*p_out)/1e6` with a **stated** cache share `c` (0 or 0.8;
agent loops sit near 0.8-0.97, short chats near 0), then report tasks-per-balance for three job
profiles — small 3k in/800 out, medium 20k/5k, large 100k/20k — at both peak and off-peak.

Then translate to runway: `months = balance / (jobs_per_month * paid_share * cost_per_job)`, where
`paid_share` is the fraction that actually reaches DeepSeek (when the stack routes most work to free
engines, use 0.2-0.3, not 1.0). Two levers worth naming in the answer: off-peak halves the rate, and a
cache hit is ~50x cheaper than a miss — so overnight batch work is the cheapest spend the account can
make.

Sizing sanity check for this stack: free engines absorb roughly 70% of jobs, so a ~$4 top-up covers
300-600 jobs/month for several months. State the free-tier share explicitly or the runway looks ~3x
too short and the user tops up for no reason.

## 7. Runtime cost guard (warn the user the moment an expensive model is live)

A figure in a report does not stop a run; an in-band warning does. Hermes exposes shell hooks that inject text into the next LLM turn — that is the reliable place for a spend alert, because it fires in the same turn the model changed, on every surface (CLI, gateway, dashboard).

- Script: `scripts/model-cost-guard.py` (drop into `$HERMES_HOME/agent-hooks/`, `chmod +x`).
- Config: `hooks.pre_llm_call: [{command: …/model-cost-guard.py, timeout: 15}]` plus `hooks_auto_accept: true`.
- Read the active model from **`sessions.model`** in `state.db` (same row carries `estimated_cost_usd`) — NOT from `config.yaml`. A `/model` switch is stored per session, so config keeps reporting the startup default and silently misses the switch the user actually made.
- First-use consent: a non-TTY gateway skips an unapproved hook. `hermes hooks list` / `hermes hooks doctor` show `not allowlisted`; approval lands in `$HERMES_HOME/shell-hooks-allowlist.json` either from a TTY prompt (`hermes hooks test pre_llm_call`, answer yes) or from `hooks_auto_accept: true` when the gateway next starts. `HERMES_ACCEPT_HOOKS=1` on `hooks test` alone does not write the file — so verify with `hooks doctor` after the user-run restart, not before.
- Keep a per-session cooldown (~30 min) and emit `{}` when nothing is worth saying: every injected banner is a prompt-cache break and a token cost of its own.
- Test both branches without touching the live model via a `COST_GUARD_TEST_MODEL` override piped through the script with a real `session_id`.

## 8. Pitfalls

- Confirm the product name before comparing. Users type model names from memory or dictation and they arrive mangled ("Hydragon"/"Hydragen" was Gemini 4 Hydrogen); searching the mangled string returns unrelated companies and reads as a denial. Search the family plus generation, then quote the real model — and if two tries still miss, ask for the link or screenshot instead of a third guess.
- Never generalize a free tier across a model family, or a launch-week price across months: both move, and both are exactly what the user re-checks.
- **A research run that failed its own number gate is not a price source.** When the stack's research pipeline ends `critic=FAIL` on a pricing question, do not quote its tables — fetch the vendor's pricing page with `web_extract` and build the row from that, then say in the reply which source you trusted and why. Same rule for the reverse direction: do not answer a "what does X cost" question from a leaderboard snippet when the vendor page is one call away. Before quoting a per-job figure, check the model's prompt-length tier — several vendors bill the whole request at 5× the short band once the prompt crosses a threshold (Claude Haiku 5.5 at 100k), so an untrimmed digest can turn the cheapest seat into the most expensive one.
- `estimated_cost_usd` in state.db is computed at **off-peak** rates. Verified: recomputing flash at off-peak reproduced the stored total to the cent. Real bills can be up to 2× — say so rather than presenting the stored number as final.
- Cache reads dominate agent workloads (measured 97.5% of tokens). Always report the cache-hit ratio; it is why DeepSeek wins on agent work and loses on short chat.
- Thinking tokens are billed as output. Reasoning-token share explains most of the output cost.
- Do not compare a subscription to an API price as if identical: Claude Pro has 5h + weekly caps and no API, so it cannot run an agent loop. Anthropic publishes no message count — never invent one. The comparison also cuts the other way: at **heavy chat volume a per-token stack can exceed a flat subscription** (measured here: light ≈0.2×, medium ≈0.35×, heavy chat ≈1.24× a $20 plan) — quote the crossover instead of claiming "always cheaper", and say which side of it his current habit sits on. **A consumer AI plan never upgrades an API key either:** Google AI Pro raises limits only inside the AI Studio web app and adds a *claimable* $10/month Google Cloud credit that must be linked to a Cloud Billing account (a new Prepay account needs $5 funded first) before it pays for anything; Google One AI credits are a separate system AI Studio cannot spend, and Plus/family members are ineligible for API credits. No API call reports a key's tier — the check is the AI Studio billing page (Free tier vs Paid tier) or one real call against a paid-only model — so treat "I bought Pro" as a billing question, not a quota raise. Expected free-tier symptoms on such a key: image and deep-research models answering `429` with `limit: 0`.
- All-in cost must include the VPS ($3/mo for Kamin) — he asks for it explicitly; convert to THB when asked (rate from `open.er-api.com/v6/latest/USD`).
- Scale measured windows correctly: a 2-day total becomes monthly `×15` and annual `×180` (`365/2`). Multiplying a per-2-day figure by 12 understates the year by 15x — derive the factor from the window size, never assume the window is monthly.
- Do not upsell deepseek-v4-pro as an upgrade: it costs 4.4x more and scores BELOW flash on the intelligence index. The lever on cost is doing fewer or shorter agent turns, not a pricier model.
- **On a long chat the bill is mostly the conversation's own context, not the engines.** When the owner says "I'm $N in",
  separate the ledger's engine spend from the planner's per-turn cost before explaining anything: work logged to engines
  can be cents while the remainder is the agent re-sending a growing transcript every turn. Give the per-turn table at a
  few input sizes (10k / 30k / 50k / 80k tokens × peak/off-peak × cache 0%/90%) so the lever is visible — shorten or
  restart the thread, work off-peak, and let cache hit — instead of implying a model swap will fix it. A model swap moves
  the per-token rate a few tens of percent; thread length moves the bill several fold.
- When a budget-derived figure looks too tidy (savings exactly matching a round ratio), re-derive it from tokens, not from a previously rounded number.

## 9. References

- `scripts/model-cost-guard.py` — the pre_llm_call hook above, ready to install.

- `references/competitor-pricing.md` — Claude / Gemini / OpenAI / xAI list prices, free-tier terms, and the source URL for each; verify before quoting, it is a fallback snapshot.
- `references/capability-vs-cost.md` — how to read the Artificial Analysis leaderboard and last-known intelligence / cost-per-task scores.
- `references/version-ab-testing.md` — new-checkpoint questions: alias auto-switch check, A/B old vs new via pinned ids on one provider, reusing the team scorers, output-token bloat and reasoning-effort levels.
