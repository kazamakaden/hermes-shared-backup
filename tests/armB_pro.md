# รายงาน: ทำไม multi-agent ถึงมักไม่คุ้มในงานเขียน และควรใช้เมื่อใด

## 1) บทสรุปผู้บริหาร
Multi-agent ไม่ใช่การอัปเกรดที่ประหยัดได้เสมอไป โดยเฉพาะงานเขียน/งานที่ต้องแก้ไข state ร่วมกัน หลักฐานจากแหล่งที่รวบรวมชี้ว่า single-agent ที่มี tools/context/harness ดี มักทำคะแนนสูงกว่า ราคาต่ำกว่า และเร็วกว่า multi-agent  
ควรใช้ multi-agent เมื่อมีข้อจำกัดจริงที่วัดได้ เช่น context ล้น, งานอ่าน/ค้นคว้าอิสระขนานกันได้, หรือต้องการผู้ตรวจทานแยกบริบท  
เกณฑ์ตัดสินที่วัดได้คือ เทียบกับ single-agent baseline บนชุดงานจริง โดยวัด task success, cost per successful task, latency, token usage และ error propagation

## 2) ข้อค้นพบสำคัญ 4 ข้อ พร้อมตัวเลข

1. **งานเขียน/งานที่ต้องแชร์ state มักไม่คุ้มกับ multi-agent**  
   งาน benchmark 48 scored runs พบ single-agent ได้ mean review score 8.91/10 และ pass rate ทั้งหมดที่ทดสอบ (24/24) ขณะที่ multi-agent ได้ 7.90/10 และ pass rate 83.3% (20/24) พร้อม latency 41.7 vs 83.7 วินาที [https://ecer.eraa.at/archive/ecer-2026/papers/When_Do_Multi-Agent_LLM_Systems_Outperform_Single-Agent_Approaches_An_Empirical_Comparison_Across_Different_Task_Types.pdf]

2. **งานอ่าน/วิจัยคู่ขนานมี upside ชัด แต่ใช้ token สูงมาก**  
   Anthropic รายงานว่า multi-agent research system ทำคะแนนสูงกว่า single Claude Opus 4 ถึง 90.2% และ Google พบ centralized coordination บนงาน parallelizable เช่นการเงิน ช่วยเพิ่ม performance 80.9% แต่ multi-agent research ใช้ token ราว 15 เท่าของการแชท [https://www.designgurus.io/blog/single-agent-vs-multi-agent-systems] [https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work] [https://levystreet.com/engineering/multi-agent-systems-in-practice]

3. **งาน sequential ถูกลงโทษหนัก และ error amplification สูง**  
   Google พบว่างาน sequential อย่าง PlanCraft ลดลง -70% และ multi-agent variants บน sequential tasks ทุกแบบลดลง 39-70% ขณะที่ independent multi-agent systems ขยายความผิดพลาด 17.2x เทียบกับ centralized systems ที่ 4.4x [https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work]

4. **Multi-agent เพิ่มต้นทุน token/cost/latency โดยไม่ยืนยันได้ในเงื่อนไขที่ทดสอบคุณภาพ**  
   Claude ระบุ multi-agent implementations ใช้ token มากกว่า single-agent 3-10x สำหรับงานเทียบเท่า และ BenchAgent พบ EvoAgent 79.70% vs Core 76.65% แต่ ChatEval ใช้ token 4.34 เท่า และ LLM-Debate ใช้ 1.39 เท่า โดย MAS อีก 5 แบบตามหลัง Core 1.71–8.76 percentage points [https://website.claude.com/blog/building-multi-agent-systems-when-and-how-to-use-them] [https://arxiv.org/html/2606.05670v2]

## 3) ตัวเลข/ราคาที่พบ คัดลอกตามแหล่ง ห้ามคำนวณเอง

- **ECER benchmark:**  
  - Single-agent: mean review score 8.91/10, ทั้งหมดที่ทดสอบ pass rate (24/24)  
  - Multi-agent: mean review score 7.90/10, 83.3% pass rate (20/24)  
  - Mean estimated cost: single-agent 0.93 cents, multi-agent 1.9 cents  
  - Mean latency: single-agent 41.7 seconds, multi-agent 83.7 seconds  
  [https://ecer.eraa.at/archive/ecer-2026/papers/When_Do_Multi-Agent_LLM_Systems_Outperform_Single-Agent_Approaches_An_Empirical_Comparison_Across_Different_Task_Types.pdf]

- **Claude/Anthropic:**  
  - “multi-agent implementations typically use 3-10x more tokens than single-agent approaches for equivalent tasks”  
  [https://website.claude.com/blog/building-multi-agent-systems-when-and-how-to-use-them]

- **Levy Street / FDE Times:**  
  - “Anthropic reported multi-agent research runs use about 15 times the tokens of a chat”  
  - “agents use about 4 times the tokens of a chat and multi-agent systems about 15 times”  
  - “token usage alone explained 80% of performance variance in one browsing evaluation”  
  [https://levystreet.com/engineering/multi-agent-systems-in-practice] [https://fdetimes.net/en/analysis/multi-agent-parallel-reads-single-writer]

- **DesignGurus:**  
  - “Anthropic reported that its multi-agent research system… scored 90.2 percent higher than a single Claude Opus 4 agent”  
  - “Token cost | Lowest | About 2 to 4 times a single agent”  
  [https://www.designgurus.io/blog/single-agent-vs-multi-agent-systems]

- **Google Research:**  
  - “centralized coordination improved performance by 80.9% over a single agent”  
  - “every multi-agent variant we tested degraded performance by 39-70%”  
  - “independent multi-agent systems… amplified errors by 17.2x”  
  - “Centralized systems… contained this amplification to just 4.4x”  
  - “Finance-Agent (+81%) while degrading performance on sequential tasks like PlanCraft (-70%)”  
  [https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work]

- **BenchAgent/arXiv:**  
  - “EvoAgent reaches 79.70% mean pooled accuracy versus 76.65% for Core”  
  - “other five MAS trail by 1.71–8.76 percentage points”  
  - “LLM-Debate gains 9.67 points on HumanEval but loses 1.96 points in pooled accuracy while consuming 1.39 times the tokens of Core”  
  - “ChatEval gains 22.25 points on IFEval but trails Core in pooled accuracy with 4.34 times its token consumption”  
  [https://arxiv.org/html/2606.05670v2]

- หมายเหตุ: ไม่พบข้อมูลราคาเป็นสกุลเงินบาท/ดอลลาร์ต่อ request หรือค่าบริการจริงจากแหล่ง มีเฉพาะ estimated cost เชิงเปรียบเทียบเป็น “cents” และตัวเลข token multiplier ตามรายการข้างต้น

## 4) ข้อมูลที่ยังไม่ยืนยัน หรือข้อขัดแย้ง

- หลายแหล่งเป็นบทความ/checklist เชิงวิศวกรรมหรือบล็อก ไม่ใช่มาตรฐาน peer-reviewed; บาง thresholds เป็น “judgment calls” ตามที่ Oakgen.ai ระบุเอง [https://oakgen.ai/blog/single-agent-vs-multi-agent-when-to-split]
- ข้อขัดแย้งสำคัญ: Anthropic/DesignGurus รายงาน multi-agent research ได้คะแนนสูงกว่า single ถึง 90.2% แต่ ECER benchmark พบ multi-agent ด้อยกว่า single-agent ทุก task family รวม web research แสดงว่าผลลัพธ์ขึ้นกับ pipeline/benchmark/โมเดลมาก
- ข้อจำกัดของ ECER: ผูกกับ one fixed multi-agent pipeline, one router policy, limited benchmark subset และใช้ manual scoring ซึ่งมีความ subjective โดยเฉพาะงาน open-ended เช่น web research [https://ecer.eraa.at/archive/ecer-2026/papers/When_Do_Multi-Agent_LLM_Systems_Outperform_Single-Agent_Approaches_An_Empirical_Comparison_Across_Different_Task_Types.pdf]
- BenchAgent ระบุผลต่างตาม backend เช่น “all evaluated MAS trail Core in the Qwen3-32B GAIA run, while several exceed it with GPT-4.1” [https://arxiv.org/html/2606.05670v2]
- ตัวเลข token overhead มีช่วงต่างกันมาก เช่น 2-4x, 3-10x, 15x มาจากแหล่งและวิธีการวัดต่างกัน จึงไม่ควรนำมารวมหรือเทียบกันโดยตรง

## 5) คำแนะนำเชิงปฏิบัติ 3 ข้อ

1. **เริ่มจาก single-agent + tools/context/harness ที่ดีเสมอ** แล้ววัด baseline บนราว 20 งานจริงก่อน เพิ่ม agent ต่อเมื่อพบ bottleneck ที่วัดได้ เช่น context ใหญ่เกิน, งานแบ่งขนานได้ชัด, หรือ latency ลดลงจาก parallel work  
2. **ใช้ multi-agent เฉพาะงาน read-heavy/อิสระต่อกัน หรือใช้ clean-context reviewer** ส่วนงานเขียน/แก้ไข shared state ควรใช้ “parallel reads, one writer” หรือให้ผู้เขียนหลักเป็น linear เพียงรายเดียว เพื่อรักษา voice และลด implicit decisions ที่ขัดแย้ง  
3. **ตั้ง contract/ metrics/ traces ตั้งแต่แรก** เปรียบเทียบ task success, cost per successful task, latency, token usage และ error propagation กับ single-agent baseline พร้อม cap จำนวน workers/turns และต้องมี verification point ก่อนบอก “done”

## 6) แหล่งอ้างอิง

- https://ecer.eraa.at/archive/ecer-2026/papers/When_Do_Multi-Agent_LLM_Systems_Outperform_Single-Agent_Approaches_An_Empirical_Comparison_Across_Different_Task_Types.pdf  
- https://arxiv.org/html/2606.05670v2  
- https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work  
- https://website.claude.com/blog/building-multi-agent-systems-when-and-how-to-use-them  
- https://claude.com/resources/articles/building-multi-agent-systems-when-and-how-to-use-them  
- https://www.designgurus.io/blog/single-agent-vs-multi-agent-systems  
- https://levystreet.com/engineering/multi-agent-systems-in-practice  
- https://fdetimes.net/en/analysis/multi-agent-parallel-reads-single-writer  
- https://oakgen.ai/blog/single-agent-vs-multi-agent-when-to-split  
- https://balazscsorba.com/blog/multi-agent-systems-when-worth-it  
- https://exzy.ai/blogs/multi-agent-complexity-tax/  
- https://www.anthropic.com/engineering/multi-agent-research-system