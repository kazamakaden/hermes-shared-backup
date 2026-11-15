# รายงานวิจัย: ทำไม Multi-Agent จึงมักไม่คุ้มในงานเขียน และควรใช้เมื่อไหร่

> ที่มา: RAW WEB DIGEST ที่ให้มาเท่านั้น (ไม่มีการคำนวณหรือเพิ่มตัวเลขใหม่)

---

## 1) บทสรุปผู้บริหาร (3–5 บรรทัด)

หลักฐานใน digest ชี้ไปทางเดียวกันว่างาน "เขียน" (เขียนโค้ด แก้ shared state ตัดสินใจเรื่องสไตล์) เป็นงานที่ multi-agent มักไม่คุ้ม เพราะทุก action มี "implicit decisions" ที่เอเจนต์อื่นมองไม่เห็น ทำให้ผลลัพธ์ขัดกันและเกิด error สะสม [https://balazscsorba.com/blog/multi-agent-systems-when-worth-it] ในขณะที่งาน "อ่าน" (ค้นหา สรุป ตรวจทาน) แตกขนานได้ดีและได้ประโยชน์จริง [https://claude.com/blog/building-multi-agent-systems-when-and-how-to-use-them] ราคาที่ต้องจ่ายคือ token เพิ่มขึ้นหลายเท่า (3–10x หรือ ~15x ของ chat) บวกค่า coordination และ debugging ที่ยากขึ้น [https://website.claude.com/blog/building-multi-agent-systems-when-and-how-to-use-them] งานทดลองจริงพบว่า single-agent ชนะ multi-agent ทุกตระกูลงานที่ทดสอบ (8.91/10 เทียบ 7.90/10) และถูกกว่า/เร็วกว่าด้วย [https://ecer.eraa.at/archive/ecer-2026/papers/When_Do_Multi-Agent_LLM_Systems_Outperform_Single-Agent_Approaches_An_Empirical_Comparison_Across_Different_Task_Types.pdf] แนวทางที่ปลอดภัยคือเริ่ม single agent + harness ดี ๆ แล้วเพิ่ม subagent เฉพาะจุดที่มีเหตุผล측ได้Only (อ่านอย่างเดียว หรือ reviewer ที่ context สะอาด) [https://exzy.ai/blogs/multi-agent-complexity-tax/]

---

## 2) ข้อค้นพบสำคัญ (พร้อมตัวเลขและอ้างอิง)

**ข้อ 1 — งานเขียนเสียเปรียบเพราะ "การกระทำมีการตัดสินใจแฝง" และต้องเขียนในเธรดเดียว**
Cognition (มิ.ย. 2025) ในบทความ "Don't Build Multi-Agents" วางหลักสองข้อ: แชร์ context และ "actions carry implicit decisions" จึงแนะนำให้ **keep writes single-threaded** [https://balazscsorba.com/blog/multi-agent-systems-when-worth-it] ตัวอย่างที่ยก: subagent หนึ่งเขียนฟังก์ชันวันที่เป็น UTC อีกตัวเขียน interface ที่สมมติ local time — แต่ละตัว "ถูก" เมื่อดูเดี่ยว แต่ผิดเมื่อรวมกัน [https://fdetimes.net/en/analysis/multi-agent-parallel-reads-single-writer] ในทางกลับกัน Anthropic รายงานว่า multi-agent research system ที่ใช้ Claude Opus 4 เป็น orchestrator + Claude Sonnet 4 เป็น worker ให้คะแนน **สูงกว่า single Claude Opus 4 agent 90.2%** ในการประเมิน research ภายใน — แต่เป็นงาน breadth-first search ไม่ใช่งานเขียน [https://www.designgurus.io/blog/single-agent-vs-multi-agent-systems]

**ข้อ 2 — งานที่เป็นลำดับ (sequential) แย่ลงชัดเจนเมื่อเพิ่ม agent**
Google Research ทดสอบ **180 agent configurations** พบว่า multi-agent coordination ให้ผลดีมากบนงาน parallelizable เช่น Finance-Agent **+81%** และ centralized coordination ดีขึ้น **80.9%** เทียบ single agent แต่บนงาน sequential อย่าง PlanCraft ทุก variant ของ multi-agent **ลดประสิทธิภาพลง 39–70%** [https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work] ตัวเลขนี้ตรงกับที่ balazscsorba สรุปว่า "Sequential tasks degraded by 39 to 70% in multi-agent variants in Google's study" [https://balazscsorba.com/blog/multi-agent-systems-when-worth-it]

**ข้อ 3 — ต้นทุน token และ error amplification สูงกว่า baseline อย่างมีนัยสำคัญ**
Anthropic ระบุว่า multi-agent implementations โดยทั่วไปใช้ token **มากกว่า single-agent 3–10 เท่า** สำหรับงานที่เทียบเท่ากัน เนื่องจาก context ถูกทำซ้ำ, มีข้อความ coordination และการสรุปเพื่อ handoff [https://website.claude.com/blog/building-multi-agent-systems-when-and-how-to-use-them] แหล่งอื่นรายงานว่า multi-agent research ใช้ **ประมาณ 15 เท่าของ token ที่ chat ใช้** ขณะที่ agent เดี่ยวใช้ประมาณ **4 เท่า** [https://levystreet.com/engineering/multi-agent-systems-in-practice] ด้านความน่าเชื่อถือ Google พบว่า independent multi-agent system (ขนานกันโดยไม่คุยกัน) **ขยาย error ขึ้น 17.2 เท่า** ส่วน centralized ที่มี orchestrator จำกัดไว้ที่ **4.4 เท่า** [https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work]

**ข้อ 4 — เกณฑ์ตัดสินที่วัดได้: ต้องชนะ baseline ด้วยตัวเลข ไม่ใช่ด้วยจำนวน agent**
งานทดลองแบบ reproducible บน **48 scored runs / 6 task families** รายงานว่า single-agent ทำคะแนน **8.91/10 pass rate 100% (24/24)** ขณะที่ multi-agent ได้ **7.90/10 pass rate 83.3% (20/24)** และ multi-agent ยังช้ากว่า/แพงกว่า (latency 83.7 วินาที เทียบ 41.7 วินาที) [https://ecer.eraa.at/archive/ecer-2026/papers/When_Do_Multi-Agent_LLM_Systems_Outperform_Single-Agent_Approaches_An_Empirical_Comparison_Across_Different_Task_Types.pdf] เช่นเดียวกัน BenchAgent พบว่า EvoAgent ได้ **79.70%** เทียบ Core **76.65%** แต่อีก **5 configurations แพ้อยู่ 1.71–8.76 percentage points** และ LLM-Debate แม้ได้ **+9.67 points บน HumanEval** แต่ pooled accuracy **ลด 1.96 points** พร้อมใช้ token **1.39 เท่า** ของ Core [https://arxiv.org/html/2606.05670v2] เกณฑ์ที่Oakgenเสนอคือ: ต้องผ่าน gate 2 ข้อ (ทดลองบนงานจริงราว **20 งาน** แล้วยังด้อยกว่า และงานมีมูลค่าคุ้ม token หลายเท่า) ไม่ติด stop sign และตอบ yes อย่างน้อย **3 fit questions** โดย stop sign สำคัญคือถ้า single agent สำเร็จอยู่แล้ว **มากกว่าราว 45%** ให้คง single agent ไว้ก่อน (ผู้เขียนระบุเองว่าเป็น judgment call ไม่ใช่มาตรฐาน) [https://oakgen.ai/blog/single-agent-vs-multi-agent-when-to-split]

---

## 3) ตัวเลข/ราคาที่พบ (คัดลอกตามแหล่ง — ไม่คำนวณเอง)

| ตัวเลข | บริบท | แหล่ง (คัดลอกตามต้นฉบับ) |
|---|---|---|
| 3–10x | "multi-agent implementations typically use 3-10x more tokens than single-agent approaches for equivalent tasks" | https://website.claude.com/blog/building-multi-agent-systems-when-and-how-to-use-them |
| ~15 เท่า / ~4 เท่า | "agents use about 4 times the tokens of a chat and multi-agent systems about 15 times" | https://levystreet.com/engineering/multi-agent-systems-in-practice |
| 15 times | "Anthropic reports large gains here at roughly 15 times the tokens of a chat" | https://balazscsorba.com/blog/multi-agent-systems-when-worth-it |
| About 2 to 4 times | ตารางเปรียบเทียบ: "Token cost … About 2 to 4 times a single agent" | https://www.designgurus.io/blog/single-agent-vs-multi-agent-systems |
| 180 agent configurations | จำนวน configuration ที่ Google ประเมิน | https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work |
| +81% / −70% / 80.9% | Finance-Agent / PlanCraft / centralized coordination | https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work |
| 39–70% | "every multi-agent variant we tested degraded performance by 39-70%" | https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work |
| 17.2x / 4.4x | error amplification: independent / centralized | https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work |
| 87% | "predictive model that identifies the optimal architecture for 87% of unseen tasks" | https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work |
| 8.91/10, 100%, 24/24 | single-agent mean review score / pass rate | https://ecer.eraa.at/archive/ecer-2026/papers/When_Do_Multi-Agent_LLM_Systems_Outperform_Single-Agent_Approaches_An_Empirical_Comparison_Across_Different_Task_Types.pdf |
| 7.90/10, 83.3%, 20/24 | multi-agent mean review score / pass rate | https://ecer.eraa.at/archive/ecer-2026/papers/When_Do_Multi-Agent_LLM_Systems_Outperform_Single-Agent_Approaches_An_Empirical_Comparison_Across_Different_Task_Types.pdf |
| **0.93 cents vs 1.9 cents** | "The mean estimated cost was 0.93 cents for single agent versus 1.9 cents for multi-agent" | https://ecer.eraa.at/archive/ecer-2026/papers/When_Do_Multi-Agent_LLM_Systems_Outperform_Single-Agent_Approaches_An_Empirical_Comparison_Across_Different_Task_Types.pdf |
| 41.7 s vs 83.7 s | mean latency single vs multi-agent | https://ecer.eraa.at/archive/ecer-2026/papers/When_Do_Multi-Agent_LLM_Systems_Outperform_Single-Agent_Approaches_An_Empirical_Comparison_Across_Different_Task_Types.pdf |
| 48 scored runs | จำนวน run ที่ให้คะแนนใน benchmark subset | https://ecer.eraa.at/archive/ecer-2026/papers/When_Do_Multi-Agent_LLM_Systems_Outperform_Single-Agent_Approaches_An_Empirical_Comparison_Across_Different_Task_Types.pdf |
| 79.70% vs 76.65% | EvoAgent vs BenchAgent Core pooled accuracy | https://arxiv.org/html/2606.05670v2 |
| 1.71–8.76 percentage points | ระยะที่ 5 MAS อื่นตามหลัง Core | https://arxiv.org/html/2606.05670v2 |
| +9.67 / −1.96 points | LLM-Debate บน HumanEval / pooled accuracy | https://arxiv.org/html/2606.05670v2 |
| 1.39 times | token ของ LLM-Debate เทียบ Core | https://arxiv.org/html/2606.05670v2 |
| +22.25 points / 4.34 times | ChatEval บน IFEval / token เทียบ Core | https://arxiv.org/html/2606.05670v2 |
| 3,302 instances | จำนวน instance ต่อ configuration ต่อ run | https://arxiv.org/html/2606.05670v2 |
| 90.2 percent | multi-agent research system เทียบ single Claude Opus 4 agent | https://www.designgurus.io/blog/single-agent-vs-multi-agent-systems |
| ~20 tasks / ~20 realistic queries | จำนวนงานที่แนะนำให้ทดสอบก่อนเพิ่ม agent | https://oakgen.ai/blog/single-agent-vs-multi-agent-when-to-split และ https://balazscsorba.com/blog/multi-agent-systems-when-worth-it |
| 45% | stop sign "single agent already succeed more than roughly 45%" | https://oakgen.ai/blog/single-agent-vs-multi-agent-when-to-split |
| 80% | "token usage alone explained 80% of performance variance in one browsing evaluation" | https://levystreet.com/engineering/multi-agent-systems-in-practice |

**ราคาในหน่วยสกุลเงินอื่น/ราคาบริการ:** ไม่พบข้อมูล (digest มีเฉพาะ "cents" ตามตารางข้างต้น)

---

## 4) ข้อจำกัด / ข้อมูลที่ยังไม่ยืนยัน / ข้อขัดแย้ง

**ข้อจำกัดของหลักฐานใน digest**
- งานทดลอง comparative หลัก (ecer) ระบุเองว่าผลผูกกับ **one fixed multi-agent pipeline, one router policy, และ limited benchmark subset** และคุณภาพวัดด้วย **manual scoring** ซึ่งมีอัตวิสัย โดยเฉพาะงานปลายเปิดอย่าง web research [https://ecer.eraa.at/archive/ecer-2026/papers/When_Do_Multi-Agent_LLM_Systems_Outperform_Single-Agent_Approaches_An_Empirical_Comparison_Across_Different_Task_Types.pdf]
- BenchAgent เป็น preprint และผลขึ้นกับ backend: "all evaluated MAS trail Core in the Qwen3-32B GAIA run, while several exceed it with GPT-4.1" [https://arxiv.org/html/2606.05670v2]
- เกณฑ์ของ Oakgen ผู้เขียนระบุชัดว่าเป็น synthesis ของตนเอง ไม่ใช่ published standard และ "the thresholds are judgment calls" รวมถึง stop sign 45% เป็น "a prompt to test, not a law" [https://oakgen.ai/blog/single-agent-vs-multi-agent-when-to-split]
- Survey ด้าน efficiency เตือนว่าการเปรียบเทียบต้องเทียบกับ baseline ที่แข็งแรงที่สุดที่เกี่ยวข้อง ไม่ใช่อนุมานจากจำนวน agent และชี้ว่าภายใต้ thinking-token budget ที่เท่ากัน single-agent ที่แข็งแรงมักเท่าหรือชนะ multi-agent ในเงื่อนไข shared information [https://lexiang-xiong.github.io/Awesome-Efficient-MAS/assets/Efficiency_LLM_MAS_Survey.pdf]

**ข้อขัดแย้งของตัวเลขที่ยังไม่ยุติ**
- ตัวคูณ token ขัดกันระหว่างแหล่ง: **3–10x** [website.claude.com], **~15x ของ chat** [levystreet, balazscsorba], และ **2–4x** [designgurus] — digest ไม่มีข้อมูลพอจะ reconcile ว่าตัวเลขใดถูกต้องสำหรับสภาพงานแบบใด
- ทิศทางผลลัพธ์ขัดกันบางส่วน: Anthropic เห็นประโยชน์ชัดใน 3 สถานการณ์ (context pollution, parallelization, specialization) [https://claude.com/resources/articles/building-multi-agent-systems-when-and-how-to-use-them] ขณะที่ ecer พบ multi-agent แพ้ทุก task family [ecer] และ arxiv พบว่า MAS ส่วนใหญ่ตามหลัง Core [arxiv] — ยังไม่พบข้อมูลใน digest ที่อธิบายความต่างนี้ได้ครบ
- วันที่เผยแพร่ของหลายแหล่งเป็นปี 2026 (เช่น exzy.ai 2026-09-14, oakgen 2026-11-12) ซึ่งเป็นอนาคต relative to ความรู้ทั่วไป — **ยังไม่ยืนยัน** ความถูกต้องของ metadata วันที่เหล่านี้จาก digest

**ข้อมูลที่ไม่พบ**
- ราคา API ต่อ token, ค่าใช้จ่ายเป็นดอลลาร์ต่อเดือน, SLA ของผู้ให้บริการ: **ไม่พบข้อมูล**
- ตัวเลขผลการทดลองเฉพาะ "งานเขียนเอกสาร/คอนเทนต์" โดยตรง (digest มีงานเขียนโค้ดและ web research): **ไม่พบข้อมูล**
- เกณฑ์ตัวเลขที่เป็นมาตรฐานอุตสาหกรรมรับรอง (เช่น ISO/benchmark มาตรฐาน): **ไม่พบข้อมูล**

---

## 5) คำแนะนำเชิงปฏิบัติ 3 ข้อ

**ข้อ 1 — สร้าง single-agent baseline ก่อน แล้ววัดด้วยชุดทดสอบเล็กแต่จริง**
เริ่มจาก agent เดียว + harness ดี ๆ (คำสั่งชัด, tool ดี, compaction/checkpoints) และวัดบนงานจริงราว **20 งาน** ตามที่ Anthropic แนะนำ บันทึก success rate, token, latency, failure rate แล้วจึงตั้งสมมติฐานว่าจะเพิ่ม agent [https://balazscsorba.com/blog/multi-agent-systems-when-worth-it] [https://oakgen.ai/blog/single-agent-vs-multi-agent-when-to-split]

**ข้อ 2 — แยก "อ่าน" กับ "เขียน" ให้ชัด: ขนานได้เฉพาะการอ่าน ให้เขียนคนเดียว**
ใช้ subagent แบบ read-only สำหรับงาน noisy (logs, tests, docs) หรือ breadth-first research และใช้ **clean-context reviewer** ตรวจงานที่เขียนเสร็จ โดยคง write path ไว้ที่ agent เดียว ห้ามทำ parallel writers บนงานที่มี shared voice/สไตล์ [https://fdetimes.net/en/analysis/multi-agent-parallel-reads-single-writer] [https://balazscsorba.com/blog/multi-agent-systems-when-worth-it]

**ข้อ 3 — ตั้งเกณฑ์ผ่าน/ไม่ผ่านเป็นตัวเลข และมีด่านตรวจก่อน merge**
กำหนดล่วงหน้าว่า multi-agent จะ "ได้รับอนุมัติ" ก็ต่อเมื่อชนะ baseline ใน **task success rate, cost per successful task, p50/p95 latency, coordination overhead** และมี hard cap จำนวน worker/turn พร้อม verification step บนผลลัพธ์ที่ merge แล้ว (ถ้า single agent สำเร็จเกินราว 45% ให้ถือว่าเป็นสัญญาณให้หยุดและทดสอบซ้ำ ไม่ใช่เพิ่ม agent) [https://levystreet.com/engineering/multi-agent-systems-in-practice] [https://oakgen.ai/blog/single-agent-vs-multi-agent-when-to-split] [https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work]

---

## 6) แหล่งอ้างอิงท้ายรายงาน

1. https://balazscsorba.com/blog/multi-agent-systems-when-worth-it
2. https://exzy.ai/blogs/multi-agent-complexity-tax/
3. https://oakgen.ai/blog/single-agent-vs-multi-agent-when-to-split
4. https://lexiang-xiong.github.io/Awesome-Efficient-MAS/assets/Efficiency_LLM_MAS_Survey.pdf
5. https://ecer.eraa.at/archive/ecer-2026/papers/When_Do_Multi-Agent_LLM_Systems_Outperform_Single-Agent_Approaches_An_Empirical_Comparison_Across_Different_Task_Types.pdf
6. https://arxiv.org/html/2606.05670v2
7. https://claude.com/blog/building-multi-agent-systems-when-and-how-to-use-them
8. https://claude.com/resources/articles/building-multi-agent-systems-when-and-how-to-use-them
9. https://website.claude.com/blog/building-multi-agent-systems-when-and-how-to-use-them
10. https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work
11. https://www.designgurus.io/blog/single-agent-vs-multi-agent-systems
12. https://fdetimes.net/en/analysis/multi-agent-parallel-reads-single-writer
13. https://levystreet.com/engineering/multi-agent-systems-in-practice
14. https://malakavenu.com/articles/subagents-in-production
15. https://dev.to/shaheryaryousaf/multi-agent-systems-when-to-split-work-across-agents-and-when-not-to-5nk
16. https://politetechsoftware.com/insights/multi-agent-ai-systems/
17. https://www.anthropic.com/engineering/multi-agent-research-system