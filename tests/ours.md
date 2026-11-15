### 1) สรุปผู้บริหาร
เมื่อควบคุมงบประมาณการประมวลผล (inference/token budget) ให้เท่ากัน หลักฐานส่วนใหญ่ในปี 2026 ชี้ว่า Single-Agent มีประสิทธิภาพทัดเทียมหรือดีกว่า Multi-Agent ในงานให้เหตุผลและงานต่อเนื่อง โดยมีค่าเฉลี่ยการเปลี่ยนแปลงความสำเร็จ across 6 benchmarks อยู่ที่ -0.3% และความแม่นยำเหนือกว่าเมื่อ Single-Agent เดิมทำได้เกิน 45%
อย่างไรก็ตาม Multi-Agent ชนะอย่างชัดเจนในงานที่แยกส่วนขนานกันได้ (เช่น งานวิเคราะห์การเงิน +80.8%) งานโหลดคลินิกแบบกลุ่มใหญ่ (65.3% เทียบกับ 16.6% ที่ 80 งาน) หรือการเทียบแบบ MoA/Debate ภายใต้ Pareto-optimal scaling (+1.3 ถึง +2.7 จุดเปอร์เซ็นต์เหนือ self-consistency)
ข้อได้เปรียบที่รายงานกันสูงมากในอดีต (เช่น +90.2%) มักเกิดจากการใช้โทเคนมากกว่าหลายเท่าตัว รวมถึงความคลาดเคลื่อนของการคุมงบประมาณผ่าน API

---

### 2) ข้อค้นพบสำคัญ
* **เมื่อคุมงบประมาณโทเคนเท่ากัน Single-Agent มักทัดเทียมหรือชนะ Multi-Agent:** งานศึกษาควบคุม 3 ชิ้นในปี 2026 ยืนยันทิศทางเดียวกัน โดย Tran และ Kiela พบว่า Single-Agent ชนะหรือทัดเทียมตั้งแต่ระดับ 500 thinking tokens ขึ้นไป (เฉลี่ยที่งบ 1,000 โทเคน ได้คะแนน 0.42 เทียบกับ 0.38 และใช้โทเคนน้อยกว่าที่ 800 เทียบกับ 889 บน Qwen3/FRAMES) ขณะที่ Fu et al. พบว่า Multi-Agent 5 จาก 6 ระบบตามหลัง Single-Agent อยู่ 2.56 ถึง 11.29 จุดคะแนนความแม่นยำภายใต้ต้นทุนที่สูงกว่า `[https://unity-horizon.com/blog/multi-agent-vs-single-agent]` `[https://arxiv.org/html/2604.02460]`
* **โครงสร้างงานและเพดานความสามารถ (45%) เป็นตัวชี้วัดหลัก:** การทดลองควบคุม 260 การตั้งค่า (Kim et al.) พบความต่างตั้งแต่ +80.8% ในงานวิเคราะห์การเงินที่แยกส่วนได้ ไปจนถึง -70.0% ในงานวางแผนตามลำดับ (ค่าเฉลี่ยรวม 6 benchmarks อยู่ที่ -0.3%) โดยเมื่อ Single-Agent ทำความแม่นยำได้สูงกว่าประมาณ 45% การเพิ่มเอเจนต์มักทำให้ผลลัพธ์ลดลง และเกณฑ์ความอิ่มตัวนี้ทำนายผลบน SWE-bench Verified และ Terminal-Bench ได้ถูกต้อง 94% `[https://www.nature.com/articles/s42256-026-01268-y]` `[https://rillor.com/insights/single-agent-vs-multi-agent-systems]`
* **ประสิทธิภาพเชิงต้นทุนและจำนวนรอบการทำงานของ Single-Agent สูงกว่าในงานทั่วไป:** ที่งบประมาณเหตุผลเฉลี่ย ~4,800 โทเคนต่อการทดสอบ Single-Agent สร้างความสำเร็จได้ 67.7 ครั้งต่อ 1,000 โทเคน เทียบกับ Multi-Agent ที่ 13.6–42.4 ครั้งต่อ 1,000 โทเคน และใช้เพียง 7.2 รอบ (turns) ต่อ 1 งาน เทียบกับ 26.1–44.3 รอบในระบบที่สื่อสารกัน `[https://rillor.com/insights/single-agent-vs-multi-agent-systems]` `[https://www.princetekki.com/blog/single-vs-multi-agent]`
* **ข้อยกเว้นที่ Multi-Agent ชนะขาดลอยคือ งานกลุ่มขนาดใหญ่ทางคลินิกและ MoA แบบ Pareto-optimal:** ในภาระงานคลินิก (batch size 5–80 งาน) ความแม่นยำของ Single-Agent ร่วงจาก 73.1% เหลือ 16.6% ที่ 80 งาน ขณะที่ Multi-Agent รักษาไว้ได้ที่ 90.6% ถึง 65.3% (p < 0.01) และใช้โทเคนน้อยกว่าถึง 65 เท่า ส่วนบน MMLU-Pro (โมเดล 70B) ที่งบเท่ากัน Mixture-of-Agents (71.4%) และ Debate (70.0%) ทำได้สูงกว่า self-consistency (68.7%) อยู่ +2.7 และ +1.3 จุดเปอร์เซ็นต์ `[https://www.nature.com/articles/s44401-026-00077-0]` `[https://aclanthology.org/2026.acl-srw.1.pdf]`

---

### 3) ตัวเลข/ราคาที่พบ (ระบุหน่วยให้ชัด)
* **ราคาที่เป็นตัวเงิน:** ไม่พบข้อมูลราคาค่าบริการที่เป็นตัวเงินในแหล่งข้อมูล (พบเฉพาะตัวเลขเชิงปริมาณด้านโทเคน รอบการทำงาน เวลา และคะแนนความแม่นยำ)
* **ตัวเลขอัตราส่วนการใช้โทเคน / การเรียกโมเดล:**
  * รายงานผู้พัฒนา (มิ.ย. 2025): Single-Agent ใช้ ~4 เท่า (4x) และ Multi-Agent ใช้ ~15 เท่า (15x) ของโทเคนแชทปกติ (และลดเวลาค้นคว้าลงได้สูงสุด 90% สำหรับคำถามซับซ้อน) `[https://rillor.com/insights/single-agent-vs-multi-agent-systems]` `[http://metavert.io/compare/single-agent-vs-multi-agent-systems]`
  * รายงานผู้พัฒนา (ม.ค. 2026): Multi-Agent ใช้โทเคน 3 ถึง 10 เท่า (3x–10x) ของ Single-Agent ในงานระดับเดียวกัน `[https://rillor.com/insights/single-agent-vs-multi-agent-systems]`
  * Gao et al. (พ.ค. 2025): Multi-Agent ใช้ input tokens 4 ถึง 220 เท่า (4x–220x) ของ Single-Agent `[https://rillor.com/insights/single-agent-vs-multi-agent-systems]`
  * การทดลองภาระงานคลินิก (มี.ค. 2026): Multi-Agent ใช้โทเคนน้อยกว่า Single-Agent สูงสุด 65 เท่า (65-fold fewer tokens) เมื่อประมวลผลแบบ batch 5–80 งาน `[https://www.nature.com/articles/s44401-026-00077-0]`
  * Li et al.: ผลจาก sampling-and-voting เกิดจากการใช้จำนวนครั้งการเรียก (calls) 40 เท่า (40x) `[https://www.princetekki.com/blog/single-vs-multi-agent]`
* **ตัวเลขประสิทธิภาพและงบประมาณประมวลผล:**
  * ความสำเร็จต่อ 1,000 โทเคน (งบเท่ากัน): Single-Agent 67.7 ครั้ง เทียบกับ Multi-Agent 13.6–42.4 ครั้ง `[https://rillor.com/insights/single-agent-vs-multi-agent-systems]`
  * จำนวนรอบการทำงาน (turns per task): Single-Agent 7.2 รอบ เทียบกับทีมสื่อสาร 26.1–44.3 รอบ `[https://www.princetekki.com/blog/single-vs-multi-agent]`
  * MMLU-Pro (โมเดล 70B): CoT พื้นฐาน 64.3%, self-consistency 68.7%, debate 70.0%, MoA 71.4% (เพิ่มขึ้น +7.1 จุดเปอร์เซ็นต์ที่งบประมวลผล 20x ของ CoT; งานยากขึ้น +9 จุดเปอร์เซ็นต์ที่งบ 15–20x) `[https://aclanthology.org/2026.acl-srw.1.pdf]`
  * ค่าสถิติโมเดลทำนายโครงสร้าง (Nature Machine Intelligence): R² = 0.373 (และ 0.413 เมื่อใช้ตัวชี้วัดอิงงาน), เลือกสถาปัตยกรรมที่ดีที่สุดได้ 87% ใน held-out configurations, P_robust = 0.030 `[https://www.nature.com/articles/s42256-026-01268-y]`

---

### 4) ข้อจำกัด ข้อมูลที่ยังไม่ยืนยัน หรือข้อขัดแย้งของข้อมูล
* **ข้อขัดแย้งระหว่างงานวิจัยเรื่องประสิทธิภาพภายใต้ "งบเท่ากัน":** งานฝั่ง ACL SRW 2026 (MMLU-Pro, BBH) ระบุว่า MoA และ Debate ประหยัดการประมวลผลและแม่นยำกว่า baseline แบบ single-agent (CoT/self-consistency) ภายใต้ compute budget ที่เท่ากัน ขณะที่งานฝั่ง Tran & Kiela, Fu et al., Xu et al. และ Kim et al. ระบุว่า Single-Agent ชนะหรือทัดเทียมเมื่อคุม thinking/reasoning tokens เท่ากัน (และงานของ Zhou et al. ICLR 2026 ยังพบว่า optimized multi-agent building blocks นำหน้าอยู่ราว 6%) `[https://aclanthology.org/2026.acl-srw.1.pdf]` `[https://unity-horizon.com/blog/multi-agent-vs-single-agent]` `[https://rillor.com/insights/single-agent-vs-multi-agent-systems]`
* **ความคลาดเคลื่อนของการคุมงบประมาณผ่าน API (API-budget artifacts):** การจำกัดงบผ่าน API ไม่ได้คุมปริมาณการคิดจริงอย่างแม่นยำ เช่น ใน Gemini 2.5 Flash เมื่อตั้งงบ 10,000 โทเคน API รายงาน thinking tokens ~1,687 โทเคน แต่แสดง visible reasoning เพียง ~359 โทเคน (ห่างกัน 4.7 เท่า) และทีมแบบ sequential ทำหลาย call จึงได้ visible reasoning มากกว่าที่ 693 proxy tokens เทียบกับ 390 โทเคนเมื่อตั้งงบ 1,000 โทเคนบน Gemini 2.5 Pro ทำให้ดูเหมือน Multi-Agent เก่งขึ้นทั้งที่แอบใช้ compute มากกว่า `[https://www.princetekki.com/blog/single-vs-multi-agent]` `[https://arxiv.org/html/2604.02460]`
* **ความต่างของขอบเขตและตัวแปรแทรกซ้อน:** การทดลองของ Tran & Kiela จำกัดเฉพาะงาน multi-hop reasoning แบบข้อความล้วน ไม่มี tool use ขณะที่งานคลินิกทดสอบในสภาพแวดล้อม batch ขนาด 5–80 งาน (ความแม่นยำเริ่มแยกห่างหลังเกิน 10 งาน) นอกจากนี้ ผล +90.2% ที่อ้างอิงกันบ่อยใช้โมเดล Opus 4 และ Sonnet 4 ซึ่งถูกถอดสถานะ (retired) ไปแล้ว และยังมีช่องโหว่ใน benchmark ที่ถูกเปิดเผยผ่านการ paraphrasing `[https://unity-horizon.com/blog/multi-agent-vs-single-agent]` `[http://metavert.io/compare/single-agent-vs-multi-agent-systems]` `[https://www.nature.com/articles/s44401-026-00077-0]`
* **จุดที่ยังไม่มีการเปรียบเทียบเชิงควบคุม:** สำหรับอินพุตที่ใหญ่เกินหนึ่ง context window ยังไม่พบการเปรียบเทียบแบบควบคุมระหว่างการใช้ subagents กับเทคนิค context compaction หรือ recursive decomposition ภายใน Single-Agent `[http://metavert.io/compare/single-agent-vs-multi-agent-systems]`

---

### 5) คำแนะนำเชิงปฏิบัติ 3 ข้อ
1. **เริ่มต้นด้วย Single-Agent พร้อมปรับปรุงพรอมต์ก่อน:** สำหรับงานให้เหตุผลที่หลักฐานบรรจุในหนึ่ง context ได้ และงานที่ต้องทำตามลำดับขั้น (sequential planning) ควรใช้ Single-Agent พร้อมตัวอย่างประกอบ (demonstrations) ในพรอมต์ และทดสอบระบบ Multi-Agent เทียบกับ Single-Agent ภายใต้งบประมาณโทเคนเดียวกันทุกครั้ง `[https://rillor.com/insights/single-agent-vs-multi-agent-systems/report]` `[http://metavert.io/compare/single-agent-vs-multi-agent-systems]`
2. **ใช้ Multi-Agent เฉพาะเมื่อแยกงานขนานได้หรือโหลดเกิน 10 งานในหนึ่งบริบท:** ควรออกแบบผังเองแบบตื้น (shallow orchestrator กับ worker ที่ไม่พึ่งพากัน) สำหรับงานที่แยกส่วนอิสระได้ หรือภาระงานหลายประเภทแบบกลุ่มใหญ่ (batch > 10 งาน) เพื่อป้องกันบริบทเสื่อม (context degradation) ใน Single-Agent `[http://metavert.io/compare/single-agent-vs-multi-agent-systems]` `[https://www.nature.com/articles/s44401-026-00077-0]`
3. **วางโครงสร้าง MoA และจัดสรรงบประมาณแบบปรับตามความยาก (Adaptive Routing):** หากใช้ Mixture-of-Agents ควรกำหนดจำนวนการสร้างคำตอบแบบขนาน (parallel generations) ให้มากกว่าขั้นตอนการรวมผลแบบตามลำดับ (sequential aggregations) อยู่ 1 ขั้น และจัดสรรงบประมาณ test-time scaling ให้กับงานยากมากกว่างานง่าย `[https://aclanthology.org/2026.acl-srw.1.pdf]`

---

### 6) แหล่งอ้างอิง
* https://www.nature.com/articles/s42256-026-01268-y
* https://aclanthology.org/2026.acl-srw.1.pdf
* https://rillor.com/insights/single-agent-vs-multi-agent-systems
* https://rillor.com/insights/single-agent-vs-multi-agent-systems/report
* https://unity-horizon.com/blog/multi-agent-vs-single-agent
* https://www.nature.com/articles/s44401-026-00077-0
* https://www.princetekki.com/blog/single-vs-multi-agent
* http://metavert.io/compare/single-agent-vs-multi-agent-systems
* https://arxiv.org/html/2604.02460
* https://aclanthology.org/2026.acl-srw.1