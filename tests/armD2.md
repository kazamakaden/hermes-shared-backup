# รายงานวิจัย: ทำไม Multi-Agent จึงมักไม่คุ้มในงานเขียน และควรใช้เมื่อไหร่

## (1) สรุป 3 บรรทัด

หลักฐานจากหลายแหล่งชี้ตรงกันว่า multi-agent ได้เปรียบชัดในงานที่ "อ่าน" และแยกส่วนขนานได้ (ค้นคว้า ตรวจทาน) แต่เสียเปรียบในงานที่ "เขียน" เพราะทุกการเขียนมีการตัดสินใจแฝงที่ agent อื่นมองไม่เห็น ([balazscsorba.com](https://balazscsorba.com/blog/multi-agent-systems-when-worth-it)) ต้นทุน token ที่เพิ่มขึ้นและความแปรปรวนของผลลัพธ์ทำให้ต้องเทียบกับ single-agent baseline บนชุด eval เดียวกันก่อนเสมอ ([claude.com](https://claude.com/resources/articles/building-multi-agent-systems-when-and-how-to-use-them)) เกณฑ์ตัดสินที่วัดได้คือ: ลอง single agent บนงานจริง ~20 งานก่อน, แยกงาน read-heavy/write-heavy, เก็บ write ให้ thread เดียว และวัด task success rate / cost per successful task / latency เทียบ baseline

---

## (2) ข้อค้นพบสำคัญ 4 ข้อพร้อมตัวเลข

**ข้อ 1 — Multi-agent เปลือง token หลายเท่าตัว และส่วนที่เพิ่มไม่ได้ทำงานจริง**
Anthropic ระบุว่า "multi-agent implementations typically use **3-10x** more tokens than single-agent approaches for equivalent tasks" โดย overhead มาจากการทำ context ซ้ำข้าม agent, ข้อความประสานงาน และการสรุปเพื่อ handoff ([claude.com](https://claude.com/resources/articles/building-multi-agent-systems-when-and-how-to-use-them)) ขณะที่ระบบ research multi-agent ของ Anthropic เองใช้ token ประมาณ **15 เท่า** ของ chat และ agent เดี่ยวใช้ประมาณ **4 เท่า** โดย "token usage alone explained **80%** of performance variance in one browsing evaluation" ([levystreet.com](https://levystreet.com/engineering/multi-agent-systems-in-practice), [balazscsorba.com](https://balazscsorba.com/blog/multi-agent-systems-when-worth-it))

**ข้อ 2 — งานที่เป็นลำดับ (sequential) เสียหายหนักเมื่อใช้ multi-agent**
Google รายงานจาก "controlled evaluation of **180** agent configurations" ว่า "on tasks requiring strict sequential reasoning (like planning in PlanCraft), every multi-agent variant we tested degraded performance by **39-70%**" ตรงข้ามกับงานขนานได้ที่ centralized coordination "improved performance by **80.9%** over a single agent" และ Finance-Agent ได้ **+81%** ([research.google](https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work))

**ข้อ 3 — ในการทดลองเปรียบเทียบตรง ๆ single-agent ชนะทุกกลุ่มงาน และถูกกว่า/เร็วกว่า**
งาน ECER 2026 รายงานว่า "Over **48** scored runs spanning six task families, single-agent achieved a mean review score of **8.91/10** with a **100%** pass rate (**24/24**), while multi-agent achieved **7.90/10** with an **83.3%** pass rate (**20/24**)" พร้อมต้นทุนเฉลี่ย **0.93 cents** เทียบ **1.9 cents** และ latency **41.7 seconds** เทียบ **83.7 seconds** ([ecer.eraa.at PDF](https://ecer.eraa.at/archive/ecer-2026/papers/When_Do_Multi-Agent_LLM_Systems_Outperform_Single-Agent_Approaches_An_Empirical_Comparison_Across_Different_Task_Types.pdf))

**ข้อ 4 — ความผิดพลาดขยายตัวแบบทวีคูณ ถ้าไม่มีจุดตรวจกลาง**
Google วัด "error amplification" พบว่า "independent multi-agent systems (agents working in parallel without talking) amplified errors by **17.2x**" แต่ "centralized systems (with an orchestrator) contained this amplification to just **4.4x**" ([research.google](https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work)) สอดคล้องกับงาน BenchAgent ที่พบว่า "LLM-Debate gains **9.67 points** on HumanEval but loses **1.96 points** in pooled accuracy while consuming **1.39 times** the tokens of Core" และ "ChatEval gains **22.25 points** on IFEval but trails Core in pooled accuracy with **4.34 times** its token consumption" ([arxiv.org](https://arxiv.org/html/2606.05670v2))

---

## (3) ตัวเลข/ราคาที่พบ (คัดลอกตามแหล่ง ไม่คำนวณเอง)

| ตัวเลข | ข้อความตามแหล่ง | แหล่ง |
|---|---|---|
| 3-10x | "multi-agent implementations typically use 3-10x more tokens than single-agent approaches for equivalent tasks" | [claude.com](https://claude.com/resources/articles/building-multi-agent-systems-when-and-how-to-use-them) |
| ~15 เท่า | "multi-agent research runs use about 15 times the tokens of a chat" / "roughly 15 times the tokens of a chat" | [levystreet.com](https://levystreet.com/engineering/multi-agent-systems-in-practice), [balazscsorba.com](https://balazscsorba.com/blog/multi-agent-systems-when-worth-it) |
| ~4 เท่า | "agents use about 4 times the tokens of a chat" | [levystreet.com](https://levystreet.com/engineering/multi-agent-systems-in-practice) |
| 80% | "token usage alone explained 80% of performance variance in one browsing evaluation" | [levystreet.com](https://levystreet.com/engineering/multi-agent-systems-in-practice) |
| 2 to 4 times | "Token cost ... About 2 to 4 times a single agent" (ตารางเปรียบเทียบ) | [designgurus.io](https://www.designgurus.io/blog/single-agent-vs-multi-agent-systems) |
| 90.2 percent | "scored 90.2 percent higher than a single Claude Opus 4 agent on its internal research evaluation" | [designgurus.io](https://www.designgurus.io/blog/single-agent-vs-multi-agent-systems) |
| 8 calls / 3 or 4 calls | "If a single agent finishes in 8 calls ... the orchestrator alone may add 3 or 4 calls" | [designgurus.io](https://www.designgurus.io/blog/single-agent-vs-multi-agent-systems) |
| 180 | "controlled evaluation of 180 agent configurations" | [research.google](https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work) |
| 87% | "predictive model that identifies the optimal architecture for 87% of unseen tasks" | [research.google](https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work) |
| 39-70% | "every multi-agent variant we tested degraded performance by 39-70%" | [research.google](https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work) |
| 80.9% | "centralized coordination improved performance by 80.9% over a single agent" | [research.google](https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work) |
| +81% | "substantial gains on parallelizable tasks like Finance-Agent (+81%)" | [research.google](https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work) |
| 17.2x | "amplified errors by 17.2x" | [research.google](https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work) |
| 4.4x | "contained this amplification to just 4.4x" | [research.google](https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work) |
| 48 runs / 8.91 / 7.90 | "Over 48 scored runs ... single-agent achieved a mean review score of 8.91/10 ... multi-agent achieved 7.90/10" | [ecer.eraa.at](https://ecer.eraa.at/archive/ecer-2026/papers/When_Do_Multi-Agent_LLM_Systems_Outperform_Single-Agent_Approaches_An_Empirical_Comparison_Across_Different_Task_Types.pdf) |
| 24/24, 100%, 20/24, 83.3% | "100% pass rate (24/24) ... 83.3% pass rate (20/24)" | [ecer.eraa.at](https://ecer.eraa.at/archive/ecer-2026/papers/When_Do_Multi-Agent_LLM_Systems_Outperform_Single-Agent_Approaches_An_Empirical_Comparison_Across_Different_Task_Types.pdf) |
| 0.93 cents / 1.9 cents | "The mean estimated cost was 0.93 cents for single agent versus 1.9 cents for multi-agent" | [ecer.eraa.at](https://ecer.eraa.at/archive/ecer-2026/papers/When_Do_Multi-Agent_LLM_Systems_Outperform_Single-Agent_Approaches_An_Empirical_Comparison_Across_Different_Task_Types.pdf) |
| 41.7 s / 83.7 s | "the mean latency was 41.7 seconds versus 83.7 seconds" | [ecer.eraa.at](https://ecer.eraa.at/archive/ecer-2026/papers/When_Do_Multi-Agent_LLM_Systems_Outperform_Single-Agent_Approaches_An_Empirical_Comparison_Across_Different_Task_Types.pdf) |
| 79.70% vs 76.65% | "EvoAgent reaches 79.70% mean pooled accuracy versus 76.65% for Core" | [arxiv.org](https://arxiv.org/html/2606.05670v2) |
| 1.71–8.76 pp | "the other five MAS trail by 1.71–8.76 percentage points" | [arxiv.org](https://arxiv.org/html/2606.05670v2) |
| 9.67 / 1.96 / 1.39x | "LLM-Debate gains 9.67 points on HumanEval but loses 1.96 points in pooled accuracy while consuming 1.39 times the tokens" | [arxiv.org](https://arxiv.org/html/2606.05670v2) |
| 22.25 / 4.34x | "ChatEval gains 22.25 points on IFEval ... with 4.34 times its token consumption" | [arxiv.org](https://arxiv.org/html/2606.05670v2) |
| 3,302 | "with 3,302 instances per configuration per run" | [arxiv.org](https://arxiv.org/html/2606.05670v2) |
| ~20 | "Evaluate both versions on about 20 realistic queries first" / "tried on about 20 real tasks" | [balazscsorba.com](https://balazscsorba.com/blog/multi-agent-systems-when-worth-it), [oakgen.ai](https://oakgen.ai/blog/single-agent-vs-multi-agent-when-to-split) |
| ~45% | "a single agent already succeed more than roughly 45% of the time ... gains vanish above that level" | [oakgen.ai](https://oakgen.ai/blog/single-agent-vs-multi-agent-when-to-split) |
| 16+ tools | "a coding agent with access to 16+ tools" (tool-coordination trade-off) | [research.google](https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work) |

**ราคาเป็นตัวเงิน (USD ต่อ token):** ไม่พบข้อมูล — digest ไม่มีตัวเลขราคาต่อ token หรือค่าบริการ API เป็นดอลลาร์ มีเพียง "estimated cost" เป็น cents ในงาน ECER และการอธิบายเป็นจำนวนเท่าของ token เท่านั้น

---

## (4) ข้อจำกัด

**4.1 ข้อจำกัดของหลักฐานใน digest**

- งาน ECER ระบุเองว่า "The present results are tied to one fixed multi-agent pipeline, one router policy, and a limited benchmark subset" และ "quality is based on manual scoring, which introduces reviewer subjectivity" ([ecer.eraa.at](https://ecer.eraa.at/archive/ecer-2026/papers/When_Do_Multi-Agent_LLM_Systems_Outperform_Single-Agent_Approaches_An_Empirical_Comparison_Across_Different_Task_Types.pdf))
- BenchAgent จำกัดที่ backend เดียว (GPT-4.1) และ "all evaluated MAS trail Core in the Qwen3-32B GAIA run, while several exceed it with GPT-4.1" — ผลขึ้นกับโมเดล ([arxiv.org](https://arxiv.org/html/2606.05670v2))
- กรอบตัดสินของ Oakgen ระบุชัดว่า "It is my synthesis, not a published standard, and the thresholds are judgment calls" ([oakgen.ai](https://oakgen.ai/blog/single-agent-vs-multi-agent-when-to-split))
- หลายแหล่งใน digest ไม่มีวันที่เผยแพร่ (Published: N/A) เช่น balazscsorba.com และ PDF ทั้งสองฉบับ

**4.2 ข้อขัดแย้ง / ข้อมูลที่ยังไม่ยืนยัน**

1. **ตัวคูณ token ขัดกันเอง:** Anthropic ระบุ 3-10x ([claude.com](https://claude.com/resources/articles/building-multi-agent-systems-when-and-how-to-use-them)) แต่บทความอื่นสรุประบบ research ของ Anthropic ที่ ~15x ([levystreet.com](https://levystreet.com/engineering/multi-agent-systems-in-practice)) และตารางเปรียบเทียบอีกรายระบุ "About 2 to 4 times" ([designgurus.io](https://www.designgurus.io/blog/single-agent-vs-multi-agent-systems)) — ยังไม่มีการกระทบยอดใน digest
2. **ผลเชิงประจักษ์สวนทางกัน:** ECER พบ single-agent ชนะทุก task family ([ecer.eraa.at](https://ecer.eraa.at/archive/ecer-2026/papers/When_Do_Multi-Agent_LLM_Systems_Outperform_Single-Agent_Approaches_An_Empirical_Comparison_Across_Different_Task_Types.pdf)) ขณะที่ BenchAgent พบ EvoAgent ชนะ Core ที่ 79.70% vs 76.65% ([arxiv.org](https://arxiv.org/html/2606.05670v2))
3. **ข้อถกเถียง Anthropic vs Cognition:** FDE Times ระบุว่า "Anthropic and Cognition published opposite conclusions a day apart" โดย Cognition เสนอ "share full context" ส่วน Anthropic เน้น context isolation ([fdetimes.net](https://fdetimes.net/en/analysis/multi-agent-parallel-reads-single-writer))
4. **เกณฑ์ 45% ยังไม่ยืนยัน:** "Google and MIT found gains vanish above that level on their benchmarks, so it is a prompt to test, not a law" ([oakgen.ai](https://oakgen.ai/blog/single-agent-vs-multi-agent-when-to-split)) — digest ไม่มีตัวเลข 45% จากต้นฉบับ Google/MIT โดยตรง

**4.3 คำแนะนำเชิงปฏิบัติ 3 ข้อ**

1. **เริ่มจาก single-agent baseline บนงานจริง ~20 งาน แล้วบันทึก success rate ก่อน** ตามที่ระบุว่า "Evaluate both versions on about 20 realistic queries first ... Compare quality, tokens, latency and failure rate" และ "Build the single-agent baseline first, with the same tools and a fair token budget" ([balazscsorba.com](https://balazscsorba.com/blog/multi-agent-systems-when-worth-it), [oakgen.ai](https://oakgen.ai/blog/single-agent-vs-multi-agent-when-to-split))
2. **แยก read-heavy ออกจาก write-heavy และล็อก write ให้ thread เดียว** หลักคือ "keep writes single-threaded" / "Single writer, helpers read only" เพราะ "Writing code, editing shared state and making design choices do not [parallelize]" ([balazscsorba.com](https://balazscsorba.com/blog/multi-agent-systems-when-worth-it), [fdetimes.net](https://fdetimes.net/en/analysis/multi-agent-parallel-reads-single-writer))
3. **วัดด้วยตัวชี้วัด 5 ตัวเทียบ baseline และใส่ verification ที่ merge step** ได้แก่ "Task success rate, Rubric score, Cost per successful task, Latency (p50 และ p95), Coordination overhead" พร้อมกำหนดว่าใครมีสิทธิ์พูดว่า "done" ([levystreet.com](https://levystreet.com/engineering/multi-agent-systems-in-practice), [balazscsorba.com](https://balazscsorba.com/blog/multi-agent-systems-when-worth-it)) — และตรวจเพิ่มตามข้อกำหนดว่า "3. Clear verification points exist where subagents can validate work without requiring full context" ([claude.com](https://claude.com/resources/articles/building-multi-agent-systems-when-and-how-to-use-them))

---

## (5) แหล่งอ้างอิง

1. Csorba, B. — *Multi-agent systems: when they beat one agent, and when they do not* — https://balazscsorba.com/blog/multi-agent-systems-when-worth-it
2. Anthropic (Claude) — *When to use multi-agent systems (and when not to)* (2026-01-23) — https://claude.com/resources/articles/building-multi-agent-systems-when-and-how-to-use-them
3. Google Research — *Towards a science of scaling agent systems: When and why agent systems work* (2026-01-28) — https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work
4. ECER 2026 — *When Do Multi-Agent LLM Systems Outperform Single-Agent Approaches? An Empirical Comparison Across Different Task Types* — https://ecer.eraa.at/archive/ecer-2026/papers/When_Do_Multi-Agent_LLM_Systems_Outperform_Single-Agent_Approaches_An_Empirical_Comparison_Across_Different_Task_Types.pdf
5. arXiv — *Do More Agents Help? Evaluating Accuracy and Cost in LLM Multi-Agent Workflows* (2606.05670v2) — https://arxiv.org/html/2606.05670v2
6. Oakgen.ai — *Single Agent vs Multi-Agent: When to Split (Checklist)* (2026-11-12) — https://oakgen.ai/blog/single-agent-vs-multi-agent-when-to-split
7. Levy Street — *Multi-Agent Systems in Practice: When They Pay Off* (2026-10-19) — https://levystreet.com/engineering/multi-agent-systems-in-practice
8. Exzy AI — *Multi-Agent จำเป็นจริงไหม? เมื่อความฉลาดเพิ่มขึ้นพร้อม Complexity Tax* (2026-09-14) — https://exzy.ai/blogs/multi-agent-complexity-tax/
9. FDE Times — *Multi-agent systems: parallelise the reading, keep the writing in one thread* (2026-10-08) — https://fdetimes.net/en/analysis/multi-agent-parallel-reads-single-writer
10. Design Gurus — *Single-Agent vs Multi-Agent Systems: When Splitting the Work Is Worth It* (2026-11-11) — https://www.designgurus.io/blog/single-agent-vs-multi-agent-systems
11. Anthropic Engineering — *How we built our multi-agent research system* (2025-06-13) — https://www.anthropic.com/engineering/multi-agent-research-system

> หมายเหตุ: รายงานนี้เรียบเรียงจาก RAW WEB DIGEST ที่ให้มาทั้งหมด ไม่ได้คำนวณตัวเลขใหม่ และไม่ได้เพิ่มข้อมูลจากภายนอก digest หากหัวข้อใดไม่มีใน digest จะระบุว่า "ไม่พบข้อมูล" (ได้แก่ ราคา USD ต่อ token และตัวเลข 45% จากต้นฉบับ Google/MIT)