# Agent (pay-as-you-go) vs flat consumer subscription

Use when comparing the cost of running Hermes (or dsh) with an API key against a consumer AI
subscription — "how much am I spending per chat / per day", "is this cheaper than Pro",
"who gets more usage for the same money".
Re-fetch every rate card before quoting; they change.

## 1. Measure the real spend — the ledger already exists

Do not estimate from chat-sized token counts. The full recipe for reading the ledger (Hermes
`~/.hermes/state.db` → `session_model_usage`, the `dsh` session logs under `~/.dsh/sessions/*/session-*/
session.v4.jsonl.zstd`, the balance endpoint, and the WAL/dedupe traps) lives in the `hermes-agent`
skill, reference `usage-and-cost-audit.md`. Load that one first; it is the canonical source.

What this skill adds on top of it — the parts that decide a buy/don't-buy answer:

- Run `scripts/hermes_usage_report.py <path-to-state.db>` for the aggregate (model/task/day/session
  cuts, per-session percentiles, peak-vs-off-peak re-price of the same tokens). Copy the db to the
  workspace first (`scp host:~/.hermes/state.db /tmp/`) and query locally — heredoc-over-ssh costs a
  round trip per fix.
- **Split `task` before quoting a per-chat number.** `background_review` alone ran 20–25% of total
  spend on an active day; that overhead belongs in the TCO, and naming it is usually the first
  actionable finding (it is tunable, the main turns are not).
- **Balance is runway, ledger is history.** The endpoint only moves in cents — use it for "how many
  more days of this", never to derive per-call cost.
- **These figures are floor-level.** Hermes prices at off-peak; report [estimate, 2 × estimate] and
  convert the peak windows to the user's clock so they can shift heavy jobs.

## 2. Reconcile the estimator against the rate card

Hermes's `estimated_cost_usd` reproduces the **off-peak** card exactly (a hand recompute matched to the
cent). It is not peak-aware. Peak rates are 2x and cover **01:00–04:00 and 06:00–10:00 UTC,
Monday–Friday** (not weekends/holidays). Therefore:

- Real bill ∈ [estimate, 2 × estimate]; the top of the range applies to work inside those windows.
- State the range and convert the windows to the user's local time (UTC+7: 08:00–11:00 and
  13:00–17:00) so they can act on it — running heavy jobs off-peak halves the bill.
- Never present the estimate as "what you paid".

## 3. All-in TCO, not marginal token cost

Add the fixed infrastructure the user actually pays for (VPS, proxy, storage). Compute:

- per API call = API cost ÷ api_call_count
- per chat = API cost ÷ sessions (+ that month's server ÷ sessions-per-month)
- per day / per month, and month × 12 for the annual figure

Measured reference point on a DeepSeek-flash agent stack (heavy multi-tool use, 97.5% cache hits):
~$0.0008 per call, ~$0.03–0.04 per chat, ~$0.7 per day, ~$20/month at a heavy-every-day pace, and the
server share lands at ~18% of total. Treat those as sanity anchors, not constants.
Take the user's own infra figure as given and label it user-supplied — there is usually no billing
integration to verify it, and inventing one is worse than citing theirs.

## 4. Price the same workload on the alternatives

Feed the measured token triple — cache-miss input, cache reads, output — through each provider's card.
Cache-read price dominates for agent traffic (the agent resends context every turn), so a provider
cheap on input but expensive on cache reads loses badly.

Same measured traffic, relative cost:

- DeepSeek flash (off-peak) = 1x; peak = 2x
- Claude Haiku-class ≈ 1.3x — the only real competitor per token, and it loses on capability for
  agentic loops
- Gemini Flash paid ≈ 8–10x
- Sonnet-5.5 / Gemini 4 Carbon ≈ 15–20x
- Sonnet-4.6 / Opus-class ≈ 30–40x

Also give the blended rate ($/1M tokens over the whole measured mix) — it is the single number users
reuse when they size a budget.

## 5. "Who gets more usage for the same money?"

- Convert the budget into units the user can picture: calls, chats, millions of tokens, cost per 1
  local-currency baht.
- Subscriptions publish **multipliers and caps, not counts** ("at least 5x Free per 5-hour session",
  weekly caps, "no fixed message count"). Do not invent a message count; compare published caps,
  included products, and API availability, and say the count is undisclosed.
- Free tiers have two disqualifiers worth checking every time: a data-training clause (consumer free
  tiers commonly state usage improves their products) and exclusion of the flagship model from the
  free column. An unpublished rate limit (Gemini free-tier RPD lives only inside AI Studio) cannot be
  verified — for an always-on agent, unverifiable limit = disqualifier.
- The decisive axis is usually **automation, not price**: consumer plans have no API, so an agent
  stack cannot use them at all, whatever the headline savings.

## 6. Scenario math (fallback when no ledger exists)

Three levels, labelled peak/off-peak, in USD and local currency:

- light chat: ~2M cache-miss input + 0.5M output → well under $1/mo
- real use: ~10M cache-miss + 5M cache-hit + 1.5M output → a few dollars/mo
- heavy agent: ~30M cache-miss + 60M cache-hit + 3M output at peak → low tens of dollars/mo

Say which level matches what they actually did if the ledger exists — the scenario table is only for
the case where it does not.

## Caveats to state out loud

- Agent turns resend the whole conversation plus tool output on every call, so token volume is 2–5x a
  plain chat of the same length; cache hits are what keep that affordable, and a context that keeps
  changing (long tool outputs) pays cache-miss rates.
- Flat subscriptions bundle things tokens cannot buy: image/video models, storage, streaming, IDE and
  desktop integrations. Compare value, not only cost per token.
- Free/cheap API access that trains on your data is not "cheaper" for business or client code — say so.
- Never claim a paid capability for the current setup without checking the live tool list; if it needs
  a provider key, say so and offer to configure it.
