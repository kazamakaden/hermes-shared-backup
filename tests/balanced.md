# รายงาน: ทำไม Multi-Agent จึงมักไม่คุ้มในงานเขียน และควรใช้เมื่อใด

## 1) บทสรุปผู้บริหาร

หลักฐานจากหลายแหล่งชี้ตรงกันว่า multi-agent ให้ประโยชน์ชัดในงานที่ "อ่าน" เป็นหลัก (ค้นคว้า ตรวจสอบ สรุป) เพราะแยกส่วนขนานได้และแต่ละผลตัดสินได้อิสระ แต่กลับไม่คุ้มในงาน "เขียน" (เขียนโค้ด แก้ไฟล์ที่ใช้ร่วมกัน งานที่ต้องตัดสินใจเรื่องสไตล์/โครงสร้าง) เพราะทุกการกระทำมีการตัดสินใจแฝงที่ agent อื่นมองไม่เห็น ทำให้เกิดความขัดแย้งและ error สะสม ต้นทุนโทเคนเพิ่มขึ้นหลายเท่าโดยไม่ได้คุณภาพดีขึ้น ในการทดลองแบบควบคุม single-agent ยังชนะ multi-agent แทบทุกตระกูลงาน ดังนั้นควรเริ่มจาก single agent ที่มี tool และ harness ดีก่อน แล้วเพิ่ม subagent เฉพาะจุดเมื่อมีตัวเลขวัดได้รองรับเท่านั้น

## 2) ข้อค้นพบสำคัญ

- **การแบ่งงานแบบ "อ่านขนานได้ / เขียนต้อง thread เดียว"** — การอ่าน การค้นหา การวิเคราะห์ และการรีวิวขนานกันได้ดี เพราะตัดสินแต่ละผลได้อิสระ แต่การเขียนโค้ด การแก้ shared state และการตัดสินใจเชิงออกแบบทำขนานไม่ได้ เพราะทุก action มี implicit decision ที่ agent อื่นไม่เห็น [https://balazscsorba.com/blog/multi-agent-systems-when-worth-it] [https://fdetimes.net/en/analysis/multi-agent-parallel-reads-single-writer]
- **งานที่ steps พึ่งพากันตามลำดับ ถูกลงโทษหนัก** — Google รายงานว่า multi-agent variants ทำให้งาน sequential (เช่น PlanCraft) แย่ลง **39–70%** ขณะที่งาน parallelizable (Finance-Agent) ดีขึ้น **+81%** และ centralized coordination ดีขึ้น **80.9%** เทียบ single agent [https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work]
- **Error propagation คือความเสี่ยงหลัก** — ระบบ multi-agent แบบ independent (ขนานแบบไม่คุยกัน) ขยาย error ถึง **17.2x** ส่วนระบบ centralized (มี orchestrator) จำกัดไว้ที่ **4.4x** โดย orchestrator ทำหน้าที่เป็น "validation bottleneck" [https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work]
- **การทดลองแบบควบคุมพบว่า single-agent ชนะ** — ในการให้คะแนน 48 runs ครอบคลุม 6 ตระกูลงาน single-agent ได้ mean review score **8.91/10** pass rate **100% (24/24)** ขณะที่ multi-agent ได้ **7.90/10** pass rate **83.3% (20/24)** พร้อมต้นทุนและ latency ที่สูงกว่า [https://ecer.eraa.at/archive/ecer-2026/papers/When_Do_Multi-Agent_LLM_Systems_Outperform_Single-Agent_Approaches_An_Empirical_Comparison_Across_Different_Task_Types.pdf]
- **แม้แต่งานวิจัยซึ่งเป็นจุดแข็งของ multi-agent ก็ยังมีข้อยกเว้น** — EvoAgent ทำ pooled accuracy **79.70%** เทียบ Core **76.65%** แต่อีก 5 workflow ที่ทดสอบตามหลังอยู่ **1.71–8.76 percentage points** และ LLM-Debate แม้ชนะ HumanEval **+9.67** คะแนน แต่ pooled accuracy ลด **1.96** คะแนน โดยใช้โทเคน **1.39 เท่า** ของ Core [https://arxiv.org/html/2606.05670v2]

## 3) ตัวเลข/ราคาที่พบ (คัดลอกตามแหล่ง ไม่คำนวณเพิ่ม)

| ตัวเลข | ความหมาย | แหล่ง |
|---|---|---|
| 3–10x | โทเคนที่ multi-agent ใช้เทียบ single-agent "for equivalent tasks" | [https://claude.com/blog/building-multi-agent-systems-when-and-how-to-use-them] |
| ~15 เท่า | โทเคนของ multi-agent research runs เทียบ chat | [https://balazscsorba.com/blog/multi-agent-systems-when-worth-it] [https://levystreet.com/engineering/multi-agent-systems-in-practice] |
| ~4 เท่า | โทเคนของ agent (เดี่ยว) เทียบ chat | [https://levystreet.com/engineering/multi-agent-systems-in-practice] |
| 80% | สัดส่วน performance variance ที่อธิบายได้ด้วย token usage (ในการประเมิน browsing หนึ่งครั้ง) | [https://levystreet.com/engineering/multi-agent-systems-in-practice] |
| 90.2% | คะแนน multi-agent research (Opus 4 orchestrator + Sonnet 4 workers) สูงกว่า single Opus 4 agent บน internal research evaluation | [https://www.designgurus.io/blog/single-agent-vs-multi-agent-systems] |
| "about 2 to 4 times" | token cost ของ multi-agent เทียบ single agent (ตารางเปรียบเทียบ) | [https://www.designgurus.io/blog/single-agent-vs-multi-agent-systems] |
| 8 calls / 3–4 calls | ถ้า single agent จบใน 8 calls การแยกส่วนแทบไม่ประหยัดเวลา เพราะ orchestrator เองอาจเพิ่ม 3–4 calls | [https://www.designgurus.io/blog/single-agent-vs-multi-agent-systems] |
| 0.93 cents vs 1.9 cents | mean estimated cost ต่อ run: single-agent vs multi-agent | [https://ecer.eraa.at/archive/ecer-2026/papers/...] |
| 41.7 วินาที vs 83.7 วินาที | mean latency: single-agent vs multi-agent | [https://ecer.eraa.at/archive/ecer-2026/papers/...] |
| 48 runs / 6 task families | ขนาดชุดทดสอบที่ให้คะแนนด้วยมือ | [https://ecer.eraa.at/archive/ecer-2026/papers/...] |
| 39–70% | ระดับที่งาน sequential แย่ลงใน multi-agent variants | [https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work] |
| +81% / +80.9% | ผลตอบแทนบนงาน parallelizable (Finance-Agent / centralized coordination) | [https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work] |
| 17.2x / 4.4x | error amplification: independent MAS / centralized MAS | [https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work] |
| 180 configurations / 87% | จำนวน config ที่ประเมิน และความแม่นของ predictive model ในการเลือก architecture ที่เหมาะกับ unseen tasks | [https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work] |
| 3,302 instances | จำนวน instance ต่อ configuration ต่อ run ของ BenchAgent | [https://arxiv.org/html/2606.05670v2] |
| 79.70% vs 76.65% / 1.71–8.76 pp / 9.67 / 1.96 / 1.39x / 22.25 / 4.34x | ผล EvoAgent vs Core, ช่วงที่ workflow อื่นตามหลัง, LLM-Debate บน HumanEval, pooled ที่หายไป, สัดส่วนโทเคน, ChatEval บน IFEval, สัดส่วนโทเคนของ ChatEval | [https://arxiv.org/html/2606.05670v2] |
| ~20 tasks / ~45% | เกณฑ์จำนวนงานจริงขั้นต่ำก่อนประเมินซ้ำ และระดับ success rate ที่ "gains vanish above that level" (Google และ MIT) | [https://oakgen.ai/blog/single-agent-vs-multi-agent-when-to-split] |

**ราคาต่อโทเคน (unit price ของโมเดล), ต้นทุนเป็นดอลลาร์ต่อล้านโทเคน: ไม่พบข้อมูลใน digest**

## 4) ข้อมูลที่ยังไม่ยืนยัน หรือข้อขัดแย้ง

- **ตัวเลขโทเคนไม่ตรงกันระหว่างแหล่ง**: Anthropic ระบุ "3–10x" [claude.com/blog] ขณะที่แหล่งอื่นอ้าง Anthropic ว่า "~15 เท่าของ chat" และบางแหล่งระบุ agent เดี่ยว "~4 เท่าของ chat" [levystreet] — เป็นการวัดต่างฐาน (เทียบ chat vs เทียบ single-agent) ไม่สามารถใช้แทนกันได้
- **ผลของ multi-agent ขึ้นกับ backbone model**: งาน BenchAgent ระบุว่า MAS ที่ทดสอบทั้งหมดตามหลัง Core ใน Qwen3-32B GAIA run แต่หลายตัวแซงหน้า Core เมื่อใช้ GPT-4.1 [arxiv.org/html/2606.05670v2]
- **เกณฑ์ ~45% เป็น "prompt to test, not a law"**: ผู้เขียนเองระบุชัดว่าเป็น judgment call ไม่ใช่มาตรฐานที่เผยแพร่ [https://oakgen.ai/blog/single-agent-vs-multi-agent-when-to-split]
- **งานทดลอง ECER จำกัดขอบเขต**: ผู้เขียนระบุว่าเป็น "one fixed multi-agent pipeline, one router policy, and a limited benchmark subset" และการให้คะแนนด้วยมือมีความเป็นอัตวิสัย [ecer.eraa.at]
- **ข้อขัดแย้งเชิงตำแหน่งระหว่าง Anthropic กับ Cognition**: FDE Times ระบุว่าทั้งสองเผยแพร่ข้อสรุปตรงข้ามกันห่างกันหนึ่งวัน แต่เมื่ออ่านร่วมกันแล้วเส้นแบ่งจริงคือ "ใครได้รับอนุญาตให้เขียน" ไม่ใช่ "กี่ agent" [https://fdetimes.net/en/analysis/multi-agent-parallel-reads-single-writer]
- **เกณฑ์วัดที่ยังไม่มีตัวเลขใน digest**: เกณฑ์ "Coordination overhead = tokens ที่ใช้วางแผน/delegate/handoff เป็นสัดส่วนของทั้งหมด" ถูกเสนอเป็น metric แต่ **ไม่พบข้อมูล**ค่าตัวเลขเกณฑ์ผ่าน/ไม่ผ่าน

## 5) คำแนะนำเชิงปฏิบัติ 3 ข้อ

1. **สร้าง single-agent baseline ก่อน แล้ววัดด้วย eval ชุดเดียวกัน** — ใช้เครื่องมือ โมเดล และ token budget ที่เท่ากัน ประเมินราว 20 งานจริงก่อน (ตามคำแนะนำของ Anthropic ที่ digest อ้างถึง) แล้วเทียบ quality, tokens, latency และ failure rate ก่อนตัดสินใจเพิ่ม agent [https://balazscsorba.com/blog/multi-agent-systems-when-worth-it] [https://oakgen.ai/blog/single-agent-vs-multi-agent-when-to-split]
2. **แยกงานเป็น read-heavy กับ write-heavy และบังคับให้ write เป็น single-threaded** — ใช้ subagent แบบ read-only สำหรับงาน noisy (logs, tests, เอกสาร) และใช้ clean-context reviewer ตรวจผลลัพธ์ แต่ห้ามให้หลาย agent เขียนไฟล์หรือ state เดียวกันพร้อมกัน [https://balazscsorba.com/blog/multi-agent-systems-when-worth-it] [https://fdetimes.net/en/analysis/multi-agent-parallel-reads-single-writer]
3. **กำหนดเกณฑ์ตัดสินที่วัดได้ก่อนเพิ่ม agent ตัวที่สอง** — ผ่านทั้ง 2 gates (ทดลองแล้ว single agent ด้