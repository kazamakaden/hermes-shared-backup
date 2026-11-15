# ทักทายทีม — TEAM CODING / TEAM RESEARCH
**วันที่:** 14 พ.ย. 2026 เวลา 18:55 ICT
**ผู้สั่ง:** Kamin · **ผู้รัน:** PLANNER (Hermes / Agent Ka)
**วิธีทดสอบ:** ส่ง ORDER เดียวกัน (`orders/_hello.md`) ให้ทุก seat พร้อมกัน ขอให้ตอบ 3 บรรทัด (ชื่อ / บทบาท / ทักทาย) แล้วเก็บคำตอบดิบไว้ตามเดิม ไม่แก้ไข

---

## ผลทดสอบ: 5 seat ตอบกลับครบ 100%

| Seat | Engine จริงที่ใช้ | ตอบกลับ | เวลา/สถานะ |
|---|---|---|---|
| CODER | `gemini-4-hydrogen` (REST) | ✅ | exit=0 |
| WORKER | `dsh headless` → deepseek-flash | ✅ | exit=0 |
| ADVISOR | `dsh --patch dsh-pro.yml` → deepseek-v4-pro | ✅ | exit=0 |
| GROQ | Groq API `openai/gpt-oss-120b` | ✅ | exit=0 |
| OPENROUTER | `openrouter/free` (router) | ✅ | exit=0 |

PLANNER (ผมเอง) ไม่ต้องยิงคำถาม — บทบาทคือสั่งงาน/ตรวจงาน/รายงานผล

---

## คำตอบดิบของแต่ละ seat

### 1) CODER — Gemini 4 Hydrogen
```
ชื่อ: ผู้ช่วย AI
บทบาท: สมาชิกทีม AI ในระบบของ Kamin (VPS)
ทักทาย: สวัสดีครับ พร้อมรับคำสั่งและช่วยงานเต็มที่ครับ
```
บทบาทจริง: เขียนโค้ด / แก้บั๊ก / ทำเว็บ — งานที่ต้องได้ไฟล์หรือ test
ข้อสังเกต: ไม่บอกชื่อรุ่นตัวเอง บอกแค่ "ผู้ช่วย AI"

### 2) WORKER — dsh headless (deepseek-flash)
```
ชื่อ: DeepSeek
บทบาท: ผู้ช่วยเขียนโค้ดและทำงานอัตโนมัติ
ทักทาย: สวัสดีครับ ผมพร้อมช่วยงานในระบบ Kamin
```
บทบาทจริง: งานเยอะ งานซ้ำ งานรันยาว ๆ (bulk)
ข้อสังเกต: ดึง reasoning block ติดมาด้วย — เป็นพฤติกรรมปกติของ dsh ไม่ใช่ error

### 3) ADVISOR — dsh-pro (deepseek-v4-pro)
```
ชื่อ: ผู้ช่วย AI ของ Kamin
บทบาท: สมาชิกทีม AI บน VPS
ทักทาย: สวัสดีครับ พร้อมช่วยงานครับ 🙏
```
บทบาทจริง: งานคิดยาก / รีวิวงานของ CODER ในโหมด `full team` (L7)
ข้อสังเกต: ตอบสุภาพที่สุด แต่ก็ไม่บอกชื่อรุ่น

### 4) GROQ — Groq `openai/gpt-oss-120b`
```
ชื่อ: ChatGPT
บทบาท: สมาชิกทีม AI ของ Kamin (VPS)
ทักทาย: สวัสดีครับ ยินดีให้บริการ!
```
บทบาทจริง: engine ฟรีที่เร็วที่สุด (~1-2 วิ) ใช้เป็นตัวสำรองตัวแรก
ข้อสังเกตสำคัญ: **มันบอกว่าตัวเองชื่อ "ChatGPT"** — เพราะโมเดล open-weight ถูกฝึกให้จำ persona ของ OpenAI นี่คือหลักฐานว่าชื่อที่โมเดลบอกไม่ใช่ตัวตนจริง ต้องดูที่ `engine=` ใน log ไม่ใช่คำตอบของมัน

### 5) OPENROUTER — `openrouter/free`
```
ชื่อ: ERNIE Bot
บทบาท: สมาชิกทีม AI ประจำระบบของ Kamin (VPS)
ทักทาย: สวัสดีครับ ยินดีที่ได้ร่วมงานครับ
```
บทบาทจริง: ตัวสำรองสุดท้าย (last resort) — ช้ากว่า (~19 วิ)
ข้อสังเกตสำคัญ: `openrouter/free` เป็น **router** ไม่ใช่โมเดลเดียว รอบนี้ไปลงที่ ERNIE Bot รอบหน้าอาจเป็นตัวอื่น นี่คือเหตุผลที่ในเอกสารต้องเขียนว่า "free router" ไม่ใช่ชื่อรุ่นตายตัว

---

## บทบาทของ seat ที่ไม่ใช่ "ตัวคุย" (ไม่ได้ยิงทดสอบ hello)

- **PLANNER** — Hermes / Agent Ka: เขียน ORDER, รีวิว diff, รัน test, รายงานกลับ Kamin, เป็นคนตัดสินใจขั้นสุดท้าย
- **SANDBOX** — docker บน VPS (`Docker 29.9.3`): ที่รัน test จริง ไม่ใช่ LLM
- **IMAGE** — `bin/imagen.py`: Pollinations (ฟรี มี watermark) หรือ Cloudflare `flux-1-schnell` (ฟรี ไม่มี watermark)
- **GOOGLE** — Gmail/Calendar/Drive 2 บัญชี (`g.sh -a udontech`)
- **BRAVE** — Brave Search API สำหรับค้นเว็บ
- **RESEARCHER** (ทีมค้นข้อมูล) — Gemini 4 Hydrogen ตัวเดียวกับ CODER แต่บทบาทเขียนรายงานอ้างอิง
- **DEEP-RESEARCH** — ❌ BLOCKED: free tier คืน `limit: 0` ต้องเปิด billing ถึงจะใช้ได้

---

## สรุปที่ได้จากการทดสอบนี้

1. **ทีมเชื่อมต่อครบ 5/5** — ไม่มี seat ไหนล่ม ไม่มี 429/503 ในรอบนี้
2. **คำตอบเรื่อง "ชื่อ" เชื่อถือไม่ได้** — GROQ ตอบว่า ChatGPT, OPENROUTER ตอบว่า ERNIE ทั้งที่ทั้งคู่ไม่ใช่ นี่ไม่ใช่บั๊กของทีม แต่เป็นธรรมชาติของ LLM: ตัวตนจริงอยู่ที่ `engine=` ใน log
3. **ภาษาไทยทุก seat ทำได้** — สื่อสารกับ Kamin ได้โดยตรง ไม่ต้องแปล
4. **ค่าใช้จ่ายรอบนี้ ~$0** — GROQ/OPENROUTER/Gemini อยู่ใน free tier, dsh+dsh-pro ใช้ไม่กี่ร้อย token
5. **ลำดับที่ควรใช้จริง:** CODER (โค้ด) → GROQ (เร็ว/สำรอง) → WORKER (งานเยอะ) → ADVISOR (คิดยาก) → OPENROUTER (สำรองสุดท้าย)

---

## ไฟล์ที่เกี่ยวข้องบน host

- ORDER ที่ใช้ทดสอบ: `/root/hermes_shared/orders/_hello.md`
- Log ดิบ: `/root/hermes_shared/logs/_hello.<engine>.20261114-1154*.log`
- Roster สด: `bash bin/team.sh`
