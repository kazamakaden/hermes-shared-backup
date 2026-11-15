# TEAM INFO — ทีม Agent Ka (ข้อมูลจริง 15 พ.ย. 2026)

- **ที่นั่งทีมทั้งหมด:** 13 (ใช้งาน **12** · ปลด **1** · ปิด **0**)
- **บทเพิ่มที่ไม่นับเป็นที่นั่ง:** 1 (PERSONAL — เขียนเรื่องสุนัข)
- **การ์ดรายบุคคล:** 19 ไฟล์ใน `agents/` (รวม engine cards E_CER/E_CF/E_ZAI และ H01/H02)
- **ทีมย่อย:** TEAM CODING + TEAM RESEARCH · PLANNER ใช้ร่วมกัน

## ตารางที่นั่ง → หน้าที่ → engine ปัจจุบัน

| # | ที่นั่ง | หน้าที่ | Engine | ชั้นงาน | สถานะ |
|---|---|---|---|---|---|
| 01 | PLANNER (Agent Ka) | สั่งงาน · ตรวจงาน · รายงาน · ตัดสินใจ | deepseek-flash + tools | วางแผน | active |
| 02 | CODER | เขียนโค้ด · แก้บั๊ก · เขียนเทสต์ | groq → deepseek-flash | งานหนัก | active |
| 03 | WORKER | งานเยอะ/ซ้ำ/batch | groq (bulk) | งานเบา | active |
| 04 | ADVISOR | คิดยาก · รีวิวลึก · งานทั้งโปรเจกต์ | deepseek-v4-pro | งานใหญ่ | active |
| 05 | GROQ | เร็วสุด · สำรองตัวแรก | groq/gpt-oss-120b | งานเบา | active |
| 06 | OPENROUTER | — | RETIRED | — | retired |
| 07 | IMAGE | สร้างรูปฟรี | pollinations / cf-flux | งานเบา | active |
| 08 | GOOGLE | Gmail · Calendar · Drive | gws OAuth | เครื่องมือ | active |
| 09 | BRAVE | ค้นเว็บให้ทีมวิจัย | Brave Search API | เครื่องมือ | active |
| 10 | SANDBOX | รัน/ทดสอบใน container | Docker | เครื่องมือ | active |
| 11 | RESEARCHER | เขียนรายงานไทย + อ้างอิง | gemini → groq → deepseek | งานวิจัย | active |
| 12 | DEEP-RESEARCH | วิจัยเชิงลึกหลายแหล่งอัตโนมัติ | exa MCP 0.4s → parallel MCP 0.9s | งานวิจัย | active |
| 14 | WRITER | พาดหัว · ข้อเสนอ · ข้อความขาย | groq → gemini | งานเบา | active |
| 13 | PERSONAL | เขียนเรื่องสุนัข (ไม่นับทีม) | ตาม engine ที่ว่าง | — | extra |

## การแบ่งชั้นงาน 60/40 (Kamin 15 พ.ย.)

| ชั้น | งาน | engine |
|---|---|---|
| ฟรี 40% | งานเบา: สรุป · จัดรูปแบบ · เปลี่ยนชื่อ · แปล | groq 2s · gemini (โควตารีเซ็ตเที่ยงคืน) |
| จ่าย 60% | งานหนัก: โค้ด · ตัวเลข · JSON · วิเคราะห์ | deepseek-flash · ~$0.0006/งาน |
| PRO | งานใหญ่: ทั้งโปรเจกต์ · รวมงาน 2 ทีม | deepseek-v4-pro · ~$0.003/งาน |

## ประตูก่อนส่งงาน (7 ชั้น)

`pick_mode` → `preflight` → `tier_route` → `critic_run` → `gate_text` → `sanitize` → `deliver.sh`

_สร้างอัตโนมัติโดย `bin/team_chart.py` · 2026-11-15 12:26_
