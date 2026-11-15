# รายงานวิจัย: ทำไม Multi-Agent จึงมักไม่คุ้มในงานเขียน และควรใช้เมื่อไหร่

> ขอบเขต: รายงานนี้เรียบเรียงจาก RAW WEB DIGEST ที่ให้มาเท่านั้น ตัวเลขทุกตัวคัดลอกตามแหล่งต้นทาง ไม่มีการคำนวณเพิ่ม หากหัวข้อใดไม่มีในแหล่งจะระบุว่า "ไม่พบข้อมูล"
> หมายเหตุโครงสร้าง: ตามคำสั่งสุดท้ายใช้ 6 หัวข้อ โดยหัวข้อ (4) รวม "ข้อจำกัด" ไว้ด้วย และหัวข้อ (5) คำแนะนำเชิงปฏิบัติ ทำหน้าที่ตอบเกณฑ์ตัดสินที่วัดได้

---

## (1) บทสรุปผู้บริหาร

งานเขียนเป็นงาน typu *write-heavy* ที่ทุกการกระทำมี "implicit decisions" (การตัดสินใจแฝง) ซึ่ง agent ตัวอื่นมองไม่เห็น จึงขนานงานได้ยากกว่างานอ่าน/ค้นหา/ตรวจทานมาก [https://balazscsorba.com/blog/multi-agent-systems-when-worth-it] หลักฐานเชิงประจักษ์พบว่า single-agent ชนะ multi-agent ในทุก task family ที่ทดสอบ ทั้งคะแนน ต้นทุน และเวลา [https://ecer.eraa.at/archive/ecer-2026/papers/When_Do_Multi-Agent_LLM_Systems_Outperform_Single-Agent_Approaches_An_Empirical_Comparison_Across_Different_Task_Types.pdf] ต้นทุนที่เพิ่มขึ้นชัดเจน: Anthropic ระบุว่า multi-agent ใช้ token มากกว่าประมาณ 3–10 เท่า และบางแหล่งอ้างถึงประมาณ 15 เท่าของ chat ปกติ [https://website.claude.com/blog/building-multi-agent-systems-when-and-how-to-use-them] [https://levystreet.com/engineering/multi-agent-systems-in-practice] อย่างไรก็ดี multi-agent ยังให้ผลตอบแทนชัดในงานที่ขนานได้จริง เช่น งานวิจัยค้นคว้า และการมีผู้ตรวจทานที่ไม่ได้เห็นสมมติฐานของผู้เขียน [https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work]

---

## (2) ข้อค้นพบสำคัญ (พร้อมตัวเลขและอ้างอิง)

**ข้อค้นพบที่ 1 — Single-agent ชนะ multi-agent แทบทุกงานที่ทดสอบ รวมถึงงานเว็บรีเสิร์ช**
ใน benchmark แบบ CLI ที่วัด 48 scored runs ครอบคลุม 6 task family (CSV bugfix, multi-file status update, data analysis, document QA, web research, email triage) single-agent ได้ mean review score **8.91/10** และ pass rate **ทั้งหมดที่ทดสอบ (24/24)** ขณะที่ multi-agent ได้ **7.90/10** และ **83.3% (20/24)** โดย multi-agent แพ้ใน *ทุก* task family และช่องว่างคุณภาพใหญ่งาน web research ที่ multi-agent มัก "drift" ไปทำ planning/review แทนการสรุปคำตอบ [https://ecer.eraa.at/archive/ecer-2026/papers/When_Do_Multi-Agent_LLM_Systems_Outperform_Single-Agent_Approaches_An_Empirical_Comparison_Across_Different_Task_Types.pdf]

**ข้อค้นพบที่ 2 — ต้นทุน token และ latency คือ " Complexity Tax" ที่ทำให้ไม่คุ้ม**
Anthropic ระบุว่าในงานสมมูลกัน multi-agent ใช้ token มากกว่าประมาณ **3–10 เท่า** ของ single-agent [https://website.claude.com/blog/building-multi-agent-systems-when-and-how-to-use-them] และมีอีกแหล่งอ้างถึง multi-agent research runs ใช้ราว **15 เท่า** ของ chat ปกติ [https://balazscsorba.com/blog/multi-agent-systems-when-worth-it] [https://levystreet.com/engineering/multi-agent-systems-in-practice] ใน benchmark ข้างต้น multi-agent มี mean estimated cost **1.9 cents** เทียบกับ **0.93 cents** และ mean latency **83.7 วินาที** เทียบกับ **41.7 วินาที** [https://ecer.eraa.at/archive/ecer-2026/papers/When_Do_Multi-Agent_LLM_Systems_Outperform_Single-Agent_Approaches_An_Empirical_Comparison_Across_Different_Task_Types.pdf]

**ข้อค้นพบที่ 3 — การขนานได้/ไม่ได้ คือเส้นแบ่งสำคัญ: งานลำดับลดคุณภาพ 39–70% แต่งานขนานได้กำไรสูง**
Google Research ทดสอบ **180 agent configurations** พบว่า on parallelizable tasks เช่น financial reasoning การประสานงานแบบ centralized coordination ช่วยเพิ่มประสิทธิภาพ **80.9%** เหนือ single agent (และมีตัวเลข +81% ใน Finance-Agent) แต่ในงานที่ต้องใช้ strict sequential reasoning เช่น PlanCraft ทุก multi-agent variant ที่ทดสอบ **ลด** ประสิทธิภาพลง **39–70%** [https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work] สอดคล้องกับหลัก read/write split: การอ่าน/search/วิเคราะห์/รีวิวขนานได้ดี เพราะตัดสินผลแต่ละชิ้นแยกกันได้ แต่การเขียนโค้ด แก้ shared state และการตัดสินใจเชิงดีไซน์ขนานไม่ได้ [https://balazscsorba.com/blog/multi-agent-systems-when-worth-it]

**ข้อค้นพบที่ 4 — Multi-agent ขยายความผิดพลาด (error amplification) และทำให้ debugging ยากขึ้น**
Google พบว่า independent multi-agent systems (ขนานกันโดยไม่สื่อสาร) ขยายความผิดพลาดสูงถึง **17.2x** ส่วนระบบ centralized (มี orchestrator) จำกัดการขยายได้ที่ **4.4x** โดย orchestrator ทำหน้าที่เป็น "validation bottleneck" [https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work] และแม้ในงานวิจัยที่ multi-agent ชนะ Anthropic ก็ต้องพึ่ง production tracing เต็มรูปแบบเพื่อวินิจฉัยความล้มเหลว [https://fdetimes.net/en/analysis/multi-agent-parallel-reads-single-writer]

**ข้อค้นพบที่ 5 — ข้อยกเว้น: งานค้นคว้ากว้างและงานที่มี independent reviewer คือจุดที่ multi-agent คุ้ม**
Anthropic รายงานว่า multi-agent research system (orchestrator Claude Opus 4 + workers Claude Sonnet 4) ได้คะแนนสูงกว่า single Claude Opus 4 agent **90.2%** บน internal research evaluation [https://www.designgurus.io/blog/single-agent-vs-multi-agent-systems] และใน arXiv study EvoAgent ทำ pooled accuracy ได้ **79.70%** เทียบกับ Core **76.65%** และชนะทั้งสามรอบที่รัน ขณะที่อีก 5 MAS configuration ตามหลังอยู่ **1.71–8.76 percentage points** [https://arxiv.org/html/2606.05670v2]

---

## (3) ตัวเลข/ราคาที่พบ (คัดลอกตามแหล่ง ห้ามคำนวณเอง)

| ตัวเลขตามแหล่ง | ความหมาย | แหล่ง |
|---|---|---|
| 8.91/10, ทั้งหมดที่ทดสอบ (24/24) | mean review score + pass rate ของ single-agent | https://ecer.eraa.at/archive/ecer-2026/papers/When_Do_Multi-Agent_LLM_Systems_Outperform_Single-Agent_Approaches_An_Empirical_Comparison_Across_Different_Task_Types.pdf |
| 7.90/10, 83.3% (20/24) | mean review score + pass rate ของ multi-agent | (แหล่งเดียวกับข้างต้น) |
| 48 scored runs / 6 task families | ขนาดชุดทดสอบที่ให้คะแนนด้วยมือ | (แหล่งเดียวกับข้างต้น) |
| 0.93 cents | mean estimated cost ของ single-agent | (แหล่งเดียวกับข้างต้น) |
| 1.9 cents | mean estimated cost ของ multi-agent | (แหล่งเดียวกับข้างต้น) |
| 41.7 วินาที | mean latency ของ single-agent | (แหล่งเดียวกับข้างต้น) |
| 83.7 วินาที | mean latency ของ multi-agent | (แหล่งเดียวกับข้างต้น) |
| 3–10x | token ที่ multi-agent ใช้มากกว่า single-agent | https://website.claude.com/blog/building-multi-agent-systems-when-and-how-to-use-them |
| ~15 เท่าของ chat | token ของ multi-agent research runs | https://balazscsorba.com/blog/multi-agent-systems-when-worth-it / https://levystreet.com/engineering/multi-agent-systems-in-practice |
| ~4 เท่าของ chat | token ของ agent เดี่ยว | https://levystreet.com/engineering/multi-agent-systems-in-practice |
| 80% | สัดส่วน performance variance ที่อธิบายได้ด้วย token usage ในการประเมิน browsing หนึ่งครั้ง | https://levystreet.com/engineering/multi-agent-systems-in-practice |
| 2–4 เท่า | token cost ของ multi-agent เทียบ single agent (ตามตารางเปรียบเทียบ) | https://www.designgurus.io/blog/single-agent-vs-multi-agent-systems |
| 180 / 87% | จำนวน agent configurations ที่ทดสอบ / สัดส่วน unseen tasks ที่ predictive model เลือก architecture ถูก | https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work |
| 80.9% (+81%) | ผลของ centralized coordination บน parallelizable tasks | (แหล่งเดียวกับข้างต้น) |
| 39–70% | ผลลดลงของ multi-agent บน sequential tasks (PlanCraft) | (แหล่งเดียวกับข้างต้น) |
| 17.2x / 4.4x | error amplification ของ independent MAS / centralized | (แหล่งเดียวกับข้างต้น) |
| 90.2% | คะแนน multi-agent research สูงกว่า single agent บน internal eval | https://www.designgurus.io/blog/single-agent-vs-multi-agent-systems |
| 79.70% / 76.65% | pooled accuracy ของ EvoAgent / Core | https://arxiv.org/html/2606.05670v2 |
| 1.71–8.76 pp | ระยะที่อีก 5 MAS ตามหลัง Core | https://arxiv.org/html/2606.05670v2 |
| +9.67 / −1.96 / 1.39x | LLM-Debate: กำไรบน HumanEval / ขาด pooled / token เท่า Core | https://arxiv.org/html/2606.05670v2 |
| +22.25 / 4.34x | ChatEval: กำไรบน IFEval / token เท่า Core | https://arxiv.org/html/2606.05670v2 |
| 3,302 instances / 3 runs / 10 benchmarks / 6 MAS configs | ขนาดการทดลอง BenchAgent | https://arxiv.org/html/2606.05670v2 |
| ~20 tasks | จำนวนงานจริงที่แนะนำให้ทดสอบก่อนเพิ่ม agent | https://oakgen.ai/blog/single-agent-vs-multi-agent-when-to-split |
| ~45% | success rate ของ single agent ที่เกินกว่านี้แล้ว  gains มักหายไป (Oakgen สรุปจาก Google และ MIT) | https://oakgen.ai/blog/single-agent-vs-multi-agent-when-to-split |
| 8 calls / 3–4 calls | งานที่ single agent จบใน 8 calls ไม่คุ้มแยก เพราะ orchestrator เองกิน 3–4 calls | https://www.designgurus.io/blog/single-agent-vs-multi-agent-systems |

> หมายเหตุ: ตัวเลขที่เป็น "ราคา" (cents) มีเฉพาะใน benchmark เดียวข้างต้น นอกนั้น **ไม่พบข้อมูล**ราคาต่อ token/ต่อ API call ใน digest นี้

---

## (4) ข้อมูลที่ยังไม่ยืนยัน ข้อขัดแย้ง และข้อจำกัด

**ข้อขัดแย้งที่ 1 — ตัวคูณต้นทุน token ไม่ตรงกัน:** แหล่งหนึ่งระบุ **2–4 เท่า** [designgurus] อีกแหล่งระบุ **3–10 เท่า** [website.claude.com] และอีกกลุ่มระบุ **~15 เท่าของ chat** [balazscsorba, levystreet] ยังไม่สามารถสรุปเป็นตัวเลขเดียวได้ใน digest นี้

**ข้อขัดแย้งที่ 2 — ผลของ multi-agent ต่อคุณภาพ:** งานของ Anthropic รายงานกำไรชัด (+90.2% บน internal research eval) [designgurus] และ EvoAgent ชนะ Core (79.70% vs 76.65%) [arxiv] แต่ benchmark อีกชิ้นพบ single-agent ชนะ **ทุก** task family [ecer.eraa.at] — ข้อสรุปจึงขึ้นกับชนิดงานและ implementation ไม่ใช่คุณสมบัติของ "จำนวน agent"

**ข้อจำกัดของหลักฐาน:**
- benchmark ของ ecer.eraa.at ระบุเองว่า "results are tied to one fixed multi-agent pipeline, one router policy, and a limited benchmark subset" และการให้คะแนนทำด้วยมือซึ่งมีความเป็นอัตวิสัย [ecer.eraa.at]
- arXiv study ระบุว่ารูปแบบผลต่างกันตาม backend: ทุก MAS ตามหลัง Core ใน Qwen3-32B บน GAIA แต่หลายตัวชนะ Core เมื่อใช้ GPT-4.1 [arxiv]
- Anthropic เตือนว่างานที่ agent ทุกตัวต้องแชร์ context เดียวกัน หรือพึ่งพากันหนัก (รวมถึง coding ส่วนใหญ่) ยังไม่เหมาะกับ multi-agent [website.claude.com]
- ตัวเลข **~45%** ใน Oakgen เป็น "judgment call" ของผู้เขียนที่สรุปจาก Google และ MIT โดยระบุชัดว่า "it is a prompt to test, not a law" และ digest ไม่ได้ให้รายละเอียดวิธีการศึกษาเดิม [oakgen.ai]
- ตารางตัวเลขในหัวข้อ (3) บางรายการมาจากผู้เขียนบล็อกที่สังเคราะห์เอง (เช่น Oakgen ระบุชัดว่า "It is my synthesis, not a published standard") จึงควรถือเป็นความเห็นผู้เชี่ยวชาญ ไม่ใช่ผลทดลองซ้ำได้
- **ไม่พบข้อมูล** ใน digest เกี่ยวกับราคา API ต่อ token, ค่าใช้จ่ายเป็นบาท, และเกณฑ์วัดคุณภาพงานเขียนเชิงวรรณกรรม/ครีเอทีฟโดยเฉพาะ

---

## (5) คำแนะนำเชิงปฏิบัติ 3 ข้อ (พร้อมเกณฑ์ตัดสินที่วัดได้)

**ข้อ 1 — เริ่มที่ single agent + harness ที่ดี และทำ baseline ก่อนเสมอ**
สร้าง single-agent baseline ด้วย tools และ token budget ที่ยุติธรรม แล้ววัดบนงานจริง **~20 งาน** ตามที่ Anthropic แนะนำ ถ้า single agent ทำสำเร็จเกิน **~45%** อย่างสม่ำเสมอ ให้ถือว่านั่นคือสัญญาณให้ทดสอบซ้ำ ไม่ใช่เหตุผลเพิ่ม agent [https://oakgen.ai/blog/single-agent-vs-multi-agent-when-to-split] [https://balazscsorba.com/blog/multi-agent-systems-when-worth-it]

**ข้อ 2 — ใช้ multi-agent เฉพาะ "การอ่าน" และคงการเขียนไว้ที่ agent เดียว (single writer)**
แยกงานเป็น read-heavy vs write-heavy: ให้ subagent ขนานเฉพาะ search/review/สรุป แล้วให้มีผู้เขียนคนเดียวในทุกกรณี [https://balazscsorba.com/blog/multi-agent-systems-when-worth-it] [https://fdetimes.net/en/analysis/multi-agent-parallel-reads-single-writer] เกณฑ์ผ่าน 2 ประตูของ Oakgen: (ก) ทดลอง single agent บน ~20 งานจริงแล้ว "fell short" ด้านคุณภาพ/context/เวลา และ (ข) งานนั้นมีมูลค่าสูงพอที่จะจ่าย token ที่เพิ่มขึ้นหลายเท่า พร้อมห้ามมี stop sign เช่น ชิ้นงานแชร์การตัดสินใจเรื่องสไตล์/โทน หรือเป็นห่วงโซ่ที่ขั้นถัดไปต้องใช้ผลของขั้นก่อน [https://oakgen.ai/blog/single-agent-vs-multi-agent-when-to-split]

**ข้อ 3 — วัด 5 ตัวชี้วัดนี้ก่อน-หลัง และกำหนดเพดานตายตัว**
วัด (1) task success rate ตามเกณฑ์ที่เขียนไว้ (2) rubric score เฉลี่ยหลายรอบ (3) **cost per successful task** (4) latency p50/p95 (5) coordination overhead เป็นสัดส่วนของ token ทั้งหมด [https://levystreet.com/engineering/multi-agent-systems-in-practice] กำหนด hard cap จำนวน worker และจำนวน turn ใน prompt ของ lead agent พร้อมขั้นตอน verification บนผลลัพธ์ที่ merge แล้ว และระบุให้ชัดว่าใครมีสิทธิ์พูดว่า "done" [https://balazscsorba.com/blog/multi-agent-systems-when-worth-it] หากวัดไม่ได้ว่าตัวไหนได้เปรียบในเงื่อนไขที่ระบุ ให้คงแบบ single agent ไว้ก่อน

---

## (6) แหล่งอ้างอิงท้ายรายงาน

1. Sorba, B. — *Multi-agent systems: when they beat one agent, and when they do not* — https://balazscsorba.com/blog/multi-agent-systems-when-worth-it
2. Anthropic (Claude) — *When to use multi-agent systems (and when not to)* — https://website.claude.com/blog/building-multi-agent-systems-when-and-how-to-use-them
3. Anthropic (Claude) — *When to use multi-agent systems (and when not to)* (หน้าหลักของบทความเดียวกัน) — https://claude.com/resources/articles/building-multi-agent-systems-when-and-how-to-use-them
4. Google Research — *Towards a science of scaling agent systems: When and why agent systems work* — https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work
5. *When Do Multi-Agent LLM Systems Outperform Single-Agent Approaches? An Empirical Comparison Across Different Task Types* (ECER 2026) — https://ecer.eraa.at/archive/ecer-2026/papers/When_Do_Multi-Agent_LLM_Systems_Outperform_Single-Agent_Approaches_An_Empirical_Comparison_Across_Different_Task_Types.pdf
6. *Do More Agents Help? Evaluating Accuracy and Cost in LLM Multi-Agent Workflows* (arXiv) — https://arxiv.org/html/2606.05670v2
7. Oakgen.ai — *Single Agent vs Multi-Agent: When to Split (Checklist)* — https://oakgen.ai/blog/single-agent-vs-multi-agent-when-to-split
8. Levy Street — *Multi-Agent Systems in Practice: When They Pay Off* — https://levystreet.com/engineering/multi-agent-systems-in-practice
9. FDE Times — *Multi-agent systems: parallel reads, one writer* — https://fdetimes.net/en/analysis/multi-agent-parallel-reads-single-writer
10. DesignGurus — *Single-Agent vs Multi-Agent Systems: When Splitting the Work Is Worth It* — https://www.designgurus.io/blog/single-agent-vs-multi-agent-systems
11. Exzy AI — *Multi-Agent จำเป็นจริงไหม? เมื่อความฉลาดเพิ่มขึ้นพร้อม Complexity Tax* — https://exzy.ai/blogs/multi-agent-complexity-tax/
12. Xiong, L. et al. — *Efficiency in LLM Multi-Agent Systems: A Survey* — https://lexiang-xiong.github.io/Awesome-Efficient-MAS/assets/Efficiency_LLM_MAS_Survey.pdf

> หมายเหตุความน่าเชื่อถือ: ลำดับ 1, 7, 8, 9, 10 เป็นบทความ/blog ที่สังเคราะห์เอง ควรใช้เป็นกรอบคิดมากกว่าหลักฐานเชิงประจักษ์ ส่วนลำดับ 4, 5, 6, 12 เป็นงานทดลอง/วิชาการที่อ้างอิงตัวเลขได้หนักกว่า