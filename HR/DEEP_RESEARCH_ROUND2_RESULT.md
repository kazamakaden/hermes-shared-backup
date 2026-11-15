# ผลทดสอบรอบ 2 — Valyu / Parallel / GPT Researcher (15 พ.ย. 2026)

## Valyu DeepResearch — ทำงานจริง ✅ (แต่ช้ากว่าเกณฑ์)
- ยิงจริง: POST `/v1/deepresearch/tasks` (mode fast) → 202 queued → poll `/status` → completed
- เวลารวม: **156.8 วินาที** (08:18:32 → 08:21:09) = เกินเกณฑ์ 60s อยู่ 161%
- ผลลัพธ์: รายงาน **17,430 ตัวอักษร** · **61 แหล่งอ้างอิง** · มีหัวข้อ Executive summary ชัดเจน
- ต้นทุน: fast mode = 25 credits/task → โควตาฟรี 2,000 credits/เดือน ≈ **80 งาน/เดือน**
- ข้อดี: เป็น deep research จริง (วางแผน ค้นหลายแหล่ง เขียนรายงานมี citation) — ต่างจาก search+answer
- ข้อควรระวัง: ต้องใช้ header `x-api-key` (ไม่ใช่ `Authorization: Bearer` ซึ่งตอบ 403)

**คำตัดสิน: จ้าง (slow lane)** — ใช้กับงานที่ยอมรอ 2-3 นาที (รายงานวิจัยเต็ม) ไม่ใช้เป็นค่าเริ่มต้น

## Parallel — คีย์ใช้ไม่ได้ ❌
- ทดสอบ 3 แบบ: `Authorization: Bearer` → 401 "Invalid API key (C.3)" · `x-api-key` → 401 · `/v1/search` → 401
- สรุป: คีย์ยังไม่ active หรือพิมพ์ไม่ครบ → ต้องออกคีย์ใหม่จาก platform.parallel.ai
- ยังไม่ตัดสินคุณภาพ เพราะเข้าไม่ถึง API

## GPT Researcher (self-host) — ยังไม่ทดสอบ ⏳
- ต้องติดตั้งบน host: `python3 -m pip install gpt-researcher` + ตั้ง `GROQ_API_KEY`
- sandbox ไม่มีคีย์ groq → รันใน container ไม่ได้ ต้องทำบน host
- ถ้าติดตั้งแล้ววัดได้ ≤60s จะได้ตัวเลือกต้นทุน 0 ที่ไม่กินโควตาใคร

## Serper / Bright Data / Firecrawl — รอคีย์
- ทั้งสามเป็นชั้นค้นเว็บ (ไม่ใช่ deep research) ใช้เป็นเครื่องมือป้อนข้อมูลให้ GPT Researcher
- ยังไม่ได้รับคีย์ → ยังทดสอบไม่ได้ (ไม่เดาผล)

## สรุปลำดับชั้นล่าสุด
1. **Exa deep** — 3.4-15.8s · 10 แหล่ง · $0.012/query → ค่าเริ่มต้น
2. **Linkup search** — 24.9-30.8s · 9-12 แหล่ง · ฟรี 4,000 query → สำรอง
3. **Tavily search** — 0.2-0.3s · 6 แหล่ง → คำตอบสั้น
4. **Valyu fast** — 156.8s · 61 แหล่ง · 17,430 ตัวอักษร → slow lane (รายงานเต็ม)
5. GPT Researcher — รอติดตั้ง
- ปลด: Jina (CC-BY-NC + 115.5s) · Gemini DR (ไม่มีฟรี) · OpenAI o3-DR (จ่าย) · Parallel (คีย์เสีย)
