# Hiring a new inference engine

Applies when someone asks "should we add another engine?" or hands over a new provider. Order matters: budget and
compatibility first, quality last — a brilliant model behind a 20-request wall is not usable.

## Gate 0 — does it fit our shape at all

| Question | Why it decides |
|---|---|
| OpenAI `/chat/completions` on a normal base URL? | The adapter pattern (`KEY` + `URL` + `MODELS`, curl/urllib) then costs minutes, not a new integration. |
| Daily budget ≥ one of our runs? | One battery pass = 67 calls; a 20-RPD free tier dies in the first half. Compare against the incumbent (groq: 300 RPD, ~11 used daily). |
| Free unit = inference tokens? | Sandbox/GPU credits, one-time grants and expiring balances are not inference. |
| Free models reachable from our own HTTP client? | "Free tier requires <vendor app>" means the free rows are unusable; only paid rows are callable. |

If any of the last three fails, the answer is no regardless of card availability — write the reason with the source
and its read date so the decision does not get re-litigated next week.

## Gate 1 — cap before chain

Add the engine to the quota guard on **both** axes before any call is routed:

```python
LIMIT["novita"] = int(os.environ.get("NOVITA_DAILY_LIMIT", "100"))
USD_LIMIT["novita"] = float(os.environ.get("NOVITA_DAILY_USD", "0.02"))
```

A new engine that is not yet in any chain still gets a cap: the cap is what makes "let's just try it" cheap. `status`
must list it (e.g. `novita $0.0000/$0.02`) before the first probe, and the 80% auto-stop then bounds any accident.

## Gate 2 — the three-axis probe

Same axes used to score every seat, so results are comparable:

1. **spec-code** — send a real order (a `CODE_TASK` brief) and score the returned block with the suite's own scorer.
2. **strict JSON** — ask for four named keys from one sentence; `json.loads` + key check decides.
3. **six stacked rules** — prefix digit, required word, ≤3 lines, banned character, no bullets, line ending rule;
   count compliance in code, never by reading the reply.

`bin/probe_engine.py --engine <name> --model <id>` runs all three and prints `ผ่าน/ไม่ผ่าน` per axis; `--selftest`
grades canned samples (must be 4/4 and 6/6) so a broken scorer is caught without spending a call. A engine that wins
all three still only earns a *fallback* slot until the ledger shows it beating the incumbent on real jobs.

## Gate 3 — the agent-shaped test (required before any seat role)

Three-axis passing describes **one call**. A seat — planner, executor, coder — lives in a loop instead: it re-reads
its own context every turn, must keep an output format after seeing tool results, and must notice and correct its own
failure. Score that separately, with the same request, on any candidate for a seat role:

1. **Step A** — ask for a small piece of work whose result the next step needs (parse a record, compute a value).
2. **Step B** — force a tool round-trip: give it a command it must run and read back, and require it to use the
   returned value verbatim.
3. **Step C** — require a final artifact in a fixed format, then check that format mechanically (regex/JSON keys), not
   by reading the prose.

Report two numbers side by side — `matrix 14/14 · agent 2/3` — and never blend them into one score. A candidate that
fails A/B/C is a **single-call arm only**; say that in the proposal instead of promoting it to a seat. Record which step
failed (format drift after tool output, loops, or invented values) because that is what the chain wiring must paper over.

## Gate 4 — freeze the criteria before the owner pays

When the owner decides to fund a candidate you did **not** recommend, the deliverable is a contract file, not a
reassurance. Write it to `growth/<CANDIDATE>_DECISION_<date>.md` **before** the first call:

- your recommendation, unchanged, plus the sentence "funding tests my hypothesis, it does not buy a proven capability";
- the original reasons, and which one the decision rested on (usually volume insurance — it collapses when measured
  usage is under 1% of the candidate's cap);
- the fixed table: matrix result, agent 3-step result, measured latency vs incumbent, daily cost — each with a
  pass/fail cell, and one closing clause "any one fails ⇒ removed from the chain, no re-argument";
- both-axis caps written into the guard before the probe (`200 req/day`, `$0.02/day`, 80% cut);
- key handling: a **fresh** key from the console (a key pasted into chat is burned), placed at
  `<shared>/kb/<engine>.key`, mode 600, never re-pasted;
- two short lists — what you are accountable for (measured numbers, criteria written first, reporting a negative
  result, removing the seat) and what you cannot promise (the vendor's own quality, latency you have not measured).

Then run Gate 2 → Gate 3 → latency → caps → ledger row, and report the raw cells of the table. `probe_engine.py`
already carries the presets (`samba` → `https://api.sambanova.ai/v1`, key env `SAMBANOVA_API_KEY`, file fallback
`kb/samba.key`), and `quota_guard.py` reads `<VENDOR>_DAILY_LIMIT` / `<VENDOR>_DAILY_USD`, so a funded candidate needs
no new adapter to be tested.

## Vendor notes (read 16 Nov 2026 — re-read before relying)

| Vendor | Compatible | Budget | Verdict |
|---|---|---|---|
| SambaNova | ✓ `/v1` OpenAI-compatible; `/models` returns a per-model price map | Free tier ~20 RPD; Developer 60 RPM / 12,000 RPD. Plans page: free plan needs a payment method + credits before the first request. Measured with a live key: `/models` 200, chat `402 PAYMENT REQUIRED`. Prices read from the API: `gpt-oss-120b` $0.22/$0.59 per 1M (131k ctx), `gemma-4-31B-it` $0.38/$1.15, `MiniMax-M3.1-Flash` $0.30/$1.20, `GLM-5.3` $2.80/$8.80. | Best of the paid candidates (cheapest per token, 40× the incumbent's RPD, same weights we already score 14/14) — but only after credits are added; do not chain before then. |
| Novita | ✓ `api.novita.ai/v3/openai` | Pay-per-token catalog; `$0/Mt` rows exist (Apodex 1.1 Mini, 256K ctx) but **every model, including the $0 row, answered `403 NOT_ENOUGH_BALANCE` on a keyed call** — a positive wallet is required before any inference. The $100 signup credit is **Sandbox**-only. | Not free in practice. Cheapest useful rows when funded: MiMo-V2.6-Flash $0.14/$0.28, DeepSeek V4 Flash $0.14/$0.28, Qwen3.8 Flash $0.15/$0.47 — and the same `gpt-oss-120b` is quoted cheaper elsewhere ($0.00047/request on CoreWeave vs $0.00075 on Novita, vendor's own comparison). |
| OpenCode Zen | ✗ for free rows | Official docs: "Free-tier chat models require OpenCode" — client-locked. Credit top-ups carry a 4.6% + $0.31 fee. | Unusable with our stack at any card status. |
| Qwen Code (CLI) | ✓ client, but no free endpoint | Official auth docs: the Qwen OAuth free tier (2,000 req/day) was **discontinued 2026-04-15**; v0.10.0 had already cut it to 1,000/day. Remaining free routes: ModelScope ~2,000/day (mainland account + real-name verification) or OpenRouter ~1,000/day (already on our fire list). | "Why not use it" answers itself: the free quota is gone and the surviving free route is a vendor we retired. The client being Apache-2.0 does not make inference free. |

**Verification rule that produced these rows:** two calls per vendor, in this order — `GET /models` (key validity + price
map) then one `POST /chat/completions` with `max_tokens: 5`. Only the second call distinguishes usable from billed-out;
the first one answered 200 for both vendors that could not serve a single token.

## Reporting the decision

State it as compatibility → budget → verdict, one line per vendor, each with the source and the date it was read. Keep
the file under `research/` (reports are gitignored there by convention) and add one ledger row; a decision that exists
only in chat gets re-argued the next time a provider is mentioned. When the owner asks *why* a candidate was proposed,
answer with the recorded reasons in rank order, name the one the recommendation rested on and how it broke, and name
what you never measured — do not restate the verdict he already has.
