# Competitor list prices (fallback snapshot)

Verify at the source before quoting — vendors change these. Prices are USD per 1M tokens as `input / cache-hit / output`.

| Model | in | cache | out | Source |
|---|---|---|---|---|
| Claude Haiku 5.5 (<=100k prompt) | 0.10 | 0.01 | 0.50 | docs.claude.com/en/docs/about-claude/pricing |
| Claude Haiku 5.5 (>100k prompt) | 0.50 | 0.05 | 2.50 | same — 5× the short band |
| Claude Sonnet 5.5 | 2.00 | 0.10 | 10.00 | same |
| Claude Sonnet 4.6 | 3.00 | 0.30 | 15.00 | same |
| Claude Opus 5.5 | 4.00 | 0.20 | 20.00 | same |
| Claude Fable 5.2 | 8.00 | 0.20 | 40.00 | same |
| Gemini 3.8 Flash | 0.75 | 0.075 | 3.75 | aistudio.google.com/docs/pricing |
| Gemini 4 Hydrogen | 1.50 | 0.075 | 7.50 | same |
| Gemini 4 Argon / Carbon | 2.00 | 0.10 | 10.00 | same |
| gpt-6-luna | 0.10 | 0.01 | 0.50 | platform.openai.com/docs/pricing |
| gpt-5.6-luna | 0.20 | 0.02 | 1.20 | same |
| gpt-6.1-terra | 1.00 | 0.05 | 5.00 | same |
| gpt-6.1-sol | 2.00 | 0.10 | 10.00 | same |
| gpt-6.1-astra | 10.00 | 1.00 | 50.00 | same |
| grok-4.3 | 1.25 | 0.20 | 2.50 | docs.x.ai/docs/models |
| grok-4.7 | 2.00 | 0.50 | 6.00 | same |

Long-context rows bill the whole request at the higher band (grok >=200k prompt, gpt-6.x long context, Haiku 5.5 over
100k) — check the prompt size of the measured workload before using the short band. Haiku 5.5 is the sharpest example:
crossing 100k tokens multiplies input, cache and output by 5, so a "cheap" backend quoted from the short band becomes
the most expensive seat in the chain for one oversized digest.

**Price a candidate on the axis the workload actually burns.** Haiku 5.5 ($0.10/$0.50) beats deepseek-flash off-peak
($0.15/$0.60) on a short fresh call — $0.00083 vs $0.00102 per 800-in/1,500-out job, and 59% cheaper once flash goes to
peak rates — but its cache-read price is $0.01/M against flash's $0.003/M, so on a long agent loop where cache reads are
most of the tokens flash stays ~3× cheaper. Say which axis the answer rests on: in/out for batch and one-shot jobs,
cache-read for agent loops.

Dated price steps exist: Gemini 4 Argon/Carbon are $2/$10 "through November 30, 2026" and move to $4/$20 from December 1, 2026. Quote a promotional band only together with its end date, or the comparison silently expires.

## Subscriptions

- Claude Pro: $20/mo, $17/mo annual ($200 up front). Pro gives "at least 5x Free per 5-hour session" plus weekly limits; Anthropic publishes NO message count, so it cannot be converted to tokens. Has Claude Code and Research; Free does not.
- Claude Free: 5-hour session limit marked "Limited"; Sonnet/Haiku only; no Claude Code, no Research, Projects capped at 5; **no API at all**, so an agent cannot use it.
- Gemini free tier: Flash / Flash-Lite / Gemini 4 Hydrogen models are "Free of charge"; Argon and Carbon are paid-only. Google publishes no free-tier RPM/RPD table (limits show only in AI Studio per project), and the free tier is flagged "used to improve our products: Yes" — that is disqualifying for private code or business data.

## DeepSeek (authoritative, re-check the docs page)

flash off-peak `0.15 / 0.003 / 0.60`, peak double; v4-pro `0.66 / 0.022 / 1.98`.

## Fast fetch

`web_extract` on the five URLs above returns full markdown tables. `https://api-docs.deepseek.com/quick_start/pricing.md` gives raw markdown with model names intact; the HTML version strips table headers and the model column looks missing.
