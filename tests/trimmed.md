นี่คือรายงานภาษาไทยที่สรุปจากข้อมูลใน RAW WEB DIGEST ตามโครงสร้าง 5 ส่วนที่กำหนดครับ

---

### (1) สรุป 3 บรรทัด
multi-agent มักไม่คุ้มในงานเขียนเพราะมี overhead สูงและทำให้ประสิทธิภาพลดลง โดยงานแบบsequential (ทำตามลำดับ) พบว่าประสิทธิภาพลดลง 39% ถึง 70% เมื่อเทียบกับ single-agent [balazscsorba.com] สำหรับเกณฑ์ตัดสินที่วัดได้ ควรเริ่มจาก single-agent ก่อน และจะเพิ่ม multi-agent เฉพาะเมื่อมีหลักฐานวัดผลได้ชัดเจนว่าจำเป็นต้องใช้ความเชี่ยวชาญเฉพาะทาง (specialization), การแบ่งงานย่อย (decomposition), หรือการตรวจสอบกันเอง (adversarial checking) เท่านั้น [ecer.eraa.at]

### (2) ข้อค้นพบ 4 ข้อพร้อมตัวเลข
*   **ประสิทธิภาพและความคุ้มค่าที่ต่ำกว่า:** ในการทดสอบ 48 scored runs (6 task families) single-agent ให้คะแนนเฉลี่ย 8.91/10 (pass 100%) ในขณะที่ multi-agent ได้ 7.90/10 (pass 83.3%) โดยที่ multi-agent มีต้นทุนเฉลี่ย 1.9 cents/run แพงกว่า single-agent ที่ 0.93 cents/run และใช้เวลา (latency) 83.7 วินาที นานกว่า 41.7 วินาที [ecer.eraa.at]
*   **งานsequential แย่ลงอย่างมีนัยสำคัญ:** sequential tasks ใน multi-agent variants มีประสิทธิภาพลดลง 39% ถึง 70% [balazscsorba.com]
*   **รูปแบบ multi-agent บางแบบให้ผลตอบแทนดีกว่าแต่มีเงื่อนไข:** แม้ EvoAgent (multi-agent) จะให้ความแม่นยำ 79.70% สูงกว่า single-agent (Core) ที่ 76.65% แต่ MAS อีก 5 รูปแบบที่เหลือกลับตามหลังอยู่ 1.71–8.76 percentage points [arxiv.org]
*   **ต้นทุนโทเค็นที่สูงขึ้น:** แม้บาง workflow จะให้คะแนนดีขึ้นในบาง benchmark แต่ LLM-Debate ใช้โทเค็น 1.39 เท่าของ Core และ ChatEval ใช้โทเค็น 4.34 เท่าของ Core [arxiv.org]

### (3) ตัวเลข/ราคาที่พบ (คัดลอกตามแหล่ง)
*   คะแนนเฉลี่ย single-agent: 8.91/10, pass rate 100% (24/24) [ecer.eraa.at]
*   คะแนนเฉลี่ย multi-agent: 7.90/10, pass rate 83.3% (20/24) [ecer.eraa.at]
*   ต้นทุนเฉลี่ยต่อ run: single-agent 0.93 cents vs multi-agent 1.9 cents [ecer.eraa.at]
*   Latency เฉลี่ย: single-agent 41.7 วินาที vs multi-agent 83.7 วินาที [ecer.eraa.at]
*   ประสิทธิภาพ sequential tasks ที่ลดลงใน multi-agent: 39% ถึง 70% [balazscsorba.com]
*   การใช้โทเค็น: LLM-Debate 1.39 เท่า, ChatEval 4.34 เท่า (ของ Core) [arxiv.org]
*   ความแม่นยำ pooled: EvoAgent 79.70% vs Core 76.65% [arxiv.org]
*   ผลต่างของ MAS ที่ตามหลัง Core: 1.71–8.76 percentage points [arxiv.org]
*   จำนวนชุดทดสอบ: 3,302 instances per configuration per run, 3 runs [arxiv.org]
*   จำนวน benchmark: 10 benchmarks (reasoning, coding, tool-use) [arxiv.org]
*   จำนวน scored runs: 48 runs (6 task families) [ecer.eraa.at]
*   จำนวนตัวอย่างที่ให้คะแนน: 24/24 (single) vs 20/24 (multi) [ecer.eraa.at]
*   ราคาเป็นสกุลดอลลาร์: ไม่พบข้อมูล

### (4) ข้อจำกัด
*   **ข้อจำกัดของงานวิจัย:** ผลลัพธ์บางส่วนมาจากการศึกษา multi-agent pipeline แบบตายตัวเพียงแบบเดียว (one fixed multi-agent pipeline), นโยบาย router แบบเดียว และชุด benchmark ที่จำกัด (limited benchmark subset) จึงไม่ควรนำไปเหมารวมว่าเป็นอันดับของระบบทั้งหมด [ecer.eraa.at]
*   **ความเป็นอัตวิสัยในการให้คะแนน:** คุณภาพของงานบางส่วนประเมินจากการให้คะแนนด้วยมือ (manual scoring) ซึ่งอาจมีอคติของผู้ประเมิน โดยเฉพาะงานแบบ open-ended อย่าง web research และ workflow-style responses [ecer.eraa.at]
*   **เกณฑ์ตัดสินบางส่วนไม่ใช่มาตรฐานกลาง:** เกณฑ์ตัดสินบางอย่าง (เช่น ใน oakgen.ai) เป็นการสังเคราะห์และใช้ดุลยพินิจของผู้เขียน (judgment calls) ไม่ใช่มาตรฐานที่เผยแพร่ทั่วไป [oakgen.ai]
*   **ข้อจำกัดด้านบริบท:** งานวิจัยบางชิ้นระบุว่าผลลัพธ์ไม่ได้ยืนยันถึง universal single-agent dominance หรือการจับคู่ทรัพยากรจริงทุกกรณี [lexiang-xiong.github.io]

### (5) แหล่งอ้างอิง URL
1.  https://ecer.eraa.at/archive/ecer-2026/papers/When_Do_Multi-Agent_LLM_Systems_Outperform_Single-Agent_Approaches_An_Empirical_Comparison_Across_Different_Task_Types.pdf
2.  https://balazscsorba.com/blog/multi-agent-systems-when-worth-it
3.  https://arxiv.org/html/2606.05670v2
4.  https://oakgen.ai/blog/single-agent-vs-multi-agent-when-to-split
5.  https://exzy.ai/blogs/multi-agent-complexity-tax/
6.  https://lexiang-xiong.github.io/Awesome-Efficient-MAS/assets/Efficiency_LLM_MAS_Survey.pdf