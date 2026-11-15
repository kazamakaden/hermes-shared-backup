SOURCE 1 [https://www.benchleader.com/models/claude-fable-5-2] (14 Nov 2026)
Claude Fable 5.2 (Anthropic, released 9 Nov 2026):
- AA Intelligence Index v5.0: 64.6 | BenchLeader Index 72.7 = #1 of 329 models
- Price $8.00 in / $40.00 out per 1M | Context 1M | Not open weights
- Terminal-Bench 65.8% | Arena WebDev 1838 | GPQA Diamond 93.9% | ARC-AGI-2 92.5% | LiveBench 2.0 84.9% | AA-LCR 83.3% | Vals Index 71.3%
- Not yet measured by SWE-bench
- Anthropic page: cache reads $0.20/M; speed up to 30% faster than Fable 5.1 (fast mode 2.5x)
- Claude Pro subscription $20/month includes Claude Code + Claude Research

SOURCE 2 [https://artificialanalysis.ai/models/releases/gemini-4-carbon] 
Gemini 4 Carbon (High):
- AA Intelligence Index: 60 | Context 1M | input text/image/speech/video
- Price $2.00 in / $10.00 out per 1M | cache discount 95%
- Cost per Intelligence Index task: $5.48
- TTFT 70.48s | output speed 66 tok/s | 31.1 min per task
- Verbosity: input 7.62B tokens, output/input ratio 2.686%, 205M output tokens from index
- Medium variant $4.68/task lowest; Low variant TTFT 14.10s
- BenchLeader: 69.5

SOURCE 3 [https://artificialanalysis.ai/models/deepseek-v4-1-flash-1017/]
DeepSeek V4.1 Flash 1017 (Max):
- AA Intelligence Index: 33 (median for comparable open-weight: 23)
- Price $0.30 in / $1.20 out per 1M (peak; official off-peak $0.15/$0.60) | cache discount 98%
- Cost per Intelligence Index task: $0.60
- TTFT 45.63s | output speed 162 tok/s | 14.3 min per task
- Verbosity: 174M output tokens = "very verbose" vs median 104M; output/input 0.881%
- Context 1M, text+image input, open weights, reasoning

SOURCE 4 [https://benchgen.com/models/inclusionai-ant-group/ling-3-1-flash-1019]
Ling 3.1 Flash 1019 (InclusionAI / Ant Group):
- 560B total / 25B active MoE, MIT license, 1M context, text-only, open weights
- SWE-bench Multilingual 88.5% | SWE-bench Pro 68.74% | SkillsBench 68.7%
- Humanity's Last Exam 37.44% (weak vs DeepSeek V4.1 Flash 63.9%, GLM-5.3 62.5%)
- siliconreport: Intelligence Index 29.6 (#23 of 58)
- Open weights = self-host ได้ฟรี หรือใช้ผ่าน provider ราคาต่ำ

SOURCE 5 [https://benchlm.ai/models/muse-ember] + [https://dev.meta.ai/resources/blog/build-with-muse-ember]
Muse Ember (Meta, released 9 Nov 2026):
- AA Intelligence Index: 36 | BenchLM overall 55.85/100 (#73 of 1033)
- Terminal-Bench 4.0 40.9% | OSWorld 2.1 69.5% | AA AutomationBench strict 37.8% | Agents' Last Exam (Linux) 61.6% | GDP.pdf 22.8%
- llm-benchmarks: avg 31.80 tokens/sec, TTFT 2690 ms
- Context 1M, proprietary, "smallest, most cost-efficient" Meta model
