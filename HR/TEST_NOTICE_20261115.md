# แจ้งทีม — จะมีการทดสอบผู้ให้บริการใหม่ (15 พ.ย. 2026)

**ถึง: TEAM RESEARCH (RESEARCHER/Exa/Linkup/Tavily) + TEAM CODING (CODER/WORKER/ADVISOR)**

## สิ่งที่จะเกิดขึ้น
Kamin สั่งเปิดรับผู้ให้บริการ deep research เพิ่ม 3 ราย และ **ทุกคนจะถูกทดสอบด้วยกติกาเดียวกัน** ไม่มีข้อยกเว้น:
1. ต้องทำให้ทีมดีขึ้น ไม่ฉุดลง (ถ้าทำให้เกิด rework หรือตอบไม่มีแหล่ง = ตก)
2. ต้องเร็ว ≤60 วินาทีต่อ query
3. ต้องถูก/ฟรีจริง (มีโควตาฟรีที่ใช้ได้ + บอกจำนวนงานต่อเดือนได้)

## ผู้เข้าทดสอบรอบนี้
| ผู้ให้บริการ | endpoint | โควตาฟรีที่อ้าง |
|---|---|---|
| Mistral Agents API (websearch tool) | api.mistral.ai/v1/chat/completions | free tier La Plateforme |
| Zhipu GLM (web_search) | open.bigmodel.cn/api/paas/v4/chat/completions | 1M tokens แรก · GLM-4.7-Flash ฟรี |
| You.com Research | api.you.com/v1/research | 100 search/วัน + credit $100 (60 วัน) |

## วิธีทดสอบ (เหมือนกันทุกราย)
```
python3 bin/deep_research.py --provider mistral|zhipu|youcom --bench
```
วัด: เวลา (วินาที) · จำนวนแหล่งอ้างอิง · ความยาวคำตอบ · ต้นทุน/query → ต้องผ่าน `critic_run` ด้วย

## ผลที่จะเกิด
- ผ่าน → ขึ้นเป็นตัวหลักหรือสำรอง ตามผลวัด (ไม่ใช่ตามโฆษณา)
- ตก → เข้า FIRE LIST พร้อมเหตุผลแบบเดียวกับ Jina / Bright Data / GPT Researcher
- **ทีมโค้ดไม่กระทบ** — chain งานโค้ดยังเป็น groq → cer → cf → gemini (การทดสอบนี้คือ deep research เท่านั้น)

## สถานะปัจจุบัน
- adapter รองรับ 9 providers แล้ว (`bin/deep_research.py`)
- รอคีย์ฟรี 3 ตัวจาก Kamin → รัน bench ทันทีที่ได้
- มาตรฐานอ้างอิง: Exa deep 3.4–15.8s · 10 แหล่ง · $0.012/query (ตัวที่ทุกคนต้องเทียบ)
