=== SOURCE 1: BenchLeader index (reconciled 256 benchmarks), standings 13-14 Nov 2026 — https://www.benchleader.com/ ===
As of 13 Nov 2026, best overall = Claude Fable 5.2 (Anthropic), BenchLeader Index 72.7, ahead of Gemini 4 Carbon (69.5) and Claude Opus 5.5 (68.4). 6 configurations sit within Fable 5.2's margin of error. GPT-6.1 Terra gives the most quality per dollar among the top 15 at $2.00 per 1M tokens blended. 337 models ranked, 606 configurations, rebuilt every 6 hours.
Top 10 (index | blended $/M):
1 Claude Fable 5.2 (max) 72.7 | $16.00
2 Gemini 4 Carbon (high) 69.5 | $4.00
3 Claude Opus 5.5 (max) 68.4 | $8.00
4 GPT-6 Astra (max) 67.1 | $20.00
5 Claude Fable 5.1 (max) 66.6 | $20.00
6 GPT-6.1 Sol (max) 66.6 | $4.00
7 Claude Fable 5 66.3 | $20.00
8 GPT-5.6 Sol (max) 65.3 | $8.00
9 Gemini 4 Argon (high) 65.3 | $4.00
10 Claude Opus 5 (max) 64.9 | $10.00
#15 Gemini 4 Hydrogen (high) 63.4 | $3.00 — released 12 Nov 2026, NEW.
Best by use case (Nov 2026): overall = Claude Fable 5.2; coding = Claude Opus 5.5; agents = Claude Sonnet 5.5; cheap = Gemini 3.7 Flash; open-weights = Kimi K3; fastest = Grok 4.20 Multi-Agent.
Price change: DeepSeek V4 Pro input moved $0.66/M -> $1.32/M (+100%).

=== SOURCE 2: Artificial Analysis Intelligence Index v5 comparison, captured Nov 2026 — https://artificialanalysis.ai/models/comparisons ===
                           Fable 5.2(max) | Gemini 4 Carbon(high) | GPT-6 Astra(max)
Intelligence Index                65      |        60              |      57
Terminal-Bench 4.0              59.6%     |      65.2%             |    59.1%
FrontierCode-AA 2.0             48.8%     |      40.6%             |    42.4%
AutomationBench-AA              76.4%     |      77.8%             |    68.5%
HLE-Diamond                     80.2%     |      69.1%             |    63.8%
AA-Omniscience v1.1               67      |        54              |      42
Input $/1M                      $8.00     |      $2.00*            |    $10.00
Output $/1M                    $40.00     |     $10.00*            |    $50.00
Cache hit $/1M                  $0.20     |      $0.10             |     $1.00
Cost per task                  $26.54     |      $5.48             |     $6.24
Output tokens per task           274k     |       123k             |      52k
Time to first answer token     267.23s    |     64.71s             |   228.86s
Output speed                    97 tok/s  |      72 tok/s          |    36 tok/s
*Carbon list price is $4/$20; $2/$10 is the introductory rate to 30 Nov 2026 (AA's $5.48 uses $2/$10).

=== SOURCE 3: cost per index task + list price, 1 Nov 2026 — https://wojciech.io/insights/ai-models-october-2026-tldr/ ===
Model | Index | cost per index task | list in/out per 1M
Gemini 4 Carbon | 59 | $7.76 | $4/$20 ($2/$10 intro)
Claude Opus 5.5 | 58 | $10.04 | $4/$20
GPT-6 Astra | 57 | $6.24 | not rechecked
GPT-6.1 Sol | 55 | $1.27 | $2/$10
Claude Sonnet 5.5 | 54 | $10.02 | $2/$10
GPT-6.1 Terra | 51 | $0.96 | $1/$5
Gemini 4 Argon | 50 | $7.68 | $2/$10 to 30 Nov, then $4/$20
Claude Haiku 5.5 | 36 | $0.41 | $0.10/$0.50 (<=100k prompt)
Grok 4.7 | 35 | $6.18 | $2/$6
Gemini 3.8 Flash | 31 | $7.77 | $0.75/$3.75 to 31 Dec, then $1.50/$7.50
Carbon is verbose: 300M tokens on the run vs median 72M.

=== SOURCE 4: LMArena Text (style-controlled), board published 11 Nov 2026 — https://www.benchleader.com/benchmarks/lmarena_text ===
Top: 1 Gemini 4 Carbon (high) 1526 | 2 Gemini 4 Argon (high) 1522 | 3 Muse Wonder (max, Meta) 1511 | 4 Claude Opus 5.5 (high) 1507 | 5 Claude Fable 5 (high) 1504 | 6 Claude Opus 4.6 (high) 1503 | 7 Claude Fable 5.1 (max) 1502 | 8 Claude Opus 4.7 (high) 1501 | 9 Gemini 3.8 Flash (high) 1497 | 10 Muse Spark 1.3 (max) 1497 | 13 Gemini 4 Hydrogen (high) 1490 (new).
384 model configs with published Arena result. 100-point Elo gap ~ 64% win rate. Caveat: measures chat preference, self-selected voters; new models take weeks to settle.
Other LMArena boards (11 Nov 2026): WebDev #1 Claude Fable 5.2 (xHigh) 1838; Vision #1 Claude Fable 5 (High) 1326; best open-weights on WebDev Kimi K3.1 Pro 1687.

=== SOURCE 5: task-level picks, 6 Nov 2026 — https://geotoolbox.ai/blog/best-ai-model ===
Coding = Claude Opus 5.5 (Terminal-Bench official 65.8% after 9 Nov re-grade; Mercor APEX-SWE 67.6%). Runner-up Claude Sonnet 5.5 (63.9% / 66.4%).
Knowledge work/agents = Claude Opus 5.5 leads AA (59 vs 50) + GDPval-AA 1866; Gemini 4 Argon wins Arena 1523 vs 1505 and APEX-Agents 82.4% vs 73.5%.
Best value API = GPT-6.1 Sol: AA 55 at $1.27/task vs Opus 5.5 59 at $10.04 (7.9x cheaper for 4 index points less). Terminal-Bench 60.9% vs GPT-6 Astra 60.3% (within CI).
Low-cost high-volume = GPT-6.1 Sol medium: 46 at $0.36/task; GPT-6.1 Terra xhigh: 45 at $0.40/task.
Note: Gemini 4 Carbon tops Arena/AA/Mercor but is NOT publicly available (restricted rollout to selected cyber defenders).

=== SOURCE 6: DeepSeek official pricing — https://api-docs.deepseek.com/quick_start/pricing ===
Per 1M tokens, Flash / Pro: input cache-hit $0.006 / $0.044 peak; input cache-miss $0.30 / $1.32 peak; output $1.20 / $3.96 peak. Off-peak = exactly half ($0.15/$0.60 flash; $0.66/$1.98 pro). Context 1M, max output 384K, thinking mode default, tool calls + JSON + FIM.
(Team routing: Gemini 4 Hydrogen + Groq + OpenRouter free tiers = $0; dsh = DeepSeek Flash; dsh-pro = DeepSeek V4 Pro.)

=== SOURCE 7: frontier price basket — https://modelpricewatch.com/reports/state-of-llm-pricing-2026-11/ ===
LLM Price Index (equal-weight blended price across 10 flagship models, one per lab) = $5.14 per 1M tokens on 1 Nov 2026, unchanged from 1 Oct 2026. No seat changed, no list price moved.
