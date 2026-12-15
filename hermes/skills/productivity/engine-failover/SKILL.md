---
name: engine-failover
description: Use when choosing an engine or failover chain.
version: 1.0.0
author: Agent Ka
license: MIT
metadata:
  hermes:
    tags: [routing, engines, quota, failover]
    related_skills: [order-precheck, mcp-audit]
---

# Engine Failover

## When to Use

- Before dispatching a job and the job type is not obviously JSON or a single function.
- When an engine returns 429, empty content, or foreign-script text.
- When switching a paid engine off for unattended runs (`PAID_DISABLED`).

Match the engine to the job, then chain only engines that can actually do that job. A wrong first choice burns quota that the free tiers cannot spare.

## Routing by job type

**Owner rule (Kamin): groq is not an agent seat.** Do not propose groq as an agent/executor, do not promote it as the
recommended engine for a task, and do not silently route agent-shaped work (multi-step, tool-using, seat-based) to it.
It has failed in that role; asking again or re-recommending it reads as ignoring the owner. Groq may only appear as a
last-resort single call for a short, one-shot text job, and only when nothing else in the chain answers.

| Job | First | Then | Never |
|---|---|---|---|
| JSON / strict schema | groq | cer, zai | cf (returns prose, 0/5 JSON) |
| Short code / single function | groq | cf, cer | — |
| Rules stacked in one paragraph | groq | dsh | cer, cf |
| Deep diagnosis / audit | dsh-pro | groq + cer cross-check | free-only if the task must not fail |
| Long-form research | gemini | dsh-pro | openrouter (returns empty or foreign-script text) |
| Thai copywrite / proofread (ฟรี) | ThaiLLM `Typhoon-S-ThaiLLM-8B-Instruct` (~2 s) | `OpenThaiGPT-ThaiLLM-8B-Instruct-v7.2`, `THaLLE-0.2-ThaiLLM-8B-fa` | `qwen3.6-35b-a3b` (504 gateway timeout, 60 s), `Pathumma-…-think` (spews `<think>` — strip it) |
| Frontend / UI (HTML, CSS, React, landing) | gemini | **dsh-pro**, automatically when gemini is dead | — |
| Deep web research / sourced report (API) | keyless MCP (`parallel_mcp` 0.9 s / 10 sources, `exa_mcp` 0.4 s / 6) | exa `type: deep-lite`, tavily `/search` advanced | jina (115 s, CC-BY-NC), gemini/openai deep-research (no free API), parallel Task API (card + 101 s), linkup/you.com (credit-shaped free tier) |
| Security / deny-list gap analysis | cer | groq | zai, cf (vague), dsh (empty) |
| High-volume batch | groq, cer, cf | — | any single paid engine |

## Rules

- **A blank reply is a routing signal, not proof the order was bad.** When one engine returns nothing and another
  answers the same ORDER, the empty engine could not hold the requested line format (strict `PREFIX: <a> | <b>` lines with
  a word cap) — cer held it and returned five concrete items while groq/zai/dsh returned nothing. On the first empty
  return, re-dispatch to cer before rewriting the ORDER.
- **Free engines critique; they do not plan.** Ask a chea engine for an open-ended plan ("how should we grow / what should we build next") and it invents plausible-sounding numbers: a growth review came back proposing to "drop 89.7% to ≤5% by moving to Llama 2-7B", which is nonsense about our own data. Compute the plan deterministically from your own measurements, then hand a free engine the plan plus the FACTS and ask only for `RISK: <failure> | <fix>` lines. That version produced four real holes; the planning version produced fiction.
- **Every reply passes a degenerate-output gate before it can become an answer.** Check, per chain turn: other-script
  glyphs (CJK/kana/hangul >10 in a Thai or Latin deliverable), an n-gram repeated 4+ times (repetition collapse),
  body under ~80 chars, control/replacement characters, letters under a quarter of the text. On a hit, retry that turn
  once with a smaller payload and then mark it FAILED and stop the chain — forwarding a degraded turn is how foreign-
  glyph text reached a deliverable while every step "succeeded". Keep the gate as its own script so it can run on a
  finished artifact too, not only inside the pipeline. Exempt pure punctuation runs (`-----`, `=====`) from the
  repetition check: markdown rules trip it while the body is clean, and a false FAIL teaches everyone to ignore the gate.
- **Name the failure from the provider's own error text.** `429 RESOURCE_EXHAUSTED` is a quota cliff that heals at the
  day boundary (schedule around it or pay); `invalid_api_key` never heals — rotate the key now. Free tiers hit 429
  mid-afternoon after a dozen calls, so a chain that worked at 11:00 reads as "junk engine" at 11:05. Restore the
  exception text in any wrapper that prints only `failed -> next`: without it the whole diagnosis is guesswork.
- **Quota is metered per organization, so extra keys buy no capacity.** Groq states the limit "applies
  organization-wide across all API keys" — five keys on one account share one RPM/RPD/TPM budget, and a chain that
  rotates keys is rotating through the same wall (multi-account key farming breaks provider terms). Capacity comes from
  a *different vendor* or an upgraded plan, never from cloning a key — and "upgraded plan" means the **API** plan: a
  consumer subscription (Google One/AI Pro, ChatGPT Plus, Copilot) is metered inside the vendor's own app and does not
  raise any API key's limits, so a paid subscription plus a free-tier key is still a free-tier key. That key's capacity
  comes from a Cloud-Billing-backed project, plus whatever monthly API credit the subscription hands over — and that
  credit has to be claimed in the console before it pays for a single call. Read the real budget from the response headers
  (`x-ratelimit-remaining-requests` is RPD, `x-ratelimit-remaining-tokens` is TPM, `retry-after` appears only on 429)
  rather than a self-counted estimate: a local counter that only increments on routed calls under-reported a day of
  usage by an order of magnitude, so the guard's "10% used" and the provider's 429 disagreed completely.
- **Gate the payload size before the engine, not after the 413.** Groq's org budget on this account is 8,000 tokens
  per minute, so a single request of ~12k tokens (a 50 KB digest) is refused outright — `Request too large … tokens
  per minute (TPM): Limit 8000, Requested 12269` — and no retry, backoff or extra key makes it fit. Estimate tokens as
  `chars / 3.5` from the digest you are about to send and take that engine out of the candidate chain when the payload
  exceeds ~7,000; the same engine answers a 6 KB digest in 4 s. A cheap engine with a size wall is only ever the
  *small-job* arm, so the chain reads `primary → cheap-if-it-fits → paid`, and the size gate — not seniority — decides
  when the cheap arm drops out. Keep the per-role order explicit on top of that (writer: gemini → groq → deepseek, so
  groq takes over the instant gemini's daily quota dies; coder: groq → deepseek) and prove the arm per tier by reading
  `engine=` out of one real run: the same chain returned groq/4 s on a small digest and deepseek/32 s on the big one.
- **A key that authenticates can still be unable to answer: billing is a third state, not a throttle.** `/v1/models`
  returning 200 proves only that the credential parses. One chat call separated three vendors in a single minute:
  `403 NOT_ENOUGH_BALANCE` (prepaid wallet empty), `402 PAYMENT REQUIRED` (no card/credits on the account), and a real
  answer. Treat 402/403-billing as **never heals without a purchase** — the same class as `invalid_api_key`, the
  opposite of a 429 — and do not add the seat to a chain, cap it in the quota guard, or promise it as a fallback until
  one chat call returns text. The trap that costs the most time: a catalogue listing a model at `$0/Mt` does **not**
  mean it can be called for free — every model on that account answered 403 with an empty wallet, so "free model" and
  "free to start" are different claims and only the chat call settles it. Read the per-model price map straight out of
  the `/models` payload (`pricing.prompt` / `pricing.completion`) and normalise to $/1M before comparing vendors; a
  cheap-looking tier can be undercut 37% elsewhere for the same weights.
- **Triage a suspect key with one credentialed probe before touching code.** `curl -s
  https://api.groq.com/openai/v1/models -H "Authorization: Bearer $KEY"` returning 401 `invalid_api_key` proves the
  key (revoked, rotated, typo'd, or leaked-and-revoked); the same endpoint answering 200 proves the key and moves the
  blame to model name, quota or wrapper. Two keys from the same account where one answers and one 401s is key-level,
  not account-level — say so instead of rewriting adapters.
- **Retired engines hide in helper scripts, not only in the router.** Before declaring a fire effective, inventory every
  engine-selection site: dispatcher, executor, **and single-purpose runners with a hardcoded chain**. A research script
  carrying `ENGINES = [gemini, groq, openrouter]` kept routing to an engine that `route.sh`/`handoff.sh` had already
  blocked, and that is exactly what emitted the junk — the router's fire list never saw the call. Replace the dead seat
  with a funded paid fallback (measured cost per job, daily USD cap) rather than leaving a chain that ends in a retired
  engine.
- **A dollar cap that nothing feeds is decoration — check the writer, not the limit line.** A quota guard can expose both
  axes (requests and USD) and still enforce only one: every call site used `quota_guard.py add <engine>` and none ever
  passed the cost argument, so the day file held counts (`samba: 5`) while the status line permanently read
  `$0.0000/$0.10` — the money ceiling could never fire, and any "we are capped at $0.10/day" claim was false. Verify a
  spend guard by grepping the cost argument at the call sites and by reading today's counter file for a non-zero USD
  value after one real paid run; still zero means the cap does not exist. Audit the key files the same guard is supposed
  to protect at the same time: a key sitting `0644` in a shared directory is readable by every process on the box, so
  `ls -l kb/*.key` belongs in the same check.
- **Quota is a counter keyed by local date, a 70/80 ladder, and a skip file the runner reads.** Warn at 70%, block at
  80%, key the counters by the local calendar day so release is automatic, and write blocked engine names to a file the
  engine runner consults *before* the API call — blocking at the router alone still spends the request. Meter
  pay-per-token engines by dollars, not calls. Recipe: `references/quota-ladder.md`.
- **Split work by weight, not by call count, and enforce the share cap only once it has samples.** Classify each job
  from its own text — code length/multi-file, arithmetic/prices/contracts, schema/SQL ⇒ heavy; rename/format/translate/
  classify/short summary ⇒ light — route heavy to the paid engine and light to the free one, and write the decision to
  the same skip file the runner reads. Boring work is usually high-volume, so a split aimed at "30% of jobs on free"
  quietly becomes 60–70% of calls and drains the free tier: cap the free *share*, not the job count. Enforce the cap
  only after ~4 routed jobs — enforcing it on a 2-job sample pushed light jobs to paid and produced a 1-in-6 free split
  that read like a broken classifier. Prove the switch by reading `engine=` out of one real run per tier; a written
  skip file shows intent, not routing. Table, weights and verification: `references/tier-routing.md`.
- **Pin model IDs and prices from the provider's pricing page, not from an alias that happens to answer.** An accepted
  `deepseek-chat` alias hid the real menu (`deepseek-flash` at $0.15/$0.60 per 1M off-peak, `deepseek-v4-pro` at
  $0.66/$1.98; peak is 08:00–11:00 and 13:00–17:00 ICT on weekdays and bills double, so schedule long paid runs
  outside those windows and mention it once rather than at every job), so cost estimates were guesses and a "pro" tier could not be specified at all. Read the pricing table,
  then compare tiers on the same brief: a pro model cost 1.81× the wall time and returned 46% less text for identical
  gate results, so reserve it for whole-project and cross-team merges and make it clear that it passed the same gate
  before it becomes anyone's default.
- **A vendor's point release usually lands under the same alias — read `/models` before proposing a "switch".**
  When DeepSeek refreshed V4.1-Flash (1017 → 1214) the docs said the call id and price were unchanged and the
  same key's `GET /models` already returned `{"id":"deepseek-flash","name":"DeepSeek-V4.1-Flash",…}` with the
  version badge and `supported_levels [low,high,max]` — so there was nothing to configure, and answering
  "should we switch yet?" from news posts alone would have invented a migration step. For an old-vs-new A/B
  after the alias has moved, the direct API serves only the new version; a reseller listing versioned ids
  (OpenRouter: `deepseek/deepseek-v4.1-flash-1017` vs `-1214`) gives a same-provider comparison, while a
  vendor's free tier can refuse the whole family (`AiError: Model … is not available on the Workers Free
  plan`) — that is a plan limit, not a dead model. Report pass counts **and** tokens/seconds per arm: on the
  same 67-case battery the new version held 67/67 with out 10.5k vs 43k+ tokens and 45 s vs 111 s, and that
  token ratio is the actual saving claim. Store `finish_reason` and output length in the result jsonl — a
  `0/0` row means the scorer could not parse, and `finish_reason: length` with `len=0` is the reasoning
  budget eating the answer (raise `max_tokens` to ~32k and rerun that arm before calling it a capability
  loss). Harness for this stack: `/shared/bin/ds_battery.py` (one model) and `/shared/bin/ds_vs.py` (two arms).
- **Reasoning effort is a string enum, and the cheap tier already runs at `high` by default — so "drop to medium" saves nothing.**
  DeepSeek accepts `reasoning_effort: "low" | "high" | "max"` only; an integer (`100`) is refused outright
  (`Failed to parse the request body as JSON: reasoning_effort: expected value`) because the field is parsed as an enum,
  and thinking mode is on at `high` unless disabled. The provider's own mapping sends `minimal`/`low` → low,
  `medium`/`high`/`xhigh` → high, `max`/`ultra` → max, so the only real token cuts are `low` or turning thinking off —
  promising a saving from "medium" is a no-op. Drive it from a file the runner reads (`growth/quota/effort.txt`,
  spelled as the enum) so any run is reproducible, and judge the arm on machine-checkable answers (unit tests over
  generated code): a five-section prose report passes every gate at any effort and hides the difference entirely.
  Measured on one 9-assert coding bench: flash at default(high) 52.7 s, flash at `max` 36.0 s, v4-pro at `max` 414.3 s
  — all 9/9, so the pro arm bought an 11.5× wall-time increase for zero score. Never promote an effort/tier combination
  without a test-score gain, and state the exact return contract in the brief before scoring: an ambiguous output shape
  (a list aligned with ops, `None` for puts) made a correct implementation score 8/9 and read as a model failure until
  the spec named the shape.
- **A `max_tokens` cap and thinking mode spend the same budget — cap low with thinking on and the body comes back empty.**
  A 900-token cap on a thinking model burned the entire allowance in reasoning and returned zero characters (no code
  block, no error text), which reads exactly like a broken model. Size the cap for reasoning *plus* answer together
  (~4,000 cleared a five-section report) or disable thinking in the same request
  (`{"thinking": {"type": "disabled"}}`). A single-file HTML page needed ~9,000 with thinking off — at 4,000 the
  stylesheet was cut mid-rule and the browser rendered the literal fence markers as the page, which scores near zero
  and reads exactly like a model failure. Measure the trade on a machine-checkable bench rather than assuming:
  thinking off held a 9-assert coding bench at 9/9 in 2.8 s against 52.7 s at the default `high`, while a sourced prose
  report fell to a third of its length and cited one URL that was not in the source — so keep thinking on for cited
  prose and pair `thinking: disabled` with short, structured jobs. Judge a token-saving config only on a bench with
  objective answers; a prose report passes every style gate at any effort and hides the regression.
- **State the expected wall time before launching a `max`/pro arm.** Effort and tier multiply latency — the same 9/9
  coding bench ran 36 s on the cheap tier at `max` and 414 s on the pro tier at `max` — and a foreground run that blocks
  for minutes with no stated estimate reads as a hang. Time one cheap arm, extrapolate, then run the expensive arm in
  the background or announce the bound before starting it.
- **Reuse the same digest prefix to buy the cache discount, and price the two tiers per job.** Input tokens that hit
  the provider's prompt cache cost a fraction of a miss (DeepSeek off-peak: $0.003 vs $0.15 per 1M — 50×), so a job
  family that re-reads the same digest should send it unchanged and first, with the task appended after it. Quote cost
  per job rather than per million tokens when reporting: 1.2k in / 0.7k out is ~$0.0006 on the cheap tier, ~$0.0004
  with a cache hit and ~$0.003 on the pro tier — three orders of magnitude below a single rework, which is the number
  that decides routing.
- **Input tokens are the bill, so trim the digest to the question before sending it — and keep the URL list.** A
  50,091-char digest is ~14.3k input tokens per job; packing only the relevant blocks cut it to 13,470 chars
  (~3.8k tokens, 27%) with the deliverable unchanged on every machine check (5/5 sections, 0 invented figures, 6/6
  cited URLs real) and cost per job $0.0041 → $0.0015 (−63%; −76% when the trimmed digest also hits cache). Method:
  split the digest on blank lines, score each block — query-term hits (+3 each), contains a digit (+2), contains a
  URL (+3), plausible length of 80–2,000 chars (+1), minus nav/boilerplate openers — pack the highest scorers in
  original order up to a char cap (~12k), then append the deduped URL list so citations survive the cut. Keep it a
  script (`bin/digest_trim.py`) wired in as a named step before the writer, and verify the trim on the same gate as
  the untrimmed run: a trim that drops the paragraph holding the only figure the brief needs still passes every
  style check while quietly making the report worse. **Normalise a vendor's JSON payload into readable blocks before
  that trimmer runs**: a provider answering `{"results":[{url,title,publish_date,excerpts}]}` arrives as one
  machine-shaped blob, the blank-line block scorer finds almost nothing to keep, and a 27,789-char digest trimmed to
  678 chars (2%) while the run still reported PASS with a full-length report built on air. Emit
  `[title]` / `URL:` / `วันที่:` / `excerpt` per result and the same digest keeps 93%. When the trim ratio falls under
  ~10%, suspect the payload shape before blaming the query.
- **Order the pipeline sanitise → gate, never gate → sanitise → gate.** Stripping foreign-script glyphs and
  rewriting banned comparatives *before* the number/claim gate turned a fail→regenerate→fail→sanitise loop into a
  single PASS. Each avoided regeneration is a second full writer call — roughly 2× the job cost — and another chance
  to fail on something new, so a “quality gate” that runs first gets paid for twice. Keep the gate strict, keep the
  sanitiser mechanical, and rebuild the allowed-number set from the digest the run actually reads (a trimmed digest,
  not the original).
- **A chain is only as good as its middle pass.** If a pass can return empty (quota, TPM wall), the next pass receives an
  empty slot where its constraints were meant to be and silently drops every rule that pass was meant to carry. Gate each
  pass on a non-empty reply before feeding it forward, and never make a multi-pass chain the default on a free tier —
  measure it against one call on the same tasks first (a 3-pass chain cost 2.63× the wall time, produced 9% more text,
  and emitted rule violations the single call never emitted, while one intermediate pass came back empty in 4 of 5 tasks).
  When a chain is kept for its critique pass, chain it **compactly**: each pass gets the task plus the previous pass's
  output truncated to a fixed cap (~700 chars), never the full digest or transcript again. Replaying one 28 KB digest
  into all three passes cost roughly 24k input tokens per job against ~1k for the capped chain, and the capped version
  ran in half the wall time — same roles, same order, one pass reading one turn.
- **A comparison arm that returned empty is a broken run, not a losing arm.** Record the provider error and an ok-count per
  arm (`ok 2/4`), cap `max_tokens`, pace calls, retry with backoff — then discard runs with missing arms instead of
  comparing them. The same applies to the *search* arms feeding a writer, and there the default is worth settling by
  A/B on one identical question rather than by which provider looks tidier: one keyless source gave 10 URLs /
  4,493-char report / 5 citations / 27 figures, while the two-provider union gave 18 / 8,138 / 9 / 75 at the same zero
  cost and +0.45 s of search — 1.8× richer for no money, so the union is the default and the single provider the fast
  path. Never flip such a default on one failed arm: an `ssh`-bridged writer that returned `BRIDGE-ERR` after 20 s
  answered normally (8,138 chars, `engine=` present) on an immediate re-run, so re-run once and read `engine=` before
  concluding the multi-provider path is broken. A harness that maps an empty reply to `chars: 0` reports rate-limit
  damage as "the arm produced nothing useful", which is how a bad run gets read as a quality result.
- **Promote a seat to coding duty only after executing its output in every language it will carry.** A green
  python battery says nothing about SQL window functions, a generically-typed TypeScript file, or Rust that must
  compile: one case per runtime, run for real — SQL against seeded rows and compared to rows computed in code,
  `node file.ts` (Node ≥22 strips types, so no `tsc` install), `rustc -O -o /root/x file.rs && /root/x` (compile
  the binary outside `/tmp`, which is mounted noexec and turns a good build into `Permission denied`). **Never
  write the expected answer into the brief** — a hand-written expectation scored a correct `top-n` answer as a
  mismatch until it was re-derived from the spec. Size the paid seat's USD cap from the heaviest job class it
  will carry (~0.001–0.008 USD per heavy coding job), not from 0.001 USD text jobs: a cap tuned on the light case
  stops the seat after two or three real coding calls and the guard looks like an unreliable engine. Battery,
  scoring pitfalls and cap arithmetic: `references/heavy-code-qualification.md`.
- **Score generated code by running it, never by reading it.** A collapsed score is usually a one-line runtime defect in
  the output (`for a, b in re.finditer(...)` unpacks a Match object, not a tuple; a renamed function; a truncated code
  block), which a results table renders as "weak engine". Execute the artifact against a canonical case table before
  blaming the model — `python3 bin/code_smoke.py <file> --cases bin/cases/<suite>.json`, exit 1 prints the exact
  exception — then close the loop with `python3 bin/fix_py.py --src <copy> --cases <json> --rounds 2`, which feeds the
  exception (not the whole suite output) back through `research.py` and re-scores: a measured run went 3/12 → 12/12 in
  one 22 s free round. Keep the case table under `bin/cases/` (a table living under `bench/` or `growth/` is gitignored),
  make an expected raise a first-class case, and repair a *copy* — editing the historical artifact makes the previous
  run unfalsifiable. Details: `references/bench-smoke-repair.md`. Before calling a collapsed score a capability regression, regenerate the same order once and smoke the **fresh** output: a 12-case alert traced to a single unpacks-a-Match typo in one saved sample, and the next generation passed 12/12 first try — regeneration separates a one-off defect from a trend, while replaying the saved artifact only re-reports it.
- **An async research endpoint reports success in under a second and answers a minute later.** Linkup
  `/v1/research` and Tavily `/research` return `{"status":"pending","id":…}` immediately; a sync-shaped
  adapter reads that as an empty answer, so the run logs a 0.3 s "failure" (or a 0.3 s "pass" if it only
  checks for JSON). Detect the task id, poll until `completed|failed`, and time submit→complete — the real
  number was ~120 s against ~30 s for the provider's synchronous deep search path.
- **License and per-query capacity are hiring criteria, not footnotes.** A free tier under CC-BY-NC is
  unusable for commercial work however fast it is, and "10M free tokens" is ~58 queries when one deep
  call burns 171k tokens. Convert every free tier to *queries per month* (credit ÷ measured cost/query)
  before ranking, and re-measure when a plan page changes — free tiers move silently.
- **Probe the keyless tier before asking anyone for a key.** Vendors increasingly expose their search as a hosted
  MCP server that answers with no credential: `POST https://mcp.exa.ai/mcp` (`web_search_exa`) and
  `POST https://mcp.parallel.ai/mcp` (`web_search`) returned 6–10 sources in 0.39–0.93 s where the same vendors'
  keyed deep endpoints took 3.4–15.8 s. Probe in order — `initialize` (200 without auth ⇒ keyless), `tools/list`
  (argument names, no guessing), one `tools/call` — and send `Accept: application/json, text/event-stream`, because
  the reply is SSE-framed and a plain JSON Accept reads as a dead endpoint. They return sources, not a synthesised
  answer, and carry no SLA, quota counter or support: they go **first** in the chain with a keyed provider behind them.
- **The shape of the free unit decides what a failover costs.** Query-metered grants are safe to chain; credit-shaped
  ones — a one-time block (4,000 queries) or an expiring balance ($100 for 60 days) — turn an automatic failover into
  unattended spending the moment they lapse ($0.25–2.50 per request, $12–1,200 per 1k). Prefer the provider whose free
  unit renews monthly, and when a credit-shaped provider is kept at all, put it last and say out loud that the router
  can start paying without being told to.
- Bench candidates one at a time on one fixed question set, and never let the provider see that it is being
  evaluated. Per-provider API quirks, quotas, the scoring thresholds and the router wiring are in
  `references/deep-research-providers.md`.
- **Every FACT line needs a verifiable counterpart in the machine.** If a claim in the answer cannot be traced to a number you measured or a file you can open, it is fabricated regardless of how fluent it reads. Gate the finished artifact against the digest's own number set, and on a hit **regenerate once with a stricter brief** — "copy every figure verbatim from the source; no arithmetic, no rounding; write ไม่พบข้อมูล when the source has none" — before editing the text. A strict regeneration produced a clean pass where in-place editing had already shredded the body twice. Neutralising a figure to a placeholder is the **last** resort: two neutralise-in-place passes turned section headings and mid-sentence clauses into placeholder soup, and the artifact then passed the number gate while being unreadable, which is worse than a visible FAIL. When you do neutralise, restrict it to data-shaped tokens of 3+ significant digits, replace longest-first (`4,700` before `4700`) so no mangled figure survives that still reads as a measurement, and exempt structure in *both* the gate and the neutraliser: section/list markers (`3.1`, `4.2`, bare `1`–`99`) inline as well as at line start, and version triples (`2.1.145`). A line-start-only exemption still shredded inline section references, and a model version string was reported as an invented measurement. Also collapse digit-group spaces in the sanitiser before the gate runs: a source or a model that writes thousands as `6 000` / `1 500` splits into two number tokens, so the gate reports an invented `000` and the run looks like fabrication when nothing was invented (`re.sub(r"(?<=\d) (?=\d{3}\b)", "", text)`). Rebuild the whitelist from the digest the run actually reads — a number set carried over from the previous job's digest flags legitimate figures and sends you editing a correct report. Keep the gate and the neutraliser as standalone scripts so the pipeline and a hand-finished report share one implementation. The fabrication vector to brief against is **conversion, not invention**: given a source that writes figures as words ("a hundred and fifty seats", "thirty dollars"), a writer silently turns them into digits and computes totals the source never states (`$18,000/year` derived from a dead-seat remark), so forbid arithmetic in the brief and build the whitelist from the digest as written rather than pre-digitising word forms. Strip foreign-script glyphs (CJK/kana/hangul/Cyrillic/Arabic) in the sanitiser rather than only counting them: search sources leak a stray glyph into the Thai text, and a length-based degenerate gate that tolerates ten of them will pass a body the strict per-character gate then rejects, so the artifact flip-flops FAIL→PASS depending on which gate ran first. Align the thresholds or, better, delete the glyphs before either gate runs.
- **The delivery gate's CLI is easy to misconfigure: one `--nums` per value, and identifiers count as numbers.**
  `check_output.py --nums` documents comma-separated input but parses its own argument with a thousands-group
  regex, so `--nums 2026,2025,2024` collapses into a single number (`20262025`) and then flags every figure in the
  body as not allowed — the report reads as fabricated while the whitelist is what is broken. Pass the flag once per
  value (`--nums 16 --nums 2026 --nums 2,430 …`) and read the first output line before touching prose. Long
  identifiers that appear in the text (arXiv ids, manuscript numbers, URL paths) are scanned as numbers too: allow
  them verbatim or keep them out of the body. The comparative check rejects superlatives outright — replace
  replace "the most important" with the measured figure, and the artifact passes on the first attempt instead of the sixth. Pair the number gate with a house-style scanner for filler and comparative words, and call both through one small wrapper — editing the pinned gate script itself breaks every bridge call until the manifest is re-pinned. In the scanner, skip table rows, fenced code and anything inside quotes, or it fails the very guide whose job is to list the banned words. Skip three more classes or the tool stays noise: lines that state a prohibition (`ห้ามใช้คำ…`, `- ห้าม…`), headings phrased as questions (`…ทำไม…`, trailing `?`), and filler adverbs (`อย่างมาก`, `อย่างยิ่ง`) that sit in a sentence already carrying a digit — gate those on the *absence* of a number in the line. Tune it against the real corpus before adopting: run it over the last dozen deliverables, count files hit and total hits, and keep tuning until false positives reach zero while synthetic violations are still all caught; a scanner that flags half the library teaches everyone to ignore it. Keep the list mechanical and say plainly that a word list cannot judge whether a number supports the claim. House style for this team: `/root/hermes_shared/guides/WRITE_TH.md` and `WRITE_EN.md`.
- **ThaiLLM (`https://api.thaillm.or.th/v1`, OpenAI-compatible, ฟรี) needs a curl User-Agent or every call is 403 `error code: 1010`.**
  The models endpoint answers without one, so the key looks fine and only chat fails: urllib/Python-requests defaults are
  refused by Cloudflare's browser check. Send `User-Agent: curl/8.5.0` and the same request works in ~2 s. Client:
  `bin/thaillm.py` (`models` / `chat` / `proof`, key from `THAILLM_API_KEY` or `/root/.thaillm_key`, chmod 600 — never
  paste a key in chat). Judge it on a Thai proofread: it keeps every figure and reorders clauses, so verify by comparing
  the digit multiset of input vs output before accepting a rewrite — an 8B editor silently drops qualifying clauses
  ("ที่คณะรัฐมนตรีอนุมัติ") while leaving the numbers intact.
- Chain order lives in `bin/route.sh`; `DRY_RUN=1 bash bin/route.sh <order> /tmp` shows the pick before spending a call. `DRY_RUN` exits before the chain line prints, so read the full chain with `SHOW_CHAIN=1 bash bin/route.sh <order>` **alone**, and check a `research` kind and a `code` kind order — the kind map picks a different primary.
- **A fire list and a dead list are different files; the router has to read both.** A router carrying only retired engines (`BLOCKED_ENGINES`) still picks an engine that was marked dead today for a 429 (`growth/quota/dead.txt`, written by `bin/mark_dead.py`) — and because the kind map sends `research` to gemini, every research job spent one guaranteed-failing call. Parse the dead file in the router (`awk -F'|' 'NF{print $1}'`), remap a dead primary to the funded free engine with the reason echoed in the log, strip dead engines from the failover chain, and guard the filter so it cannot empty the chain (`[ -z "$CHAIN" ] && CHAIN="$ENGINE"`). Verify with one `SHOW_CHAIN=1` pass per kind: the line must name the remap reason and show a chain with no dead seat. The *runner* reads a third file: `bin/mark_dead.py` writes `growth/quota/dead.txt` while `bin/quota_guard.py skipfile` regenerates `growth/quota/skip.txt` from its own counters alone, and `research.py` consults **only** `skip.txt` — so a freshly dead engine keeps being called on every research run (~20 s plus a 429) until the generator unions the dead file's first field into the skip set. After marking anything dead, regenerate the skip file and read the next run's `err`: it must say `<engine> skipped (โควตาตัด)` before an engine answers.
- **A local-midnight reset is not the provider's reset.** A nightly job that clears the dead mark and re-tests is right in shape but can clear too early: the local counter read `0/20` while the first real call still answered `429 RESOURCE_EXHAUSTED`, so the engine looked healthy, was retried, and failed. Keep the mark until one probe call actually succeeds, and treat "our counter says zero" as no evidence about the provider's budget. The inverse bites the same way: a stale dead mark hides a healthy engine, and the run reports `<engine> skipped (โควตาตัด)` in about a second, so you blame the quota when nothing was ever called. To revive: delete the `<engine>|…` line from `growth/quota/dead.txt`, regenerate `growth/quota/skip.txt` (`python3 bin/quota_guard.py skipfile`) because the runner consults only the skip file, then run one real job through the host-side runner and read `engine=` out of its own output line — a probe that only edits files proves nothing. When the credential lives on the host and the sandbox cannot read `/root/.hermes/.env`, the probe has to go through the host bridge (`{"op":"run","args":{"script":…}}`), which executes only manifest-listed scripts: `script not in manifest` is a wiring gap to report, never an engine failure, and a thin wrapper already in the manifest (the research runner) is the shortest path to a real `engine=` line.
- **Answer "should we hire another engine?" from the ledger, not from impressions.** Group the day's `growth/ledger.jsonl` by `engine` and read it next to `bin/quota_guard.py status`. The answer is usually no: the free seats sit at single-digit percent while one *paid* model carries most jobs, so the real exposure is dependency on that paid seat, not a shortage of models. Check the existing measurement docs first (`ENGINE_MATRIX.md`, `ENGINES_FIRE_*.md`, the per-task score table) — a scored matrix usually already ranks the candidate, and promising a fresh benchmark for a number that already exists burns a night. Only propose a new engine when the ledger shows the incumbent failing work that an existing seat passes; and before promising any bench, confirm the host bridge can actually run it (`op:run` executes only manifest-whitelisted scripts, credentials live on the host, not in the sandbox) — a manifest refusal is a planning failure, not a measurement. The same evidence-not-impressions rule governs "is the team working / what's new?"; the command sequence is in `references/ops-status-evidence.md`.
- **Anything you add has to earn its place, and the removal decision is yours.** Instrument a new guard from day one —
  log every invocation (timestamp, exit code, hit count, source) to a `.jsonl` from inside the wrapper — ship a verdict
  script that counts runs vs hits over a window, and schedule one job that runs it and deletes the checker when it never
  fires. "Should we keep this?" then answers itself with numbers instead of another round of opinions. The same
  autonomy applies to the work itself: when the owner says go on, take the reversible in-zone decision and report the
  result instead of asking again — a re-confirmation reads as not having started.
- **Grade a new engine on compatibility and budget, not on whether it is free.** Once the owner says a card is
  acceptable, the deciding questions change to: does it speak OpenAI `/chat/completions` (so the existing adapter
  pattern works unchanged), and does its **daily request budget exceed one of our runs** — a battery pass is 67 calls,
  so a 20-RPD free tier cannot finish half a run while the incumbent does 300/day and uses ~11. Two anti-signals that
  no card fixes: free models usable only inside the vendor's own client (a gateway whose free tier "requires <its
  app>" is not an API for us), and free units shaped as sandbox/GPU credits rather than inference tokens. Before a
  candidate can enter a chain, cap it in the quota guard on both axes (requests **and** USD, e.g. `$0.02/day`) and
  grade it on the same three axes as every other seat — spec-code, strict JSON, six stacked rules — then read
  `engine=` and the pass counts out of a real call rather than trusting the vendor's benchmark. Decision table,
  per-vendor notes, the agent gate and the pre-spend contract: `references/engine-hiring.md`.
- **A single-shot matrix score does not transfer to an agent role — test the loop before you recommend the seat.**
  JSON 5/5, code 14/14 at 2.2 s describes one call with one answer; an agent repeats its whole context every turn,
  must hold a format across tool results, and has to recover from its own errors. A seat promoted on a 14/14 matrix
  plus latency then failed in an agent seat and the owner revoked the recommendation. Before any engine is proposed
  for an agent/executor/seat role, run **one agent-shaped task — 3 dependent steps, at least two tool calls, output
  checked mechanically** — and report that score beside the matrix score, separately, never merged into one "14/14".
  When the owner says a seat "can't do" a role, that is final: drop it from the proposal and do not re-argue it in a
  later message.
- **When the owner decides to spend against your recommendation, freeze the decision criteria in a file before the
  money moves.** Say plainly that your recommendation is unchanged and that he is funding a test, not buying a proven
  capability — do not turn "worth it" because he paid. Then write a contract file (`growth/<CANDIDATE>_DECISION_*.md`)
  that he can open: the reasons you gave originally, a fixed pass/fail table (matrix, agent 3-step, measured latency
  vs the incumbent, cost/day), both-axis caps in the quota guard, and an explicit line for what you are accountable
  for versus what you cannot promise. Pre-registration is the whole point: criteria written after the first result can
  always be explained, so the table — and the "any one fails ⇒ remove the seat, no re-argument" clause — goes in before
  the first call. Key hygiene belongs in the same file: a fresh key from the console, placed at
  `<shared>/kb/<engine>.key` (`chmod 600`, read by `probe_engine.py` when the env var is absent), never pasted in chat.
- **Answer "why did you propose this" with the reasons, ranked, then the ones that collapsed.** The owner asking
  *why* is not asking for the verdict again: list the reasons you actually recorded, mark the one the decision rested
  on and how it broke (volume-insurance reasons die when measured usage is under 1% of the cap), and name the reason
  you never measured (vendor-quoted latency you could not test because the first call was refused). Repeating
  "ผมแนะนำไม่จ้าง" to a why-question reads as dodging and gets asked again. The same shape answers "is it good or
  not?": one bounded sentence of verdict, then two short lists — what is proven with the number that proves it, and
  what is still untested — instead of a single adjective the owner cannot act on.
- On 429, read the error text before retrying: `RESOURCE_EXHAUSTED` / "exceeded your current quota" is the daily
  wall — retrying it with backoff cannot succeed and costs 6 s + 12 s of sleep per call before the chain moves on,
  so a job that looks like a 22.7 s live engine is really 2 s of work plus 20 s of dead retries. Retry with backoff
  at most twice for a *transient* 429 (per-minute limit, `retry-after` in seconds); for a quota-exhausted 429 mark the
  engine dead for the day, have the runner skip it before the API call, and clear the mark when the quota resets —
  an uncleared dead mark silently removes a healthy engine tomorrow. Same job after marking: 2 s.
- `PAID_DISABLED=1` in `/root/.hermes/.env` blocks dsh/dsh-pro at `handoff.sh` (exit 7) and remaps them to groq. Set it for overnight/unattended runs; `bin/paid_guard.py` re-asserts it and stays silent when correct. It gates the **team scripts only** — a scheduled agent job still runs on the main model and bills that provider on every fire, so a "paid engine off for the night" instruction does not cover tomorrow's cron turns. For unattended jobs that only run a command and post its output, use the scheduler's script-only mode (`no_agent`) instead: zero tokens, no model dependency — but `no_agent` only runs a script that already exists in the **host's** `~/.hermes/scripts` directory (absolute paths and `..` traversal are refused, and the sandbox's `/root/.hermes` is a different tree that the scheduler cannot see), so from inside the sandbox the reachable shape is the agent-mode job cut down to one line — `run this and paste stdout verbatim: python3 /shared/bin/<script>.py` with `enabled_toolsets: ["terminal"]` — which gives deterministic output and one tool call per fire instead of the model re-writing the report.
- A reasoning model (dsh/dsh-pro) leaks its thinking into the answer: strip `<think>`/`reasoning` blocks before delivering.
- Two cheap engines cross-checking beats one deep engine when the answer must be trustworthy: agreement is the evidence.
- Free tiers move: verify with a real call before trusting a routing table from a previous day.
- **Verify the KIND map itself, not just the chain.** After any edit to `route.sh`'s `case "$KIND"` block, print the
  pick for every kind, not one: `for k in json code rules research deep bulk; do printf "engine: auto\nkind: $k\n\nReply OK\n" > /tmp/k_$k.md; DRY_RUN=1 bash bin/route.sh /tmp/k_$k.md /tmp; done`.
  A shipped map once routed `kind: json` to the quota-walled research engine while every doc said groq-first, and only
  the per-kind print caught it. Expected: json/code/rules → groq · research → gemini · deep → dsh-pro · bulk → dsh.
- **After any `handoff.sh`/`route.sh` edit, `bash -n` both before dispatching.** Inserting a guard block by string
  replacement leaves the anchored line's trailing `; NEXT_VAR=…` orphaned and the script dies with a parse error on the
  next call — the guard looks installed and nothing runs. Put the paid-engine remap *before* the first echo / `DRY_RUN`
  exit, or the dry run reports the old engine and hides the change.
- **Retire on measurements, and enforce at both layers.** Rank candidates by ledger evidence — rework %, tests passed,
  seconds per run, rule flags — never by impression; a seat that is slower with identical results and a seat that
  reworks every job both go. Put the block in the dispatcher *and* the executor (`route.sh` header remap + chain
  filter + kind remap, `handoff.sh` early `exit`), because a direct executor call never sees the router and a
  router-only block leaves the retired engine fully usable. Verify with two file reads (`search_files` on the sandbox copy, `grep -c` on the host — the host files live outside
  the sandbox), one dry-run order that names the retired engine (must print the remap), and a per-kind
  `SHOW_CHAIN=1` pass showing no retired seat in any chain. Keep at least two live fallbacks per kind and state what the retirement costs.
- **A work class whose fallback is pinned needs its own branch, because the generic dead-remap points at the free default.**
  When the owner pins a class to one engine with a named replacement ("frontend on gemini; if it stops answering, go to
  deepseek-pro"), the router's generic "dead primary → free default" rule silently overrides that: the class lands on a
  chat engine that cannot carry the deliverable, and the log looks like a normal failover. Set a class flag in the kind
  map (`frontend|ui|css|html|react|vue|tailwind|landing) ENGINE=gemini; FE=1`), branch to the pinned fallback *before* the
  generic remap (`[ "${FE:-0}" = "1" ] && is_dead gemini && ENGINE=dsh-pro`), and give both engines their own chain case so
  the order reads `gemini dsh-pro` normally and `dsh-pro gemini` when the primary is the one down. Prove it in two dry
  runs — primary alive and primary injected into the dead list — then restore the dead file. A class pinned this way also
  deserves a scope line in the opposite direction: state that the free chat engines are not acceptable fallbacks for it,
  or the next edit will "simplify" the branch away.
- **Scope a single-job-class seat in the router, and strip it out of the chains where it must never appear.** When the owner
  narrows a paid seat to one kind of work ("this one writes code, nothing else"), an allowlist in the kind map is only
  half the guard: remapping the header still leaves the seat as the *second hop* of every other chain, so a writing or
  research job whose primary fails silently hands the work to the seat that was supposed to be excluded. Add both —
  remap `ENGINE` when the kind is out of scope, and delete the seat from `CHAIN` for those kinds (`grep -vx <engine>`),
  before the chain is printed so the dry run shows the filtered chain. Verify per kind in both directions: an out-of-scope
  kind must show a chain with no such seat and an echo naming the scope remap, and an out-of-scope order that *names* the
  seat in its header must still be remapped away. Then quote the seat's real value from the ledger rather than
  adjectives — classify the last N jobs, and report coverage (X of Y, %), success on that subset, measured cost per
  month at the heaviest job class, and what it cannot touch. A seat that can only take one job family typically covers
  about a fifth of the workload: say "a cheap helper for one in five jobs", not "it makes us cheaper", because the
  per-token price is usually within a few percent of the incumbent and the saving is context and wall time, not tokens.

**A seat that passes a 3-step tool loop can still fail a 10-step one — and it fails silently.** Grade long agent
runs separately from short ones, with a deterministic answer the harness can check: a seat that answered a 3-step
`add → mul` chain correctly dropped a 10-step chain at 4–6 calls and returned a plausible wrong number (`4`, `5`)
with no error and `finish_reason: stop`, so a pipeline that only checks for a reply would ship the wrong figure.
Split the two loop shapes when you measure: **list-driven iteration** (tool called once per given value) succeeded
10/10 calls and produced the right total on one run and fell over on another, while **self-counted repetition**
("do this ten times") failed 2/2 — so the unreliable part is the model keeping its own counter, not tools in general.
Consequence for routing: a cheap seat may own steps of a loop, but the harness owns the counter and the per-step
check; never let an engine count its own iterations on work where a wrong answer costs money, and state the
measured step limit (≤3 here) next to the seat instead of calling it "agent-capable".

**Feed the engine your own house manuals; don't try to fix output shape with a one-line ban.** An engine that kept
appending prose after every code block obeyed a single "no text outside the fence" instruction only ~half the time,
but with the team's short-header guide, writing guide and a five-rule answer contract loaded *ahead* of the order it
returned a clean fence (0 chars outside), a header that passed `check_header.py` on the first try, and code that
passed 9/9 doctests at 46/60 allowed lines. Still post-process: the same run echoed the ORDER header into the answer
as SQL comments even after an explicit anti-echo rule, so strip fences and `^(--\s*)?(ORDER|JOB|DONE|…):` lines
mechanically in the harness. And keep the guide load **automatic** in the engine wrapper (prepend the rules file to
every order) rather than relying on each order remembering to attach it. Content correctness is not covered by this:
with the writing guide loaded, digits and style gates passed while the engine still invented benefits ("includes
template files", "small groups") that were absent from the facts — pass a `FACTS:` whitelist and have a human check
claims, because number/style gates cannot see an unsupported sentence.

**A two-seat dialogue works when the harness owns the rounds and the digest carries text, not just URLs.** A coder seat
that cannot count its own loop still produces correct work in a 3-round harness: round 1 asks it for ≤3 search queries,
round 2 runs them through keyless MCP (exa + parallel) and hands back a digest, round 3 asks for the artifact from that
digest only — one run of 37 URLs / 5.6 s / $0.0013 produced a `node:sqlite` script that executed on the first try and
printed the expected aggregate. Two failure modes are worth copying into every such harness: (1) a digest built from
*lines that contain a URL* is nearly content-free, so the coder hallucinates an API from memory while appearing
well-sourced — keep the MCP text itself, capped at a few thousand chars per tool, and dedupe only for counting;
(2) the same seat echoes the ORDER header into the artifact, so strip fences and `^(--\s*)?(ORDER|JOB|DONE|…):` lines
before saving. Expect the first attempt to fail for harness reasons before blaming the model — recheck the digest
shape first.

## Diagnosing an outage (before blaming the prompt, the model, or the key)

**A seat that fails one rule out of six deterministically may be failing the *wording*, not the constraint.**
An engine scored rules 5/6 three times at temperature 0, ending a line with `Z` where the rule said "ลงท้ายด้วย
อักษรโรมันใหญ่" — Thai for *Roman* letters is ambiguous enough to read as "a capital letter". Test the hypothesis
before retiring or wiring the seat: retype only that rule with the allowed set spelled out
("ลงท้ายด้วยอักษรโรมันตัวใดตัวหนึ่งเท่านั้น: I V X L C D M"), keep the grader untouched, and re-run **twice** for
22/22. Then re-run the *old* wording as a control — if it still fails, the wording was the cause and the fix is
proven; if the control also passes, the first result was noise. Put both phrase sets behind one flag
(`--rules fixed|orig`) instead of overwriting the prompt, so every later probe is reproducible and nobody can
accuse the ruler of being bent to fit.

**A reasoning-model seat returns `content: null` when `max_tokens` is small — that is a budget error, not a failure.**
A 20-token cap on `gpt-oss-120b` (SambaNova) spent the whole allowance on the `reasoning` field and returned no
content, which scores as 0/22 and reads exactly like a broken engine. Ladder the cap instead of guessing: try 2000,
then 8000, and strip the `reasoning` field before delivering — the same call at 2000 answered a strict-JSON task in
0.8 s. Measure the cheap tier's real latency this way too (0.7–1.9 s per job beat the 2.2 s incumbent), and only
then decide a seat's place in a chain.

**A newly hired engine is not wired until every gate knows it is paid.** Adding the endpoint is the easy half: also
add it to the executor's `PAID_DISABLED` kill-switch, the router's `PAID_DISABLED` remap **and** its chain filter,
and its quota caps on both axes. Two traps caught in one wiring pass: the kill-switch listed only the old paid
engines, so `PAID_DISABLED=1` still called the new one; and `SHOW_CHAIN` printed the chain *before* the
paid-engine filter ran, so the dry run showed a chain that would never execute. Put the chain print after every
filter, then prove it with two dry runs (normal and `PAID_DISABLED=1`) plus one real end-to-end call, and read
`success=<engine>` out of the router's own output.

When an engine returns junk, empty text or foreign glyphs, separate a *stack* failure from a *prompt* failure first —
the two need different fixes, and the wrong diagnosis makes you shrink a digest that was never the problem.

- **Rule the input size out with a sweep in one run.** Same brief, digests at roughly 200 / 5,000 / 25,000 characters,
  two rounds each, printing `engine=`, wall seconds, output chars and a degenerate-output verdict per row. If the short
  prompt fails identically to the long one, the failure is the stack (quota wall, dead key, retired model, refused
  wrapper) — not context length. A retry with a smaller digest that "works" only means the engine came back mid-test.
- **A failed call must not be able to read the previous run's output.** Rename or clear the output file before every
  call. A blocked call returns in about 0.3 s, the harness re-reads the artifact from the run before it, and the row
  reports a confident `chars=660` for a request that never happened — fake results that read exactly like real ones.
- **A wrapper's refusal is not an engine answer.** `{"ok": false, "error": …}` from an `op=run`-style bridge, a
  non-zero exit code, or a reply carrying no `engine=` line means *no measurement*; give it its own row
  (`BRIDGE-ERR` / `not measured`) and keep it out of the engine column and the quality table.
- **An engine's error text can be a translation, not a diagnosis — probe the raw endpoint before tuning the prompt.**
  `openai/gpt-oss-120b` on Groq answered *every* profile, every model size and an empty history with
  `This conversation … has grown too large to send`, which reads as a context problem and invites prompt surgery.
  A ten-line raw probe (`urllib` → `POST https://api.groq.com/openai/v1/chat/completions`,
  `{"model":…,"messages":[…],"max_tokens":16}`, print the HTTP code **and** the body) returned
  `403 error code: 1010` — the CDN edge refusing this host, which the adapter had mapped onto a context error.
  One probe separates key / model name / prompt size / network in a single call. A context error on a fresh
  one-word session is never a prompt-size problem: if the raw call is blocked upstream, switch provider instead of
  shrinking anything.
- **Read the failure's shape.** Instant failures (under a second) are refusals, auth or quota; multi-second failures
  are long prompts, timeouts or rate limits. Report the shape and the error text you actually saw — a swallowed
  exception (`"failed -> next"` with no reason) is itself the bug worth fixing first, since it hides every later
  diagnosis.
- **An `ok: false` from a host bridge is three different failures, and the wrapper must not collapse them.** The reply
  carries `error` when the *request* was refused (bad JSON, `script not in manifest`, path traversal), but `code` +
  `out`/`err` when the *script ran and exited non-zero*. Mapping both to `BRIDGE-ERR … None` costs a retry cycle and
  points at the transport while the real cause sits in `err`: an engine 429 inside the writer surfaced only as
  `gemini failed: 429 RESOURCE_EXHAUSTED` in the stderr, and the fallback's success made the run look healthy. Branch
  on the field (`if d.get("error"): BRIDGE-ERR else RUN-ERR(code, err)`), retry only transport-class failures, and let
  a request-shaped refusal fail fast — `script not in manifest` never heals with a second attempt. The same discipline
  applies to CLI helpers: flag-based ones (`mark_dead.py --engine X --reason '…'`) exit with `unrecognized arguments`
  on positional input and mark nothing, so verify by reading `dead.txt` after the call instead of trusting its exit
  status, then regenerate the skip file the runner actually reads.

## Verification

After any failover, run the probe on the new engine and keep the raw reply as evidence — a chain that "should" work is not evidence that it did.
