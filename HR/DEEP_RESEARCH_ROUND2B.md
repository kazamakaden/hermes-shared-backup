# ผลทดสอบ Serper / Bright Data / Firecrawl / Parallel / GPT Researcher (15 พ.ย. 2026)

## ✅ Firecrawl — ใช้ได้ (ชั้นค้นเว็บ)
- POST `/v2/search` → **HTTP 200 · 1.84 วินาที** · คืนผลลัพธ์ 5 รายการพร้อม URL จริง
- โควตาฟรี 1,000 credits/เดือน (อ้างจากหน้าผู้ให้บริการ)
- บทบาท: ชั้นค้นเว็บ/อ่านหน้าเว็บ ไม่ใช่ deep research

## ✅ Parallel (คีย์ใหม่) — ใช้ได้ แต่ช้าและแหล่งน้อย
- ยิงจริง: 202 queued → GET `/result` → completed
- เวลา **101 วินาที** (08:27:23 → 08:29:04) · output 7,644 ตัวอักษร · แหล่งอ้างอิง 3 แหล่ง
- เกินเกณฑ์ 60s อยู่ 68% และแหล่งอ้างอิงน้อยกว่า Exa (10) และ Valyu (61)
- หมายเหตุ: schema ต้องเป็น `{"output_schema":{"type":"json","json_schema":{...}}}` ไม่งั้นได้ 422

## ✅ Serper (คีย์ใหม่ 15 พ.ย.) — ใช้ได้
- POST `google.serper.dev/search` → **HTTP 200 · 0.81 วินาที** · 6 ผลลัพธ์มี URL
- โควตาฟรี 2,500 query (ครั้งเดียว ไม่ใช่รายเดือน) → บทบาท: ชั้นค้นเว็บ

## ⚠️ Bright Data — บัญชีไม่มี zone เลย
- POST `/request` → **400 zone "serp_api1" not found**
- GET `/zone/get_active_zones` → **HTTP 200 คืน `[]`** = บัญชีนี้ยังไม่ได้สร้าง zone
- ทางแก้เดียว: สร้าง zone ชนิด SERP API ใน dashboard ก่อน (สร้างฟรี) แล้วบอกชื่อ zone มา

## ⏳ GPT Researcher — ติดตั้งใน container ไม่สำเร็จ 2 ครั้ง
- `pip install gpt-researcher` ล้มที่ pymupdf 69 MB ดาวน์โหลดไม่ครบ (38/69 MB) — ปัญหาเครือข่ายของ container ไม่ใช่ตัวแพ็กเกจ
- ต้องติดตั้งบน host: `python3 -m pip install gpt-researcher` แล้วตั้ง `GROQ_API_KEY` (คีย์ที่ให้มาทดสอบแล้วว่าใช้งานได้กับ Groq)
- ถ้าติดตั้งผ่าน จะวัด 3 คำถามเทียบ Exa ด้วยเกณฑ์เดิม (≤60s, ≥3 แหล่ง)

## ตารางสรุปรวมทุกราย (วัดจริง)
| ผู้ให้บริการ | เวลา | แหล่งอ้างอิง | สถานะ |
|---|---|---|---|
| Exa deep | 3.4-15.8s | 10 | ตัวหลัก |
| Tavily search | 0.2-0.3s | 6 | คำตอบสั้น |
| Linkup search | 24.9-30.8s | 9-12 | สำรอง |
| Firecrawl search | 1.84s | 5 | ชั้นค้นเว็บ |
| Parallel base | 101s | 3 | ไม่คุ้ม (ช้า+แหล่งน้อย) |
| Valyu fast | 156.8s | 61 | slow lane |
| Serper | — | — | คีย์เสีย |
| Bright Data | — | — | รอชื่อ zone |
| Jina | 115.5s | 105 | ปลด (CC-BY-NC) |
