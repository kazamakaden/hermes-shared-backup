# Deep-research / search API candidates

Decision table for picking a research provider for the DEEP-RESEARCH seat. Measured with one
identical question set, sequential per provider, on a free plan. Re-measure before trusting a
row — free tiers move, and a plan gate can appear without a price change.

## Verdict table

| Provider | Endpoint that works | Latency | Sources | Free capacity | Cost after free | Verdict |
|---|---|---|---|---|---|---|
| Exa `type: deep` | `POST api.exa.ai/search` | 3–16 s | 10 results | $10 credit/mo ≈ 800 queries at $0.012 | $12–15 per 1k | primary for depth |
| Linkup `depth: deep` | `POST api.linkup.so/v1/search` `outputType: sourcedAnswer` | 25–31 s | 9–12 | 4,000 queries | $0.25–2.50/request | backup: quota, not speed |
| Tavily `search_depth: advanced` | `POST api.tavily.com/search` `include_answer: true` | 0.2–0.3 s | 6 | 1,000 credits/mo (advanced = 2) | $0.008/credit | backup: fast short answers only |
| Jina DeepSearch | `POST deepsearch.jina.ai/v1/chat/completions` | 115 s | 100+ | 10M tokens ≈ 58 queries | token-based | reject: too slow + CC-BY-NC |

## Keyless MCP endpoints (credential-free, go first in the chain)

| Endpoint | Tool | Latency | Sources | Payload shape |
|---|---|---|---|---|
| `POST https://mcp.exa.ai/mcp` | `web_search_exa` (`query`, `numResults`) | 0.39–0.76 s | 8 | plain text blocks: `Title: … URL: … Highlights: …` |
| `POST https://mcp.parallel.ai/mcp` | `web_search` (`objective`, `search_queries[]`) | 0.67–0.83 s | 10 | **raw JSON**: `{search_id, results:[{url,title,publish_date,excerpts[]}]}` |

Both return sources plus excerpts, never a synthesised answer — a writer seat still has to write and a critic
still has to check numbers against the digest. Send `Accept: application/json, text/event-stream`; the reply is
SSE-framed.

**A JSON payload must be normalised before anything trims it, or the report becomes hollow while looking sourced.**
Raw `parallel` JSON of 27,789 chars fed to a blank-line block trimmer kept 678 chars (2%): each result is one
giant line, so the block scorer finds nothing worth keeping, the writer receives almost no facts, and the output
is a fluent report with citations attached to claims nothing supports. Flatten each record to
`[title]\nURL: …\nวันที่: …\n<joined excerpts, ≤1200 chars>` first; the same run then retained 93% (12,594 chars).
Treat the trim retention rate as a live health signal: a healthy run keeps 26–94% depending on padding, so a
sudden drop to single digits means the *payload shape* changed, not that the question was narrow.

**One provider is the fast path; both providers is the default.** Same question, sequential: `parallel` alone →
10 URLs → 4,493-char report, 5 cited URLs, 27 figures; `both` (exa + parallel) → 18 URLs → 8,138 chars, 9 cited
URLs, 75 figures, at +0.45 s of search time and the same $0. Neither arm invented a figure, so the wider arm wins
on evidence density rather than correctness. Wire `both` as the default and keep the single MCP as the fast/
fallback path.

## Provider quirks that cost a run

- **A wrapper error is not an engine answer, and a bridge hop fails transiently.** A writer step that returns
  `BRIDGE-ERR` after ~20 s with no provider error is the ssh hop, not the writer: re-running the same payload
  completed in ~39 s and produced the report. Retry the hop once before blaming the seat or the digest, and keep
  the three outcomes separate in any log (`BRIDGE-ERR` / `no engine=` / real answer).

- **Async endpoints fake a fast success.** `linkup /v1/research` and `tavily /research` answer in
  <1 s with `{"status":"pending","id":...}`. A sync-shaped adapter reads that as an empty answer
  and reports a 0.3 s "failure" (or worse, a 0.3 s "pass"). Detect a task id, poll
  `GET /v1/research/{id}` (status `pending|processing|completed|failed`) and time the whole
  submit→complete window. Real numbers: Linkup `/research` completes around 120 s even at
  `mode: answer, reasoningDepth: S`; the synchronous `/v1/search` deep path returns in ~30 s.
- **Linkup request schema is enum-strict.** `mode` ∈ `answer|auto|investigate|research`,
  `reasoningDepth` ∈ `S|M|L|XL`, `outputType` ∈ `sourcedAnswer|structured`, query field `q`.
  A wrong enum returns 400 with a `VALIDATION_ERROR` list — read it instead of guessing again.
- **Tavily gates one endpoint, not the plan.** `/research` can return `"This request exceeds your
  plan's set usage limit"` on a free plan whose `/usage` still shows `usage 0 / limit 1000`;
  `/search` on the same key works. Treat "endpoint exists" and "endpoint is on the plan" as two
  separate tests; a transient 432 on the first call is not proof either way — retry once.
- **Exa counts results, not an answer.** The deep response has `results[]`, `costDollars` and no
  `answer` field. Score it on result count + text length, and read `costDollars.total` for the
  real per-query price instead of assuming the list price.
- **License is a hiring rule, not fine print.** Jina's free tier is CC-BY-NC: non-commercial only.
  A provider that is fast and free but NC-licensed fails commercial work outright, so check the
  license before the benchmark.
- **Free credits convert to queries.** Capacity = free credit ÷ measured cost per query
  (Exa $10 ÷ $0.012 ≈ 833; Jina 10M tokens ÷ 171,502 ≈ 58). Always publish that number; "free
  tier" alone hides a 58-query ceiling.

## Hire protocol (blind, same yardstick)

1. Fix one question set (3 is enough) that matches real work, not trivia.
2. Run providers **one at a time** on the same questions; never let the provider see that it is
   being evaluated, and never mix arms in one run.
3. Score each row: `ok` (answer non-empty) · `sec` · `cites` (unique URLs/sources) · `words` · cost.
4. Thresholds: ≤60 s, ≥3 sources, ≥150 words, cost inside the free balance. Fail any one → out.
5. Wire the winner as the default `kind`, and leave 2 named fallbacks with the reason they exist
   (quota vs speed), so the router swap is mechanical.
6. Re-run the same protocol when a plan changes; publish latency + capacity + license with the choice.

## Router wiring shape that worked

`kind: deepresearch` short-circuits the normal engine chain: call the adapter directly, then fall
through provider→provider before failing. Because the adapter is a plain script
(`bin/deep_research.py --provider X --query "$(header JOB)"`), `DRY_RUN=1` proves the pick without
spending a call, and a fired provider is refused inside the adapter as well as absent from the chain.
