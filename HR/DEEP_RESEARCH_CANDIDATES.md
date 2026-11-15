# HR — ตำแหน่ง DEEP-RESEARCH (เปิดรับ 15 พ.ย. 2026)
**ผู้ว่าจ้าง:** Kamin · **HR:** Agent Ka (PLANNER/deepseek-flash) · **ORDER:** HR/DEEP_RESEARCH_ORDER.md (score 100/100 PASS)

## กติกา 3 ข้อ (ใช้คัดและให้ออก)
1. ต้องทำให้ทีมดีขึ้น ไม่ฉุดลง (เทียบ 4 engine ที่ปลด: rework ทั้งงาน/ว่าง/429/ช้า 12 เท่า)
2. ต้องเร็ว ไม่ช้าสุด (≤60 วินาที/query)
3. ต้องถูก(ค่าใช้จ่ายต่ำสุดในกลุ่มที่ใช้ได้จริง) (มีโควตาฟรีจริง + บอกจำนวน query ต่อเดือน)

## ผู้สมัคร 5 ราย (ตัวเลขจากหน้าผู้ให้บริการ + ทดสอบ endpoint 15 พ.ย.)
| ผู้สมัคร | โควตาฟรี | ราคาหลังฟรี | endpoint ที่ทดสอบ | ผลคัด |
|---|---|---|---|---|
| **Linkup /research** | 4,000 queries ไม่ต้องใช้บัตร | $0.25–$2.50/request | 400 (รับ request ไม่มี key) | **จ้าง (ตัวหลัก)** |
| Tavily research | 1,000 credits/เดือน (advanced 2 credits = 500 query) | $0.008/credit | 401 (ต้อง key) | สำรอง 1 |
| Jina DeepSearch | 10M tokens ไม่ต้องใช้บัตร | ตาม token | 401 · ตอบเร็ว 0.37s | ทดลอง (โควตาแคบ) |
| Exa Deep Search | $10 credits/เดือน | $12–15/1,000 request | 402 (ต้องมี credits) | สำรอง 2 |
| OpenAI o3-deep-research / Gemini Deep Research API | ไม่มีฟรี | $10/$40 ต่อ M token | — | **ไม่รับ** (ผิดกติกา 3) |

## เหตุผลที่จ้าง Linkup
- กติกา 3: 4,000 query ฟรี มากเป็นอันดับ 1 ในกลุ่ม และไม่ผูกกับ token (คาดเดางบได้)
- กติกา 1: เป็นรายเดียวที่ประกาศผลวัดซ้ำได้ — 61% บน SealQA-0 (OpenAI/Gemini ไม่ประกาศตัวเลขเทียบ)
- กติกา 2: คิดราคา/เวลาต่อ request เดียว ไม่ใช่ chain หลายรอบเหมือน DeepSearch (Jina ตัวอย่างจริงใช้ 196,526 tokens ต่อ 1 คำถาม = เกินเพดาน 100K TPM ฟรี → เสี่ยง 429)

## ข้อจำกัดที่ต้องบอกตรง ๆ
- Jina ฟรี 10M tokens แต่ 1 คำถามกิน ~196K tokens → ใช้ได้ราว 50 คำถามทั้งชีวิตของคีย์ และ license ฟรี = CC-BY-NC (ห้ามใช้เชิงพาณิชย์)
- Linkup/Tavily ต้องสมัครคีย์ฟรี (ไม่ใช้บัตร) — **Kamin ต้องทำ 1 นาที** แล้วใส่ `/root/.hermes/.env` เป็น `LINKUP_API_KEY=` (และ `TAVILY_API_KEY=` สำรอง)

## แผนทดลองงาน (3 วัน หรือ 3 คำถาม)
1. `bin/deep_research.py --bench` ยิง 3 คำถามกับทุก provider ที่มี key
2. ผ่านเกณฑ์: ≤60s · ≥3 citations · ผ่าน critic_run
3. ไม่ผ่าน → สลับเป็น Tavily อัตโนมัติ (ไม่ต้องอนุมัติใหม่)

## สถานะที่นั่ง
- `agents/12_DEEP-RESEARCH.md`: BLOCKED → **TRIAL** (Linkup ตัวหลัก, Tavily สำรอง)
- adapter พร้อมใช้: `bin/deep_research.py` (dry-run ผ่าน, รอ key)
