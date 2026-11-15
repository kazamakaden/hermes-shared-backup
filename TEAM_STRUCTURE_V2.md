# TEAM STRUCTURE v2 — Leader = RESEARCHER · Coding = Head Group
**มีผล:** 14 พ.ย. 2026 · **เจ้าของ:** Kamin · **ผู้ถือโครงสร้าง:** Agent Ka
**คำสั่งต้นทาง:** *"we need leader to be researcher and coding be head group"*

---

## โครงสร้างใหม่ (แทนที่ TEAM_ROSTER เดิม)

```
                    ┌─────────────────────────────┐
                    │  KAMIN (เจ้าของ)            │
                    └──────────────┬──────────────┘
                                   │ คำสั่ง/อนุมัติ
                    ┌──────────────▼──────────────┐
                    │  LEADER: RESEARCHER (RESEARCHER) │  ← ตัดสินด้วยหลักฐาน
                    │  ยืนยันคุณภาพงานก่อนส่ง Kamin │
                    └───────┬──────────────┬──────┘
                            │              │
        ┌───────────────────▼──┐      ┌────▼──────────────────────┐
        │ HEAD GROUP: CODING    │      │ HEAD GROUP: RESEARCH       │
        │ หัวหน้า: CODER (Pike) │      │ หัวหน้า: PLANNER (Agent Ka)│
        │ สมาชิก: WORKER(WORKER (groq/gpt-oss-120b))│      │ สมาชิก: BRAVE (BRAVE)   │
        │         ADVISOR(ADVISOR (dsh-pro))│     │         GOOGLE (Allen)     │
        │         SANDBOX(Johnson)│    │         IMAGE (Adams)      │
        │         GROQ (Bolt)   │      │         WRITER (WRITER)   │
        └───────────────────────┘      └────────────────────────────┘
```

## กติกาที่เปลี่ยน

| เรื่อง | เดิม | ใหม่ |
|---|---|---|
| ผู้นำทีม | PLANNER / Agent Ka | **RESEARCHER (Barbara RESEARCHER)** |
| งานโค้ด | ทุกคนรับงานตรง | **ต้องผ่านหัวหน้า CODING (CODER) ก่อน** — WORKER/ADVISOR/SANDBOX รับงานจาก CODER |
| งานวิจัย | RESEARCHER เขียนอย่างเดียว | RESEARCHER เป็น **LEADER** — อนุมัติงานทุกสายก่อนถึง Kamin |
| Agent Ka | หัวหน้าทุกอย่าง | **หัวหน้ากลุ่ม RESEARCH + ผู้ประสานกับ Kamin + ผู้ตรวจคนละรอบ** |

## ลำดับงาน (ใหม่)

1. Kamin สั่ง → **Agent Ka** แปลงเป็น ORDER (SHORT HEADER ≤50)
2. ถ้าเป็นงานโค้ด → ส่ง **CODER (หัวหน้ากลุ่ม CODING)** → CODER แจกต่อให้ WORKER/ADVISOR/SANDBOX
3. ถ้าเป็นงานวิจัย → **Agent Ka** รวบรวม digest → **RESEARCHER** เขียนรายงาน
4. **RESEARCHER ในฐานะ LEADER** ตรวจคำกล่าวอ้าง + ระบุสิ่งที่ยังไม่ยืนยัน ก่อนอนุมัติส่ง
5. Agent Ka รายงาน Kamin พร้อมตัวเลขวัดจริง (ไม่ใช่ self-report)

## กฎที่ยังบังคับใช้

- ORDER header ทุกงาน (≤50 ตัวอักษร/ช่อง) · `check_header.py` ก่อนส่ง
- `check_output.py` ก่อนส่งข้อความ/รายงาน/โพสต์ (จับคำเปรียบเทียบ/ตัวเลขเถื่อน/testimonial/อักษรต่างประเทศ)
- ห้ามเชื่อ self-report — ต้องรันเทสต์เอง
- ทุก ORDER บันทึก `bin/order_log.py` (M3 = อัตรางานต้องแก้)
- engine: งานสั้น/JSON → GROQ · งานคุณภาพ → dsh-pro หรือ CODER(gemini ถ้าโควตามี) · openrouter = สำรองงานสั้น

## บทบาทของ Agent Ka ในโครงใหม่ (ตอบให้ชัด)

**ไม่ใช่หัวหน้าสูงสุดแล้ว** — เป็น **หัวหน้ากลุ่ม RESEARCH, ผู้แปลงคำสั่ง, ผู้ตรวจคนละรอบ, และผู้รายงาน Kamin**
ส่วนอำนาจตัดสินใจเรื่อง "งานนี้เชื่อถือได้ไหม" อยู่ที่ **RESEARCHER (LEADER)** ตามคำสั่งของ Kamin

## หลักฐานประกอบการออกแบบ
- Level 3 (หาบั๊กหลายไฟล์): GROQ 100% 2.0s · dsh-pro 100% 15.6s · dsh 100% 23.7s
- Level 4 (เขียนโค้ดตามสเปก + เทสต์ซ่อน 11 เคส): GROQ **11/11 ใน 1.7s** · dsh 11/11 11.0s · dsh-pro 11/11 48.3s
- ⇒ งานระดับนี้ทุก seat ทำได้ แต่ **GROQ เร็วกว่า 6–28 เท่า** → เหมาะเป็นมือทำงานหลักของกลุ่ม CODING ในงานสั้น
