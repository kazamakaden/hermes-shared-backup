# สัญญาจ้าง — DEEP-RESEARCH (มีผล 15 พ.ย. 2026)
**ผู้จ้าง:** Kamin · **HR:** PLANNER (deepseek-flash) · **ORDER:** HR/DEEP_RESEARCH_ORDER.md (100/100 PASS)

## ผู้ได้งาน
| ลำดับ | ผู้ให้บริการ | สถานะ | โควตาฟรี |
|---|---|---|---|
| 1 | **Linkup /research** | **จ้าง (ตัวหลัก)** | 4,000 queries (ไม่ใช้บัตร) |
| 2 | Tavily /research | สำรอง 1 | 1,000 credits/เดือน (advanced 2 credits = 500 query) |
| 3 | Jina DeepSearch | bench | 10M tokens ≈ 50 คำถาม (CC-BY-NC) |
| 4 | Exa Deep Search | สำรอง 2 | $10 credits/เดือน |

## เงื่อนไขทดลองงาน (probation) — 3 คำถาม
1. เวลาต่อ query ≤ 60 วินาที (นับจาก submit ถึงได้คำตอบจริง — Linkup เป็น async ต้อง poll)
2. ต้องได้ ≥ 3 แหล่งอ้างอิง และคำตอบ ≥ 150 คำ (กันงานไม่ครบ)
3. ผ่าน `critic_run.py` (ไม่มีตัวเลขเถื่อน/คำเปรียบเทียบ)
4. ต้นทุนต้องเป็น 0 บาท (อยู่ในโควตาฟรี)

ไม่ผ่านข้อใด → สลับเป็น Tavily อัตโนมัติ ไม่ต้องอนุมัติใหม่
ผ่านครบ 3 ข้อ → ย้ายสถานะ TRIAL → HIRED และขึ้นทะเบียนใน `agents/12_DEEP-RESEARCH.md`

## วิธีรัน (คำสั่งเดียว)
```
cd /root/hermes_shared && python3 bin/deep_research.py --bench
```
ผลออกที่ `growth/deep_research_bench.json` + สรุปผู้ชนะบนหน้าจอ

## ทางเรียกใช้งานจริง
```
bash bin/route.sh orders/<order>.md      # ORDER ที่มี kind: deepresearch
```
route.sh จะเรียก Linkup ก่อน · ถ้าล้มจะสลับ Tavily ให้เอง

## สิ่งที่ยังขาด (blocker เดียว)
คีย์ฟรี 4 ตัว ยังไม่มีใน `/root/.hermes/.env` — ผมสมัครแทนไม่ได้ (ต้องยืนยันอีเมล/เป็นเจ้าของบัญชี)
- `LINKUP_API_KEY=` ← สมัคร app.linkup.so/sign-up (ฟรี ไม่ใช้บัตร)
- `TAVILY_API_KEY=` ← tavily.com (ฟรี 1,000 credits)
- `JINA_API_KEY=` ← jina.ai (ฟรี 10M tokens)
- `EXA_API_KEY=` ← dashboard.exa.ai/api-keys (ฟรี $10)

## หลักฐานที่ทดสอบได้แล้ววันนี้ (ไม่ต้องใช้คีย์)
| endpoint | HTTP | เวลาตอบ |
|---|---|---|
| api.linkup.so/v1/research | 400 (รับ request) | 0.76s |
| api.tavily.com/research | 401 (ต้องคีย์) | 0.24s |
| api.exa.ai/search | 402 (ต้องมี credits) | 0.35s |
| deepsearch.jina.ai | 401 (ต้องคีย์) | 0.33s |
