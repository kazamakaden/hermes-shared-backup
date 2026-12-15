# Model value analysis (stack vs single models vs subscriptions)

Used when Kamin asks "who wins / who is worth more / what should I pay for". Answer in Thai, verdict per
category first, numbers under it, and one final recommendation line.

## Where the numbers come from

| Need | Source | What it gives |
|---|---|---|
| Intelligence + **cost per index task** + verbosity + TTFT + tok/s | `artificialanalysis.ai/models/<model>/` and `/models/releases/<family>` | AA Intelligence Index, price in/out, cache discount, cost per Intelligence Index task, output/input ratio |
| Independent boards + subscription-side bundles | `benchleader.com/models/<model>` | BenchLeader Index, Terminal-Bench, Arena WebDev, GPQA, ARC-AGI-2, LiveBench |
| Coding index + pairwise price | `llmbenchmark.ai/compare/<a>-vs-<b>` | coding index, output $/M, cost per turn |
| Plan prices | `claude.com/pricing`, `openai.com/chatgpt/pricing`, `openrouter.ai/pricing`, `console.groq.com/docs/rate-limits` | tier prices and free-tier request/token caps |
| Official token prices | provider docs (`api-docs.deepseek.com/quick_start/pricing.md`) | cache-hit/miss, peak/off-peak — always prefer over aggregator numbers |

Aggregator and provider numbers disagree (e.g. one lists a lower output price than the provider's peak rate).
Quote the provider's page for money and say which number is peak vs off-peak.

## The two metrics that settle most arguments

1. **Cost per 100 tasks** at the user's real task shape (20k in + 5k out is a fair default):
   `100 * (20000/1e6*in_price + 5000/1e6*out_price)`.
2. **Intelligence per dollar** = index / cost — this is what makes a 90x cheaper stack still "worth more" even
   when it loses ~20% on raw intelligence. Report both, never the ratio alone.

For a stack, the intelligence ceiling is its strongest member, and cost is the weighted mix of engines
(70% free engines + 20% bulk + 10% advisor is the working split here ≈ $0.40 per 100 tasks).

## Weighted scorecard for a student budget

Weights that matched the user's priorities: coding 25, research 15, quota/volume 15, cost 20, images 10,
automation 10, ecosystem 5. Score each option 0-10 per row, then compare totals as a percentage
("stack is +23% over Claude Pro") — a percentage lands better than a raw score table.

### Publish the weights, and show where they flip

When he asks "which one wins and what %", print the weight table, the winner per category, the weighted total
and one sensitivity line. Working weights for his API-only student use: cost 25, stability/quota 15,
short-medium accuracy 20, long-horizon agentic 15, speed 10, access 10, multimodal 5; win% = own / (own + other).
On those weights the stack lands ~76.5 vs Claude ~64 → 54.4% : 45.6%. Raising long-agentic to 40 puts it at
exactly 50/50; a money-only lens (cost 45) gives 58.7% : 41.3%. Always include the flip line — it names the
evidence that would change the verdict instead of defending a number.

### $8/month: the verdict is "keep most of the money"

At 20k in + 5k out per task: Flash $0.012 peak / $0.006 off-peak, V4 Pro $0.0462 / $0.0231. The team's real mix
(70% free / 20% Flash / 10% Pro) ≈ $0.70 per 100 tasks, so $8 buys ~1,140 tasks/month (~2,279 off-peak) while a
student actually runs 100-300/month = $0.70-2.11. $20 buys ~2,849 tasks of the same mix, or one Claude Pro /
ChatGPT Plus chat subscription with no API at all. Say the trade out loud: the stack costs time and setup, the
subscription costs money and still no automation. Recommend ChatGPT Go ($8) only when images, voice or mobile
matter — those are the stack's weakest seats.

## Label every column: measured vs sourced

Kamin pushes back hard on "we are not smart?" — the answer has to separate what you ran from what a leaderboard
claims, in the same message:

| Column | Where it comes from | How to say it |
|---|---|---|
| Our engines (gemini, groq, dsh, dsh-pro) | your canonical tests, pass/fail + wall + chars | "วัดเอง N/N" |
| Claude / Codex / GPT families | vendor boards and AA/BenchLeader, no key = never run | "ตัวเลขผู้ประกาศ ยังไม่ได้วัดเอง" |

Never blend the two into one score, and never imply a benchmark gap was reproduced by your tests. When every
engine passes, the honest headline is "no measurable gap at this task size — decide on price, speed and
availability", followed by what the tests *cannot* see yet.

## Short tests cannot rank models — the ladder that can

Saturation is the mechanism: a 1-function or 1-class task is passed by every model above ~60 index, so a sweep
proves *reliability at small scale*, not intelligence. Escalate before claiming parity or a gap:

1. **L1 short function** — parsing + validation edge cases. All engines pass; use it as a smoke check, not a ranking.
2. **L2 medium class** — state, eviction/expiry, injected clock, stats counters. Still passes everywhere; exposes
   verbosity cost (who drafts five times).
3. **L3 multi-file** — module + test suite + refactor under a fixed interface. First rung where designs diverge.
4. **L4 long agentic** — 100k+ tokens, hours of tool use, ambiguous goal. This is the rung the flagship scores
   actually measure (AA index tasks run 123k-274k output tokens), so it is the only fair place to compare $/task.
5. **L5 the user's own work** over days — coursework, API, real repairs. The rung he cares about; schedule it with
   `cronjob` and log each run to disk instead of calling it once.

Cost of the whole L1-L3 battery across four engines: ~$0.03. That is why a ladder beats one expensive A/B.


## Never divide across task bases — the one arithmetic error that survives review

`index / cost-per-task` is only a ratio when both numbers describe the same task. Publishing an index measured on
a 123k-output benchmark task divided by the cost of a 20k-in/5k-out job inflates value by more than 10x, and the
number looks authoritative enough to be believed for weeks.

Convert the cheap model to the benchmark's token shape before dividing:

```
cost_at_benchmark = in_tokens/1e6 * in_price + out_tokens/1e6 * out_price   # 20k in, 123k out for an AA index task
```

Worked at that shape: DeepSeek Flash **$0.154/task** and V4 Pro **$0.513/task**, i.e. **243-338 idx/$** and
**79-109 idx/$** — which puts Pro level with Claude Haiku 5.5 (88) rather than far above it. The small-task
figure ($0.012) divided into the same index gives 4,333 idx/$, a pure artefact that one "for real?" question
from the user correctly destroyed.

Two ways to state the result, both defensible, never mixed:

- **Cheaper at equal output volume:** Flash vs Carbon 36x, vs Opus 65x, vs Fable 173x.
- **Value ratio on one shared basis:** the idx/$ ladder above, with the basis named in the same sentence.

## Standing money rule (Kamin)

If a capability is not cheap it is not worth paying for. So the closing recommendation is never a subscription and
never "buy the bigger model": give cost per task, then the cheapest decisive test that would settle the question
(e.g. ~20 of his real tasks through the pro model off-peak, capped thinking, ≈$0.35 total) and let the result
decide. Frame an unmeasured vendor column as "ตัวเลขผู้ประกาศ ยังไม่ได้วัดเอง" and say what the cheap test would
have to show before any upgrade is justified.

## DeepSeek capacity math (how long a top-up lasts)

- Prices are **peak and off-peak** with cache hit/miss separation; off-peak is 50% off and cache hits are ~50x
  cheaper than misses on input, so the same balance buys very different volumes depending on when work runs.
- Off-peak window in UTC maps onto the user's sleep hours (roughly 23:30-07:30 Thai) — schedule bulk work there
  and say so; it is the single biggest lever after routing work to free engines.
- Capacity answer format: balance now (fetch from the provider's balance endpoint, not memory) → tasks per
  profile (small/medium/large) → months at 100/300/600 tasks per month with 70% on free engines.

## Verified snapshot (re-check before quoting; prices move quarterly)

- DeepSeek Flash ≈ $0.30/$1.20 peak, $0.15/$0.60 off-peak, cache hit $0.006/M; Pro ≈ $1.32/$3.96 peak.
- Gemini 4 Carbon (High): AA 60, $2/$10, ~$5.48 per AA task, TTFT ~70s, very verbose.
- Gemini 4 Hydrogen: AA 51 (54 xhigh), BenchLeader 63.4 (#15 Arena Text 1490), $1.50/$7.50; free tier is **20
  requests/day** — plan sweeps around that wall.
- Claude Fable 5.2: BenchLeader 72.7 (#1, Nov 2026), AA 65, $8/$40, cache read $0.20, **$26.54 per index task**
  because it emits 274k output tokens/task, TTFT ~267 s. Opus 5.5: 68.4, $4/$20, $10.04/task, T-Bench 65.8% #1.
- Value end of the same board: GPT-6.1 Sol 66.6 BenchLeader at $2/$10 = $1.27/task; Terra $1/$5 = $0.96/task;
  Claude Haiku 5.5 $0.10/$0.50 = $0.41/task. A 6-point index drop is often a 10-20x price drop.
- **Ranked by index per dollar** (index ÷ cost-per-task): Haiku 5.5 87.8 > Terra 53.1 > Sol 43.3 > Carbon 10.9 >
  Astra 9.1 > Opus 5.5 5.9 > Fable 5.2 2.4. Quote this ladder when he asks "who is worth the money", with
  tasks-per-$1 beside it (Haiku 2.4, Terra 1.0, Sol 0.8, Opus 0.1, Fable 0.04) — the flagship is last in both,
  which is the whole answer and needs no extra adjectives. Keep index-task dollars apart from the stack's own
  small-task dollars; say which basis a ratio uses inside the sentence.
- GPT-6.1 Terra: $1/$5. GPT-6 Astra: $10/$50.
- Ling 3.1 Flash 1019 (open weights, MIT): SWE-bench Multilingual 88.5%, AA ~29.6, weak HLE.
- Muse Ember (Meta): AA 36, TTFT ~2.7s, ~32 tok/s, Terminal-Bench 40.9%.
- Subscriptions: Claude Pro $20, ChatGPT Plus $20, **ChatGPT Go $8 (includes light Codex + images)**, Claude Max
  $100/$200, ChatGPT Pro ~$110. ChatGPT Go is the only plan that competes with this stack inside an $8 budget,
  and it wins only on images/voice/zero-setup — not on volume, automation or cost.
