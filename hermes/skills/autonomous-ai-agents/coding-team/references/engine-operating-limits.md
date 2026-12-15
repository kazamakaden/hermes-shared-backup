# Engine operating limits (what each engine actually accepts)

Measured behaviour of the engines this team can call. Every item carries the failing signature so you recognise
it in one line of stderr instead of rediscovering it with a mis-fired job.

## DeepSeek: reasoning effort and output caps

- `reasoning_effort` accepts **`low` | `high` | `max`** — a string, never a number. Sending `100` returns
  `Failed to parse the request body as JSON: reasoning_effort: expected value at line 1 column N`.
- Requested names collapse: `minimal`/`low` → low · `medium`/`high`/`xhigh` → **high** · `max`/`ultra` → max.
  Default is **thinking on at `high`**, so `medium` buys nothing and costs the same as high.
- Thinking can be turned off entirely (`thinking: {"type": "disabled"}` / the runner's `thinking.txt = off`).
  That is the only real fourth level, and the cheapest one.
- **`max_tokens` is shared with the thinking budget.** A cap of ~900–1,400 with thinking on returns an *empty*
  body (the model spent the budget reasoning) — a 0-char report that looks like an engine outage. Whole-file
  codegen needs ≥9,000.
- A cap that cuts mid-character surfaces as `'utf-8' codec can't decode bytes … unexpected end of data` from the
  wrapper's json parse, not as a truncation. Raise the cap before blaming the relay.
- Practical ladder: `thinking off` for code/format work (2.8 s, same 9/9 on the coding bench), `low` for prose,
  `high` only for numbers/decisions, `max` almost never (a pro@max run took 414 s for the same 100 % score).

## Groq: 8,000 token-per-minute ceiling

- A 50 k-char digest (~12 k tokens) is rejected outright:
  `Request too large for model openai/gpt-oss-120b … on tokens per minute (TPM): Limit 8000, Requested 12269`.
- So the ceiling bites on *prompt size*, not only on rate. Skip groq automatically when the prompt exceeds
  ~7,000 tokens and route that job to deepseek instead of buying a 413 round-trip.
- Extra keys do not help: Groq rate limits apply **organization-wide across all API keys**, so a second key is
  more secret management for zero extra throughput. A second *provider* is the only way to add capacity.
- Small prompts are genuinely fast (a 6 k-char digest answered in 4 s, 1,827 chars, gate PASS).

## Gemini (free tier)

- The daily quota is small and dies mid-afternoon; once it does, every call pays a fixed retry penalty
  (~18 s of `sleep` on 429 before falling through) per job. Mark it dead for the day instead of retrying it:
  one flag file the runner reads turned a 22.7 s job into 2.0 s.
- The 429 text is `RESOURCE_EXHAUSTED … exceeded your current quota`; it resets on the provider's day boundary,
  so an explicit `--clear <engine>` the next morning is what puts it back in the chain.

## Token cost levers, in order of effect

1. **Trim the digest before sending it.** Score blocks by query terms + presence of numbers + presence of a URL,
   keep the top blocks under a char cap, append all URLs. Measured 50,091 → 13,470 chars (14,311 → 3,848 tokens,
   27 %) with the same `5/5` sections, `0` invented numbers and `6/6` real URLs.
2. **Sanitise before the gate, not after.** Stripping foreign glyphs and comparative claims first turned a
   failing job into a first-pass PASS with **zero** retries ($0.0056 → $0.0018 per job, −67 %). Every retry is a
   full second generation; a lint step is free.
3. **Cap output** with `max_tokens` (with the thinking caveat above).
4. **Reuse the same digest** when the job family repeats — DeepSeek cache-hit input is $0.003/M against
   $0.15/M cache-miss.
5. **Free tier for light work** (search/format/short answers): 30–40 % of jobs at $0 is what keeps the daily
   bill near zero.

## Cheapest reliable order for this box

`gemini (free, when alive) → groq (prompts ≤7k tokens) → deepseek-flash (default workhorse) → deepseek-v4-pro
(collab merges / whole-project only)`. v4-pro was 3–11× slower than flash for the same score on both the coding
bench and the report bench, so it earns its place only where a coordinator sees two teams' output at once.
