## 1. สรุปผู้บริหาร  
- โมเดลที่ถูกที่สุดที่ยังใช้งานได้จริงในระดับ production‑grade คือ **GPT‑6.1 Terra** ราคา $1.00 (input) / $5.00 (output) ต่อ 1 M token.  
- โมเดลระดับ frontier‑tier ที่ถูกที่สุดคือ **Gemini 4 Carbon** ราคา $2.00 (input) / $10.00 (output) ต่อ 1 M token.  
- หากทีม agent รันตลอดวัน ควรเลือก **flat‑rate / subscription** มากกว่าแบบ per‑token เนื่องจากต้นทุนคงที่จะต่ำกว่าในปริมาณการใช้งานสูง.  
- ควรระวังการปรับราคาขึ้นของโมเดล Google (เพิ่ม 2‑เท่าใน 1 ม.ค. 2027) และค่าใช้จ่าย output ที่สูงกว่า input 5‑เท่า.  

---

## 2. ข้อค้นพบสำคัญ  

- **โมเดล production‑grade ราคาถูกสุด** – GPT‑6.1 Terra ที่ $1.00/$5.00 ต่อ 1 M token [benchlm.ai]​[1].  
- **โมเดล frontier‑tier ราคาถูกสุด** – Gemini 4 Carbon ที่ $2.00/$10.00 ต่อ 1 M token [benchlm.ai]​[1].  
- **โมเดลฟรีแต่ไม่มีการรับประกัน production** – Celeris‑1.1 Decision ให้ใช้งานฟรี $0.00 แต่ไม่ได้อยู่ในระดับ production‑grade [benchlm.ai]​[1].  
- **Flat‑rate คุ้มกว่า per‑token สำหรับการรันตลอดวัน** – จากการวิเคราะห์ของ standardcompute.com [standardcompute.com]​[2].  
- **ราคา output สูงกว่า input 5‑เท่า** – รายงานจาก nops.io [nops.io]​[4].  
- **ความเสี่ยงต่อการเพิ่มราคา** – Google จะเพิ่มราคาโมเดลบางตัวเป็น 2‑เท่าใน 1 ม.ค. 2027 [nops.io]​[4].  
- **ข้อจำกัดการใช้ Gemini** – พบ quota‑exhausted (429) หลังใช้งานต่อเนื่องหลายครั้งต่อวัน [Google]​[5] และจากการวัดของเราเอง [ระบบของเรา]​[6].  

---

## 3. ตัวเลข / ราคา  

| ประเภท | โมเดล | ราคาต่อ 1 M token (Input) | ราคาต่อ 1 M token (Output) |
|--------|-------|---------------------------|-----------------------------|
| Production‑grade (cheapest) | GPT‑6.1 Terra | **$1.00** | **$5.00** |
| Frontier‑tier (cheapest) | Gemini 4 Carbon | **$2.00** | **$10.00** |
| ฟรี (non‑production) | Celeris‑1.1 Decision | $0.00 | $0.00 |
| Cheap alternative (DeepSeek) | DeepSeek V4 Flash | ≈ $0.09 | – (ไม่มีข้อมูล output) |
| Mid‑tier (DeepSeek V4 Pro) | DeepSeek V4 Pro | $1.32 | $3.96 |
| High‑tier (OpenAI GPT‑6 Astra) | GPT‑6 Astra | $10.00 | $50.00 |
| ตัวอย่างอัตรา output / input | – | 5 ×  (output ≈ 5 × input) | – |

*อ้างอิง: [benchlm.ai]​[1], [standardcompute.com]​[2], [megaoneai.com]​[3], [nops.io]​[4].

---

## 4. ข้อมูลที่ยังไม่ยืนยัน / ข้อขัดแย้ง  

- **Groq** – รายงานจากระบบของเราว่า API key คืน `invalid_api_key` แต่ไม่มีข้อมูลราคาใน digest จึงไม่สามารถประเมินได้.  
- **Flat‑rate vs per‑token** – standardcompute แนะนำ flat‑rate สำหรับการใช้งานตลอดวัน แต่ไม่มีตัวเลขค่า flat‑rate เฉพาะเจาะจง; จึงต้องตรวจสอบข้อเสนอ subscription ของผู้ให้บริการจริง.  
- **Celeris‑1.1 Decision** – แม้ราคาฟรี แต่ไม่มีคะแนน production‑grade (score < 70) จึงไม่แน่ใจว่าใช้ในงาน production จริงได้หรือไม่.  

---

## 5. คำแนะนำเชิงปฏิบัติ (สำหรับทีมของเรา)  

1. **เลือก GPT‑6.1 Terra** เป็นโมเดลหลักสำหรับ production เนื่องจากเป็นตัวเลือกที่ถูกที่สุดในระดับ production‑grade และมีราคาที่คาดการณ์ได้ชัดเจน.  
2. **ใช้ flat‑rate/subscription** หากคาดว่าจะรัน agent ทั้งวัน – ติดต่อผู้ให้บริการ (เช่น standardcompute) เพื่อขอข้อมูลแพคเกจ subscription ที่เหมาะสมกับปริมาณ token ประมาณ 10‑20 M token/วัน.  
3. **เตรียมแผนสำรองสำหรับ Gemini** – เนื่องจากเจอ quota‑exhausted บ่อยและราคาจะเพิ่ม 2‑เท่าในปีหน้า ควรมีโมเดลสำรอง (เช่น DeepSeek V4 Flash) เพื่อหลีกเลี่ยงการหยุดให้บริการ.  

---

## 6. แหล่งอ้างอิง  

1. benchlm.ai – “Llama/Pricing spanning 217 paid models across 44 providers” (12 Nov 2026) – <https://benchlm.ai/llm-pricing>  
2. standardcompute.com – “The Cheapest LLM API” (Oct 2026) – <https://standardcompute.com/cheapest-llm-api>  
3. megaoneai.com – “LLM API Pricing Compared 2026” – <https://megaoneai.com/blog/llm-api-pricing-compared-2026/>  
4. nops.io – “LLM Cost Comparison 2026” – <https://www.nops.io/blog/llm-cost-comparison/>  
5. Google – Gemini API rate limits – <https://ai.google.dev/gemini-api/docs/rate-limits>  
6. ระบบของเรา – การวัดประสิทธิภาพ DeepSeek & Gemini (15 Nov 2026) – internal data.  

---

### REPORT  
ทำ  
ได้  
ติด  
ต่อ