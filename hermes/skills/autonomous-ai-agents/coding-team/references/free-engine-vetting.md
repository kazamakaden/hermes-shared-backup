# Vetting a "free" model provider before it joins the chain

Kamin's rule: **cheapest or free, or it does not get hired.** The work is not finding a price — it is proving what
"free" actually buys, because provider pages, aggregator blogs and the API surface disagree constantly.

## Procedure

1. Search for the provider's **own** pricing / free-tier page (`docs.<vendor>` or `<vendor>/pricing`). Aggregator
   lists ("free LLM API 2026" tables) are for *discovering candidates* only — never for the verdict.
2. Extract the page and read the sentence **immediately after** any credit number: what the credit applies to, its
   validity period, and what happens when it runs out (error vs pay-as-you-go).
3. Record four facts per candidate: **free allowance · card required? · quota and its reset · what the credit/limit
   covers** (chat completions? sandbox compute? images? client-only?).
4. Answer Kamin's three HR questions: storage cost, bankruptcy risk, and the job it takes over.
5. Only then test it — three cases on the same grader as the ladder (`bin/cf_vs_groq.py` pattern): impl-spec code,
   strict JSON, rule-stacking prose. "It answered OK" proves the key works, not that the seat belongs in the chain.
6. Enabling an engine is four edits, and the fourth is the one forgotten: `handoff.sh` branch, `quota_guard` limit,
   `route.sh` chain slot, one line in `AGENTS.md`.

## Status of the candidates checked (re-verify; providers move)

| Provider | Free allowance | Card | What it actually covers | Verdict |
|---|---|---|---|---|
| Gemini (AI Studio) | ~20 `generateContent`/day | no | text; image models are `limit: 0` | in use |
| Groq | 30 RPM / 1,000 RPD / 200k TPD per model | no | chat completions, JSON-strong | in use |
| OpenRouter `:free` | 20 RPM / 50 RPD (1,000 after a one-off $10) | no | short prompts only | in use, length-gated |
| Cloudflare Workers AI | 10,000 Neurons/day, error-not-bill | no | chat + images | **in use as engine #6** (code/prose only) |
| Mistral | **Free plan lost API access** (~2026-11-05): Vibe/Studio only, keys need billing activation | n/a | — | reject: not free for API |
| Z.ai GLM-4.7-Flash | ~15 req/min, 200K ctx, promo | no | agentic coding, OpenAI + Anthropic endpoints | **in use as `zai`** (see fallback caveat below) |
| Novita AI | 5 concurrent sandboxes, 2 vCPU / 4 GiB, 1 h sessions, $100 promo | no | **sandbox compute only**; chat API is per-token | code-runner at best, never an inference seat |
| OpenCode Zen | 15+ "free" chat models | billing details required | free models run **inside the OpenCode client** | not an API engine |
| HuggingFace Inference Providers | free account: **none**; PRO: $2/mo credits | yes, to buy credits | compute credits (endpoints, Spaces, Jobs) | reject on value |
| Cohere trial | 1,000 calls/mo | no | licence forbids production | reject |
| NVIDIA NIM | 40 RPM | no | prototyping only | reject |
| Cerebras | $5 trial needing a card — **but a working key was supplied** | key in hand | chat completions, OpenAI-compatible | **in use as `cer`**: code + JSON strong, multi-rule output weak |
| GitHub Models | retired | — | — | dead |
| SambaNova | left the free list; console forces a payment method | yes | — | reject |
| Self-hosted (Qwen3 8B / 30B+) | free | — | 5.2 GB / 19–142 GB disk | reject: ~16 GB free disk, no GPU |

## Measured fit of the free seats (3 cases, 14 points, same grader as the ladder)

| Engine | impl-spec code | strict JSON | rule-stacking | total |
|---|---|---|---|---|
| groq `gpt-oss-120b` | 3/3 | 5/5 | 6/6 | **14/14** |
| cf `llama-3.3-70b` | 3/3 | **0/5** | 3/6 | 9/14 |
| zai `glm-4.5-flash`* | 0/3 | 5/5 | 4/6 | 9/14 |
| cer `gpt-oss-120b` | 3/3 | 5/5 | **1/6** | 9/14 |

\* flagship `glm-4.7-flash` answered `1305 service overloaded` on every attempt, so the harness fell back to 4.5 —
that 0/3 belongs to 4.5, not to 4.7. Re-measure when the endpoint is healthy.

Route by family: JSON → groq/zai/cer (**never cf**); code to spec → groq/cf/cer (not zai); multi-rule output →
groq or dsh (**never cf/cer**). The free seats are a mesh of specialists; none replaces groq.

## Retiring an engine (FIRE LIST)

Firing is the mirror of hiring — four edits, in this order, or the seat quietly comes back next session:

1. **The router, not the docs, is what blocks.** `route.sh` holds
   `BLOCKED_ENGINES="${BLOCKED_ENGINES:-openrouter zai gem}"` + `is_blocked()`, and the list must be applied in three
   places: remap `ENGINE` before the first echo / `DRY_RUN` exit, filter every failover `CHAIN` after it is built, and
   move any kind whose default was the retired seat (`bulk|batch|repeat` → `groq` when dsh stops being the workhorse).
   Filtering only the chain leaves the header printing `engine=<retired>` and a `DRY_RUN` pass looks clean.
2. **Docs follow the code.** One line in `AGENTS.md` (loads every turn) plus the roster/engine card, which either drops
   the seat or says **fired**.
3. `cp route.sh route.sh.bak` first — the chain table is easy to corrupt and the backup is the one-second revert.
4. **Prove it behaviourally, never by grepping for the list.** `DRY_RUN=1 bash bin/route.sh <order> /tmp` must print
   `engine <name> ถูกปลด … -> ใช้ groq` for an order that names the retired engine, and `SHOW_CHAIN=1 bash …` must
   show a chain with the retired names absent. Add the `SHOW_CHAIN` branch immediately after the chain is built —
   `DRY_RUN` exits before that point, so it can never show a chain.

- **A blocklist defined after (or instead of) its use blocks nothing.** `if is_blocked "$ENGINE"; then` treats
  "command not found" as *false*, so a patch whose anchor line did not match — function never inserted — leaves every
  engine running while the guard text sits in the file. `bash -n` passes and `grep BLOCKED` passes; only the dry-run's
  refusal message proves it. Anchor on a line you just read, then check the printed behaviour of one blocked and one
  allowed engine.
- **Fire on a measurement, quote it in one line per engine:** rework rate from `growth/ledger.jsonl`, test ratio, and
  seconds per round against the seat that replaces it (a workhorse 10× slower with an identical pass rate is pure
  cost; an engine that returns empty or 429s on every probe is pure rework).
- **Paid-only seating is a separate switch.** `PAID_DISABLED=1` remaps paid engines for a free-only window; a FIRE LIST
  is a permanent quality verdict. Keep them in separate lines of `route.sh` so ending one does not resurrect the other.

## Getting more capacity: another vendor yes, another account no

- **A different vendor is fine.** Nothing in the Google / Groq / OpenAI / HuggingFace terms read here forbids holding
  keys at several companies — that is multi-sourcing, and the stack already spans six free providers.
- **A second account at the same vendor to raise a free quota is forbidden where the terms say it, and Groq says it
  plainly:** usage "beyond published parameters, rate limits, or use limitations, including by **registering multiple
  accounts** or **orchestrating usage between multiple organizations**" is barred, as is "intentionally circumvent …
  abuse protections" (`console.groq.com/docs/legal/ai-policy`).
- **For the other vendors the clause was not found**, not shown to be permitted: Google APIs ToS and HuggingFace
  rate-limit docs carry no multiple-account sentence, OpenAI's account-sharing policy only forbids sharing one account
  between people, and Cloudflare's service terms could not be fetched. Report "ไม่พบข้อมูล" and an unresolved status;
  never read it as approval, and never claim a sanction table — no source described what the penalty is.
- **Legal ways to buy capacity, in this order:** rotate the providers already held → cut per-turn token overhead (an
  idle MCP server can cost thousands of tokens on every call) → ask the vendor for an exception → pay-as-you-go
  credits. Each of these raises the ceiling without risking the account that holds every key.
- **Refuse the extra-account shortcut in one line.** The asset at risk is the account holding every key in `.env`: a
  ban takes down the whole stack, not one quota, and the gain is a few hundred requests.

## Pitfalls

- **A credit is not a currency you can spend on chat.** "$100 free credits" pages that say *applied to eligible
  sandbox usage first* fund compute, not tokens.
- **"Free models" can be client-bound.** If the docs say *free-tier chat models require <client>* and the console
  asks for billing details, there is no API seat to hire, whatever the model list says.
- **Absence of evidence is not a reason to hire.** Two sources disagreeing means unresolved, not "probably free".
- **Cards are the bankruptcy surface.** No card = the cap arrives as an error, not an invoice. Judge the risk as
  "will the cap move", and keep at least three free providers so one policy change cannot take the stack down.
- **Ask for a key, never invent one.** State which account to create and which env var to fill (`ZAI_API_KEY`,
  `MISTRAL_API_KEY`) and wait for Kamin.
- **A working key outranks a policy note, and the policy note still ships as a caveat.** Policy says "needs a card";
  the user produced a key anyway. Hire it, measure it per task family, and tell him the trial nature is a durability
  risk rather than pretending the earlier verdict was wrong.
- **Say when a verdict flipped.** Earlier pages said Mistral's free plan included API credits; the vendor now excludes
  API access. Report both the correction and the fact that the older number came from our own earlier report.
- **A gated free seat is still worth keeping** — OpenRouter's free router answers short prompts fine and is refused
  by length before it can waste 90 s on a long one.
