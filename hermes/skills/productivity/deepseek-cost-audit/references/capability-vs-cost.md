# Capability vs cost (Artificial Analysis)

## Procedure

1. `web_extract("https://artificialanalysis.ai/leaderboards/models")` — the model grid is plain markdown rows: `| Model | context | creator | <Intelligence Index> | <cost per task USD> | <time per task min> | <first token s> |`.
2. The saved full text (footer path under `~/.hermes/cache/web/` when truncated) holds every row; grep it for `DeepSeek` to pull the variant rows (max / high / non-reasoning score differently).
3. Per-model URLs (`/models/deepseek-flash`) 404 for some models — do not conclude the model is unmeasured, go back to the leaderboard rows.
4. Report `index`, `$/task`, and `index per dollar` (`index / $/task`) together. Raw index answers "which is smarter"; index-per-dollar answers "which is worth running at volume".

## Last-known snapshot (fallback only, re-fetch before quoting)

Index v5.0.1 / cost per task:

- Claude Fable 5.2 (max) 65 / $26.54 · Gemini 4 Carbon (high) 60 / $5.48
- Claude Opus 5.5 (max) 59 / $10.04 · Claude Sonnet 5.5 (max) 55 / $10.02 · GPT-6.1 Sol (max) 55 / $1.27
- Kimi K3.1 Pro 46 / $3.68
- DeepSeek V4.1 Flash 1017 (max) 33 / $0.60 · (high) 29 / $0.46 · (non-reasoning) 19 / $0.43
- GLM-5.3-Flash 28 / $0.58 · gpt-6-luna 28 / $0.15
- Muse Ember (max) 36 / cost-per-task not published · Ling 3.1 Flash 1019 29.6 / open weights (self-host or cheap provider, no list API price)
- DeepSeek V4 Pro 0813 (max) 23 / $1.77

Some launches publish only agentic rows (Muse Ember: Terminal-Bench 40.9%, OSWorld 69.5%; Ling: SWE-bench Multilingual 88.5%)
with no intelligence-index coding score. Report the row that exists and say the coding comparison is unavailable —
do not silently treat a missing benchmark as a loss.

Normalise any of these to the user's own units before recommending: `cost_per_100_jobs = 100 * (20000/1e6 * p_in + 5000/1e6 * p_out)`,
then shrink by the free-tier share (a stack routing ~70% of jobs to free engines pays list price on the rest).
A multi-engine stack is priced as `sum(share_i * cost_i)`, not by its cheapest engine.

Derived: flash max ~55 index per dollar vs Opus 5.5 ~5.9 (about 9.4x better value per point), and flash's time-per-task is ~14.8 min vs Opus 25.2 min with far lower first-token latency.

## Framing the verdict honestly

Three separate questions, three separate answers:

- **Smarter?** Claude wins on raw index (flash is roughly 1.8x behind Opus, further behind Fable). Say so first.
- **Cheaper per unit of capability?** DeepSeek wins ~9x, and it is the open-weights runner-up behind Kimi K3.1 Pro.
- **Which one can actually do the job?** An API/subscription that cannot touch the user's machine, cannot run cron, and has 5-hour caps loses on execution even with a higher IQ. Separate "brain" from "hands" in the answer instead of pretending it is one ranking.
