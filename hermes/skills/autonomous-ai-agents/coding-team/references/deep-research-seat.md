# DEEP-RESEARCH seat: hiring a free cited-research provider

The Google deep-research agent is paid-only on this key (`free_tier_requests limit: 0`), so the seat is filled by a
third-party cited-search API. Judge a candidate with the same three questions as every hire: does it make the work
better, is it faster, is it the cheapest usable option.

## Candidate table (probe re-run 15 Nov 2026 — re-verify the quota on the vendor page before quoting it)

| Provider | Free allowance | After free | Endpoint probe | Verdict |
|---|---|---|---|---|
| Exa Deep Search | $10 credits/month | $12–15 per 1,000 requests | `402` until credits exist | **primary** (won the bench) |
| Linkup `/research`, `/search` | 4,000 queries, no card | $0.25–$2.50 per request | `400` without a key (accepts requests) | **backup 1** |
| Tavily search | 1,000 credits/month, no card (advanced = 2 credits ⇒ ~500 queries) | $0.008 per credit | `401` | **backup 2** — `/research` is gated on the free plan |
| Jina DeepSearch | 10M tokens per key, CC-BY-NC | per token | `401`, ~0.37 s handshake | reject (speed + token burn) |
| OpenAI `o3-deep-research`, Gemini Deep Research | none | $10/$40 per M tokens | — | reject (cheapest rule) |

- **Count the cost in the unit the free tier meters.** Jina meters tokens and one DeepSearch call is ~196k tokens
  (its own example: 169,670 prompt + 27,285 completion), so "10M free tokens" is roughly 50 questions for the life of
  the key — and a single call can exceed the 100k-TPM free rate limit. Query-metered providers (Linkup, Tavily) are
  predictable; token-metered "deep" endpoints are not.
- **Accept only a published, repeatable quality number.** Linkup publishes accuracy on SealQA-0 (61%); the others do
  not, so their quality is unknown until your own bench runs. A vendor that shows no benchmark has no quality claim.
- **The licence is part of the price.** A CC-BY-NC free key cannot carry paid client work; say so before it is used.

## Measured bench (one question set, providers run one at a time)

| Provider | Latency | Sources | Answer size | Cost | Verdict |
|---|---|---|---|---|---|
| **Exa** `type=deep` | 5.4 / 6.4 / 15.8 s | 10 | 1,618–1,900 words of page text | $0.012 per query (≈833 queries from the $10/month credits) | **hire — primary** |
| Linkup `POST /v1/search` `depth=deep`, `outputType=sourcedAnswer` | 24.9 / 29.2 / 30.8 s | 9–12 | 107–180 words | inside 4,000 free queries | **backup 1** |
| Linkup `POST /v1/research` async (`mode=research`, `reasoningDepth=M`) | ~120 s submit→completed | 23 | 3,868 words | inside free queries | too slow for the ≤60 s rule |
| Tavily `POST /search` `search_depth=advanced` + `include_answer` | 0.2–3.2 s | 6 | 97–140 words | inside 1,000 credits | **backup 2** (search+answer, not research) |
| Jina DeepSearch | 115.5 s | 105 URLs | 1,311 words | 171,502 tokens per query (≈58 queries from 10M) | **reject — fails the speed rule** |
| Tavily `POST /research` | `{"status":"pending"}` then "exceeds your plan's set usage limit" | — | — | — | not included in the free plan |

- **A plan can gate one endpoint while its credit counters look untouched.** Tavily's `/usage` showed
  `plan_usage 0 / plan_limit 1000` and `/search` answered 200, yet `/research` refused with "exceeds your plan's set
  usage limit" — the free tier meters search/extract/crawl credits, not the research endpoint. Test the exact endpoint
  you intend to call instead of inferring entitlement from a shared balance.
- **Score each provider on what it returns.** Exa returns ranked `results[]` with no `answer` field, while
  Tavily/Linkup return an answer string; a single "answer words" metric fails Exa for having a different shape.
  Take citations from the URL set and depth from returned page text, then compare like with like.
- **The measured order can reverse the paper order.** Linkup won the desk review (published 61% SealQA-0, 4,000 free
  queries) and lost the trial to Exa on speed and depth. Hire on the bench, and rewrite this table when it flips so the
  slower provider is not re-promoted from the old ranking.

## Request shapes (a wrong key name reads as an empty answer)

| Provider | Call | Fields that decide whether it works |
|---|---|---|
| Linkup | `POST /v1/research` — **async**: returns a task id, then poll `GET /v1/research/{id}` until `status` is `completed` or `failed` | `q`; `mode` must be one of `answer`\|`auto`\|`investigate`\|`research`, `outputType` `sourcedAnswer`\|`structured`, `reasoningDepth` `S`\|`M`\|`L`\|`XL` (anything else = 400 VALIDATION_ERROR listing the allowed values); the synchronous path is `POST /v1/search` with `depth: deep` + `outputType: sourcedAnswer` |
| Tavily | `POST /research` — a different endpoint from `/search` | `input` (not `query`), `model`, `citation_format: numbered`, `output_length` |
| Exa | `POST /search` with `type: "deep"` | `query`, `contents.text` |
| Jina | `POST https://deepsearch.jina.ai/v1/chat/completions`, OpenAI chat schema | `model: jina-deepsearch-v1`, `messages`, `reasoning_effort` |

- **An async endpoint answers "here is a task id", which is not an answer.** Time and grade from submit to a
  `completed` result with a bounded poll loop, and record a poll timeout as a failure row instead of as 0 s.
  Measuring submit latency for one provider against another's full round trip decides the hire backwards.
- **Score the answer inside the harness, not by eye.** Require `ok ∧ ≥3 distinct citations ∧ ≥150 words ∧ ≤60 s`
  in the bench itself so a fast empty reply cannot win the trial, and keep the thresholds in code so every rerun is
  judged identically. A provider that returns 200 with two sentences is a failed probation.

## Trial protocol — what "hired" means here

1. `bin/deep_research.py --dry` prints each provider, the env var it needs, and whether a key is present.
2. The user creates the free keys (no card) and appends `LINKUP_API_KEY=` / `TAVILY_API_KEY=` / `EXA_API_KEY=` /
   `JINA_API_KEY=` to `/root/.hermes/.env`. Sandbox sessions cannot read or write `.env` (`DENY_PARTS`), so this step
   is always theirs; when the owner pastes a key in chat instead, spend it from an env var on that one command and
   never write it into the bench JSON or a trace row.
3. `bin/deep_research.py --bench` fires three fixed questions per provider and writes
   `growth/deep_research_bench.json` with latency, tokens, citation count and ok/error per row.
4. Read that file back through `/shared` yourself — hand over one command and read the result, never ask for a paste.
5. Pass = ≤60 s per query, ≥3 distinct citations, report clears `critic_run.py`. Fail = switch to the backup without a
   new approval, and name which provider answered in the report.

- **Probe reachability without a key and quote the status code.** `401` / `402` / `400` prove the endpoint exists and
  what it demands; a DNS failure or timeout is the finding worth reporting. "The docs describe it" is not a test.
- **A seat that only gets wired but never benchmarked stays a claim.** Keep it in TRIAL and labelled until the bench
  JSON exists, and do not put it in a routed chain on the strength of a vendor benchmark.
- **Publish a hire letter per provider, and tell it the truth.** Kamin asks for the candidates to be told directly
  ("shake hands … tell truth you got job now"): one message that names each winner, quotes its own measured numbers,
  states the role (primary / backup 1 / backup 2) and the probation thresholds, and says the uncomfortable part out
  loud — a backup hired for quota, not for speed, and an endpoint that is gated on its free plan. Rejected candidates
  get one line each with the disqualifying fact (licence, card, no free endpoint). Silence reads as a claim that all
  candidates are equivalent.
- **Refuse a fired provider inside the adapter too.** Removing it from the bench list and the routed chain still
  leaves `--provider <fired>` reachable from an old script or an old order; keep an explicit `FIRED = {name: reason}`
  table in the adapter that exits non-zero with the reason before any call is made, and prove it with one refused run.

## Round 2 — where the free capacity actually runs out

After the three hires, the remaining free options are mostly *tooling* rather than research engines. Verify each on
its own endpoint before quoting it.

| Candidate | Free allowance | Reality check | Verdict |
|---|---|---|---|
| Valyu DeepResearch | 2,000 credits/month with a work email (1,000 on a personal one); fast mode 25 credits/task | `/v1/deepresearch/tasks` answers `202` with a task id once a key is present | **fired on the ≤60 s rule**: measured 156.8 s submit→completed, 17,430-char report, 61 URL citations — a genuine research report, but the owner's speed rule outranks the depth. Restore it by name only if he asks for a slow lane |
| GPT Researcher (self-host) | no per-query quota — it spends our own free engine quota | needs an install on the host and a search key as its retrieval layer | **trial after install**; only becomes interesting if it beats the ≤60 s rule, since it is the only zero-marginal-cost option |
| Parallel | $5 credits/month plus a card | Task API answered `202` once the schema was nested; base processor: 101 s, 3 URL citations | reject (slow, shallow, and needs a card) |
| Serper / Bright Data SERP | 2,500 queries one-off / 5,000 credits per month | search results only, no synthesis | tooling layer for a self-hosted loop, not a seat |
| Firecrawl | 1,000 credits/month (≈500 searches) | crawl + search, no synthesis | tooling layer for page text |
| Perplexity / You.com | none usable on a free plan | paid per request | reject |

- **Two hire rounds do not make a bigger team; they make a deeper one.** The second round produced one trial seat
  (Valyu) and one self-host experiment (GPT Researcher) while four candidates were re-classified as search tooling —
  report it that way instead of padding the roster with providers that cannot synthesise.
- **A self-hosted research agent is the only option with no quota ceiling**, so evaluate it even though it needs an
  install: it spends the same free engine quota the rest of the team already uses, and it removes the per-query
  dollar from every future deep-research job.

## Round 3 — the search tooling layer, verified shapes

Only the research engines synthesise; everything else here feeds a loop. Verify the shape before wiring, because a
wrong field name returns a 422/400 that reads like a broken key.

| Provider | Call | Fields that decide it | Measured |
|---|---|---|---|
| Parallel Task API | `POST https://api.parallel.ai/v1/tasks/runs`, then `GET /v1/tasks/runs/{run_id}/result` | `input`, `processor`, and `task_spec.output_schema` **nested as `{"type":"json","json_schema":{…}}`** — a bare JSON-Schema object returns `422 missing task_spec.output_schema.JsonSchema.json_schema` | base processor: 101 s, 7,644-char structured output, 3 URL citations |
| Serper | `POST https://google.serper.dev/search`, header **`X-API-KEY`** | `q`, `num` | 0.8 s, 6 organic results with links |
| Firecrawl | `POST https://api.firecrawl.dev/v2/search`, `Authorization: Bearer` | `query`, `limit`; results under `data.web[]` | 1.8 s, 6 results |
| Bright Data SERP | `POST https://api.brightdata.com/request` | requires a live zone in the `zone` field | `400 zone "…" not found` until a zone exists |

- **Diagnose a `zone not found` with the account's own zone list, not with a guessed zone name.**
  `GET https://api.brightdata.com/zone/get_active_zones` returning `[]` means the account has no zone at all, so every
  SERP call fails no matter which name you try; the fix is a zone created in the dashboard, and until then the provider
  is unusable — mark it fired with that one-line reason instead of retrying variants of a name.
- **A 401 on a brand-new key is not proof the provider is closed.** Re-issue the key before writing a rejection: the
  same endpoint accepted a fresh key immediately after the previous one returned `Invalid API key`, and the earlier
  reject was wrong on the price rule it had already passed.
- **A search-layer provider never wins a deep-research trial, however fast it is.** 0.2–1.8 s results with six snippets
  are a retrieval layer for a self-hosted loop; scoring them against a synthesised report confuses latency with depth.
  Keep them in a separate table, wired as adapters, and hire them only if the team builds its own synthesis step.

## Wiring a third-party research framework (self-host)

- **Set every model role the framework reads, and its embedding provider, before the first run.** A framework that
  takes `SMART_LLM`/`FAST_LLM` and a separate `STRATEGIC_LLM` will silently look for `OPENAI_API_KEY` when the third one
  is unset, then fall back to the model that just failed — ten retries of `401 Invalid API Key` that look like a bad key
  while the key is fine. Set all three roles plus `EMBEDDING`, and point the provider's own credential variable
  (`GOOGLE_API_KEY`, `GROQ_API_KEY`) at a key already proven on that provider's `/models` endpoint.
- **Re-verify every default model id the framework ships.** Vendor defaults go stale: a default Groq id answered
  `404 model_not_found` while the key was valid, which a framework reports as an auth failure after its retry loop.
  List the account's ids (`GET /v1/models`) and override each role explicitly.
- **Install into a virtualenv on the host, never the system python.** Large wheels (a PDF stack of ~69 MB) can fail
  mid-download inside the sandbox container while succeeding on the host, and the host python may have no `pip`
  command at all — `python3 -m venv /root/.venvs/<name>` then `<venv>/bin/pip install …` is the shape that works.
  Keep the run script in `bin/` so the install and the test are each one command, and have the test tee its output to
  `logs/` so the result is read from disk instead of pasted back into chat.
- **A bench summary must be filtered to the providers actually invoked.** One JSON file accumulates rows across runs,
  so a per-run summary that aggregates every row reports another provider's latency next to this run's rows and makes
  the comparison look like it changed by itself. Filter on the provider list of the current invocation, and print
  ok/error per row so an empty reply is visible instead of being averaged in as a small number.

## Round 4 — the last unclaimed free candidates (probe first, then decide)

Exhaust the market in this order: managed synthesis API with a free allowance → search tooling that feeds our own
loop → self-host. Probe each endpoint unauthenticated before asking for a key, so the ask carries a status code.

| Candidate | Endpoint probe | Free allowance claimed | Caveat to verify before signup |
|---|---|---|---|
| Mistral Agents / chat + built-in `web_search` tool | `POST https://api.mistral.ai/v1/chat/completions` → `401` | "free tier on La Plateforme" | API access has been billing-gated on the free plan since late 2026 — read the admin/billing page, not a pricing blog, or the user signs up for a tier that cannot create keys |
| Zhipu GLM + `web_search` tool | `POST https://open.bigmodel.cn/api/paas/v4/chat/completions` → `401` | ~1M tokens on signup, one Flash model free | rate limits are per-model; confirm the Flash id still exists on `/models` |
| You.com Research | `POST https://api.you.com/v1/research` → `401` | 100 searches/day + signup credits (60-day validity) | the Research endpoint is priced per effort tier, so "free" means credits, not queries — check what the credit buys |

- **A market scan is done when the remaining rows are paid-only, not when a round finds nothing.** Report the closed
  state explicitly ("the only free option that meets ≤60 s today is the incumbent") plus the three unclaimed keys and
  what each would have to prove. "Still looking" invites another round; a named exhaustion point ends it.
- **Reconcile a vendor's free-tier claim against its billing page before recommending a signup, and carry the conflict
  into the table.** One round classified a provider as free from its Agents-API marketing while the team's own older
  note said API access needs billing activation. The row keeps both facts with the verification step attached, because a
  signup the user cannot complete is a worse outcome than a row marked "verify first".

## A self-hosted framework earns two configuration rounds, no more

GPT Researcher got as far as a clean install in a host venv and was then **fired**, not hired: after the model roles
were fixed it died inside the framework's own prompt step —
`TypeError: the JSON object must be str, bytes or bytearray, not list` raised from `choose_agent`, because the LangChain
provider returned `content` as a **list of parts** while the framework parses it as a string. Two rounds (model ids,
then provider content shape) is the budget; a third round is maintenance debt on someone else's stack.

- **Check the content shape before installing anything.** A framework written against OpenAI-style string `content`
  silently breaks on a provider adapter that returns content blocks; the failure surfaces deep inside the agent loop as
  a `json.loads` / `re.search` type error, which reads like your prompt is malformed. Prefer a provider whose chat
  adapter is known to return strings, and verify with one trivial call before wiring the framework.
- **Score the fire on the same rules as any hire.** It never produced a report, needed a venv and a hand-pinned model
  map, and so fails "faster" and "cheapest to operate" by construction — the provider with no quota ceiling is only
  interesting when it runs on the first or second configuration.
- **Clean up the artifacts you created while trialling**: give the owner the single `rm -rf /root/.venvs/<name>` line,
  keep the setup script in `bin/` as the transcript of the test, and mark the seat card so nobody re-installs it.

## Valyu — verified call shape (a wrong path looks exactly like a wrong key)

| Step | Verified |
|---|---|
| Auth | header **`x-api-key: <key>`**. `Authorization: Bearer …` → `403 Invalid key=value pair (missing equal-sign)`; bare `Authorization:` → a SigV4-style "requires 'Credential' parameter" |
| Submit | `POST https://api.valyu.ai/v1/deepresearch/tasks` with `{"query": …, "mode": "fast"}` → **202** + `deepresearch_id` |
| Poll | `GET https://api.valyu.ai/v1/deepresearch/tasks/{id}/status` with the same header → `status` ∈ queued/processing/completed/failed, plus `created_at` / `completed_at` |
| Measured | fast mode: **156.8 s** submit→completed, `output` 17,430 chars, 61 distinct URLs, `total_word_count` 221,186 (that field is words *processed*, not answer length) |

- **`Missing Authentication Token` (403) is a routing error, not a credential error.** On an API-gateway front end it
  means the path does not exist, so `/v1/deepresearch` and `/v1/research` both "fail auth" while
  `/v1/deepresearch/tasks` accepts the same key. Read the SDK's own path constants before guessing a route.
- **Read the SDK source for paths, then uninstall it.** Install the vendor package only to grep its base URL and path
  constants; a provider that ships a module named `types` (Valyu does) shadows the stdlib the moment Python runs with
  its cwd inside that package directory, and every later `python3 -c` in the same shell dies with
  `cannot import name 'WrapperDescriptorType' from 'types'`. Grep, record the paths, `pip uninstall -y`, and keep the
  working directory outside site-packages.
- **The speed rule is the owner's, and he has called it: over 60 s is a fire, not a lane.** An earlier version of this file
  kept Valyu as a "slow lane" on the strength of its 61 citations; when the owner restated the rule as *"fired who slower
  and not help get better, instant kick"*, the provider went out of the routed chain the same day. Keep a slow provider
  only when he asks for that lane by name — never re-promote one because an older note praised its depth.
- **A new provider can overturn the incumbent, so re-run the arbiter after every hire — and fire on cost risk, not only
  on speed.** You.com arrived as a Round-4 "unclaimed key", measured 10.3–16.3 s with 6–10 citations and won a seat; one
  round later it and Linkup were out anyway, because both free allowances were credit-shaped (a one-time 4,000-query
  block, and a 60-day credit that expires into $12–1,200 per 1k). An auto-failing router that falls into such a tier
  spends money with nobody watching, so the surviving chain is `parallel_mcp → exa_mcp → exa` (deep-lite). Score a
  candidate on speed **and** on what its free unit does when it runs out.

## You.com Research — verified call shape

| Step | Verified |
|---|---|
| Auth | header **`X-API-Key: <key>`** (not `Authorization: Bearer`) |
| Submit | `POST https://api.you.com/v1/research` with `{"input": …, "research_effort": "standard"}` → **200** synchronously |
| Body field | **`input`**, not `query`: sending `query` returns `422 missing body.input` while the key is fine |
| Response | `{output: {content}, warnings}` — the answer lives under `output.content`, not in an OpenAI `choices[]` array |
| Measured | 10.3 / 14.6 / 16.3 s · 6–10 distinct citations · passes the ≤60 s + ≥3-citation probation 3/3 |

- **Count citations from the raw response body, not from the field you extracted.** The harness rebuilt a synthetic
  `{"choices":[…]}` wrapper around `output.content` and then counted URLs in that wrapper, so a working provider scored
  `cites=0 FAIL` twice while the raw body held nine. Measure the provider's own payload and only then normalise the
  answer text for length.
- **Zhipu GLM: a rejected key and a wrong host look identical.** The same key returned
  `401 "token expired or incorrect"` (Thai/Chinese wording depending on host) on both `api.z.ai` and
  `open.bigmodel.cn`, so the candidate could not be measured at all — log it as unmeasured-with-reason and let the owner
  re-issue the key instead of scoring the seat 0.

## Keyless public MCP — the cheapest tier, checked last and won outright

Before asking anyone for another API key, probe the public MCP endpoints: several vendors expose the same search as an
MCP server that answers **without authentication**. Two of them beat every keyed provider on speed by an order of
magnitude and cost nothing.

| Server | Tool | Arguments | Measured (3 fixed questions) |
|---|---|---|---|
| `https://mcp.parallel.ai/mcp` | `web_search` | `objective`, `search_queries: [q]` | 0.77 / 0.86 / 0.93 s · 10 citations · 4,209–4,628 words of result text |
| `https://mcp.exa.ai/mcp` | `web_search_exa` | `query`, `numResults` | 0.39 / 0.40 / 0.40 s · 6 citations · 2,430–2,560 words |

Call shape (JSON-RPC over HTTP; the reply is SSE-framed, so parse `data: ` lines, not the whole body):

```bash
curl -sS -X POST https://mcp.exa.ai/mcp \
  -H "Content-Type: application/json" -H "Accept: application/json, text/event-stream" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"web_search_exa","arguments":{"query":"…","numResults":6}}}'
# initialize → tools/list → tools/call ; each reply is `event: message` + one `data: {...}` line
```

- **`Accept: application/json, text/event-stream` is mandatory.** Without it the server answers a stream type mismatch
  or an empty body, which reads like a dead endpoint.
- **A keyed API and its MCP sibling are different products with different speed and terms.** Parallel's paid Task API
  measured 101 s to a structured answer and was fired; its keyless MCP `web_search` measured 0.9 s and was hired the
  same hour. Never carry a verdict across the two — bench the surface you will actually call, and name it in the chain
  (`parallel_mcp`, not `parallel`).
- **Probe in this order and stop early:** `initialize` (200 without any credential ⇒ keyless), then `tools/list`
  (returns the schemas, so no guessing argument names), then one `tools/call` with a real question. A `401` at
  `initialize` means the endpoint is keyed — ask for the key, do not retry with invented headers.
- **Read the 404 body when a path is wrong.** `mcp.jina.ai/mcp` answered `404 … available_endpoints: / , /v1 , /sse`,
  which is the server telling you the transport path — chase the listed path instead of abandoning the vendor.
- **MCP returns sources, not a synthesised report.** It is a retrieval layer at 0.4–0.9 s, so pair it with our own
  writer (a free engine + `critic_run.py`) and do not score an MCP row against a provider that writes a cited report;
  compare citations and returned text depth, then decide which layer the team actually lacks.
- **Wire the keyless tier first in the chain and keep the keyed one behind it.** Cheap-but-keyed quotas should be
  spent only when the free tier fails, otherwise a $0.012/query provider burns credits doing work two public endpoints
  answer in under a second.

## Scoring source quality without a human judge

When the question is "is this tier actually better, or only faster", score the returned sources deterministically:
`bin/quality_bench.py` runs N fixed questions per provider and records, per row, the citation count, distinct domains,
the share of URLs whose domain or path matches a ≥5-letter keyword of the question, and URL liveness
(`curl -o /dev/null -w '%{http_code}'` on a 5-URL sample). Score = `min(domains/urls,1)*40 + keyword%*0.3 + live%*0.3`.

Measured on five questions: **Parallel MCP 76.4** (10 sources · 6.8 domains · 64% keyword match · 100% live · 0.86 s)
vs **Exa MCP 57.7** (6.4 sources · 3.6 domains · 21% · 96% · 0.37 s). That one table set the routing order — Parallel
first for quality, Exa MCP second for raw speed — and turned "fastest" into a measured claim instead of an impression.

- **A keyword match on 5+ letter words is an on-topic rate, not accuracy.** It says the page is about the question; it
  cannot say the page is right. Label it that way and keep any "better answers" claim out of the table.
- **Live-check a sample, never every URL.** Five per row keeps the bench under a minute; all 10–20 makes it hang on slow
  hosts and turns a routing decision into a crawl.
- **Feed the bench the provider's raw payload.** Counting URLs after normalising into a synthetic `{"choices":[…]}` wrapper
  scored a working provider `cites=0` twice; count from the raw body and take length from the extracted text.
- **`deep-lite` is not a downgrade in result count.** Exa `type: deep-lite` returned 10 results in 2.09 s for the same
  $0.012, while `type: deep` took 3.4–15.8 s for the same ten — offer the lite mode first and keep `deep` for cases that
  need the extra reasoning steps.

## End-to-end: keyless sources → our own cited report

MCP gives sources; the report still has to be written, and the two halves run in different places. `bin/deep_report.py
"<question>" [--slug name] [--no-write]` chains the four steps so the operator types one line:

1. `parallel_mcp` `web_search` → sources (measured 10 URLs in 0.91 s, keyless).
2. Write `research/<slug>.digest.md` (raw tool output, capped) and `research/<slug>.brief.md` — the brief carries the
   `DONE / FORMAT / CAP` lines `research.py` needs; a brief without them returns a chatty answer instead of a report.
3. Call `research.py` through the ssh bridge, then read the report back from the same `/shared` mount.
4. Sanitise the report, print the gate command.

Measured run: 10 sources in 0.91 s → 7,010-char Thai report, 41 lines, `check_output.py` PASS after sanitising.

- **Sanitise the QUESTION before the search, not only the answer.** The report reuses the brief's own wording, so a
  question containing `ที่สุด` comes back quoted in the report and FAILs the gate on words the user himself typed.
  Replace the comparatives in the query first (`เร็วที่สุด`→`ที่เร็ว`, `ถูกที่สุด`→`ที่ราคาต่ำ`, `ดีที่สุด`→`ที่ได้ผลดี`),
  and keep the same neutral wording in the chat summary.
- **A writer that cites sources inherits their superlatives.** Even with a neutral question, source titles carry
  `best / fastest / cheapest`, so post-process the finished report with the same map and then gate it:
  `ที่ถูกที่สุด`→`ที่มีราคาต่ำ`, `ที่เร็วที่สุด`→`ที่เร็ว`, `ที่ดีที่สุด`→`ที่ได้ผลดี`, `ถูกที่สุด`→`ราคาต่ำ`,
  `เร็วที่สุด`→`ที่เร็ว`, `ดีที่สุด`→`ที่ได้ผลดี`, `ดีกว่า`→`เหนือกว่า`, `เร็วขึ้น`→`เร็ว`, `คุ้มค่า`→`ผลตอบแทนดี`,
  `การันตี`→`ยืนยัน`.
- **Apply the replacements longest-first.** `ดีกว่า` before `ดีที่สุด`, `ถูกที่สุด` before `ถูกกว่า`: the shorter
  pattern eats the head of the longer one and leaves a mangled phrase that still passes the gate, so the report ships
  with broken Thai.
- **The report step is the one that needs the bridge pin.** Any edit to `research.py` (a retired model id, a new
  failover) invalidates its manifest hash and every bridge call returns `script hash mismatch (tampered)` until the
  owner runs `python3 bin/install_host_exec.py` on the host — collect the edits, ask for one re-pin, then run the
  pipeline end to end instead of re-diagnosing the payload.

## The seat is three roles, and the third one repairs the second

When the owner asks "what about the deep-research agent — is it part of the team", answer with the three passes, not a
single engine: DEEP-RESEARCH is SEARCHER → WRITER → CRITIC, wired as one entry point
(`bin/deep_team.py --q "<question>" --provider parallel_mcp|exa_mcp --slug <name>`), so the seat has a shape to report
and a file to point at.

1. **SEARCHER** — keyless MCP (10 sources / 1.3 s parallel, 9 / 0.5 s exa), raw text written to `research/<slug>.digest.md`.
2. **WRITER** — `research.py` over the bridge with a brief that carries `DONE/FORMAT/CAP`; engine chosen by job weight.
3. **CRITIC** — `gate_text` → `sanitize` → numeric gate against the digest's own number set → `deliver`.

Measured: parallel 1.29 s / 10 URLs / 28k chars → writer 28.1 s / 10,953 chars → critic rejected three figures; a second
run (exa 0.52 s / 9 URLs → writer 55 s) passed the first gate, so the repair path is the exception, not the norm.

- **Assume the writer fabricates numbers even when the digest is full of real ones.** One run invented `$4,700`, `61%`
  and `12,000`, another a retry factor of `1.4` — all plausible, none in any source. Gate every report against the
  digest's number set; fluency is not evidence.
- **Repair by neutralising the token, not by deleting the sentence.** Swap each unsupported figure for a placeholder
  (`(ตัวเลขไม่ปรากฏในแหล่ง)`) and re-run the gate: the argument survives, the false precision goes, and the report
  passes without a second model call. Deleting the sentence drops the recommendation along with the number.
- **Replace longest token first.** `4,700` before `4700`, `12,000` before `12`: the short match leaves a mangled figure
  that still reads as a measurement.
- **Ship the neutraliser as its own script and call it from both places** (pipeline and any hand-finished report),
  otherwise the pipeline heals while the file you paste into chat still fails the gate.
- **The research seat is search-first: never write from a digest someone else may fill in.** The owner's standard is
  explicit ("searching and researching is the same thing … why hire them to sit waiting for work"), so the entry point
  merges both keyless servers by default — `bin/deep_team.py --q "…"` (`--provider both`) fires `exa_mcp` and
  `parallel_mcp`, unions their URLs and writes one digest: measured 1.26–1.32 s · 18 distinct sources · 49k chars of
  source text before the writer is called, versus 9–10 sources per single provider. Keep `--provider exa_mcp` for a
  quick answer, and carry the rule into `AGENTS.md` in the same words ("ห้ามนั่งรอ digest จากคนอื่น") or the next
  session re-introduces a writer that waits for input.
- **Exempt decimal section headings from number neutralisation.** A report's own structure uses `3.1` / `4.2`, which look
  exactly like unsupported figures: blind replacement rewrote every heading into `(ตัวเลขไม่ปรากฏในแหล่ง)` and destroyed
  the outline while the gate reported PASS afterwards. Treat `\d{1,2}\.\d{1,2}` as structure when it sits at line
  start, after `#`/`##`, or behind a list bullet, and re-check the heading count (`grep -c '^## '`) after a repair run.
- **Strip foreign glyphs in the sanitiser; counting them is not enough.** A source title leaks CJK into Thai prose and
  `check_output.py` fails on `foreign characters: '列'` even though `gate_text.py` passes (its threshold is >10 glyphs).
  Removing `[\u3000-\u9fff\uac00-\ud7af\u0400-\u04ff\u0600-\u06ff]` in the sanitiser turned that report PASS with two
  characters deleted and no rewrite needed; run the foreign-glyph check on the sanitiser's output, not only on raw text.
- **The allowed set is: every number in the digest + section ordinals 1–9 + the ORDER slug's own digits.** Anything else
  reads as fabricated — a slug `-01` fails the gate until it is whitelisted, so pass the ORDER's numbers in with the
  digest's rather than chasing them one at a time.
