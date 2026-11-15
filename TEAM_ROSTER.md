# TEAM_ROSTER — ทะเบียนกลาง "ใครเป็นใคร" (global)

> **ถอดถอนถาวร 15 พ.ย. 2026:** ที่นั่ง OPENROUTER ถูกถอดออกจากทีม (ไม่ผ่านเกณฑ์: rework 4 งาน, content ว่าง, report เพี้ยน 3 ครั้ง) — ห้ามอ้างถึงในฐานะที่นั่ง/engine ที่ใช้ได้

**อัปเดต:** 14 Nov 2026 19:05 ICT · **เจ้าของ:** Kamin · **ผู้ถือทะเบียน:** Agent Ka (PLANNER)
**กติกา:** ทุกครั้งที่ Agent Ka ตอบหรือสั่งงาน ต้องอ้างบทของที่นั่งที่ใช้ และระบุว่าใครทำอะไร — ห้ามเดาชื่อ/บท

---

> **อัปเดต 15 พ.ย. 2026:** engine ในตารางนี้เป็นข้อมูลเก่า — ให้ใช้ `TEAM_INFO.md` (สร้างจาก `bin/team_chart.py`) เป็นแหล่งจริง
> chain ปัจจุบัน: `gemini → groq → deepseek-flash` (paid) และ `deepseek-v4-pro` เฉพาะงานใหญ่ · OPENROUTER/DEEP-RESEARCH ปิดอยู่
> การแบ่งงาน: ฟรี 40% (งานเบา) / flash 60% (งานหนัก) / pro (งานทั้งโปรเจกต์ + collab 2 ทีม)

## นับจำนวนให้ชัด (Kamin ถามว่า "13 agent")

- **ทะเบียนบททั้งหมด: 13 รายการ** (PERSONAL ถูกปลด 15 พ.ย. 2026 · OPENROUTER RETIRED) (`personas/00_INDEX.md`)
- **ที่นั่งในทะเบียน: 13** (ใช้งาน 12 · OPENROUTER ปลดแล้ว)
- **ไม่นับเป็นที่นั่งทีม: 1** (#13 บทนักเขียนเรื่องสุนัข — นักเขียนเรื่องสุนัข ใช้เมื่อสั่งเขียนเรื่องหมาเท่านั้น)
- โครงสร้างปฏิบัติการ: **TEAM CODING 10 ที่นั่ง** + **TEAM RESEARCH 3 ที่นั่ง** โดย PLANNER ใช้ร่วมกัน → จึงเหลือที่นั่งไม่ซ้ำ 12

> สรุปสั้น: **14 บท = 13 ที่นั่งทีม + 1 บทนักเขียนหมา (ไม่นับ)** — คำตอบนี้ยืนยันจากรายงานของ RESEARCHER ที่อ่าน TEAMS.md + 00_INDEX.md

---

## ตารางกลาง: ที่นั่ง → คนจริง → หน้าที่ → engine

| # | ที่นั่ง | หน้าที่ | Engine (แทนชื่อคน) | สถานะ |
|---|---|---|---|---|
| 01 | PLANNER (Agent Ka) | สั่งงาน/ตรวจ diff/รัน test/รายงาน/ตัดสินใจ + งานเขียนขาย | deepseek-flash + tools | ✅ |
| 02 | CODER | เขียนโค้ด/แก้บั๊ก/เขียน test | groq/gpt-oss-120b → cer → cf → gemini | ✅ |
| 03 | WORKER | งานเยอะ/ซ้ำ/batch | groq (bulk เดิม dsh ถูกปลดจาก worker หลัก) | ✅ |
| 04 | ADVISOR | งานคิดยาก/รีวิวลึก/L7 reviewer | dsh-pro → deepseek-v4-pro | ✅ |
| 05 | GROQ | เร็วสุด/สำรองตัวแรก | groq/gpt-oss-120b | ✅ |
| 06 | OPENROUTER | — | openrouter/free | ❌ RETIRED 15 พ.ย. (FIRE LIST: rework ทั้ง 4 งาน) |
| 07 | IMAGE | สร้างรูปฟรี | pollinations / CF flux | ✅ |
| 08 | GOOGLE | Gmail/Calendar/Drive (2 บัญชี) | bin/g.sh OAuth | ✅ |
| 09 | BRAVE | ค้นเว็บให้ทีมวิจัย | Brave Search API | ✅ |
| 10 | SANDBOX | รัน/ทดสอบใน container | Docker 29.9.3 | ✅ |
| 11 | RESEARCHER | เขียนรายงานไทย + อ้างอิง | research.py (gemini→groq→cf) · HEAD LEADER | ✅ |
| 12 | DEEP-RESEARCH | วิจัยเชิงลึกอัตโนมัติ | deep-research-preview-04-2026 | ❌ BLOCKED (limit 0) |
| 14 | WRITER | เขียนข้อความขาย/พาดหัว/ข้อเสนอ | groq → gemini | ✅ |
| 13 | PERSONAL (ไม่นับทีม) | เขียนเรื่องสุนัข | ตาม engine ที่ว่าง | ✅ |

**บทเพิ่มของ Agent Ka:** `personas/14_GARY-HALBERT.md` · `personas/15_DAVID-OGILVY.md` · `personas/AGENT_KA_3VOICES.md`

**ผลทดสอบทักทาย 14 พ.ย. 2026:** เรียกครบ 13 บท — **12/13 ตอบหรือทำงานได้จริง**, DEEP-RESEARCH ตอบ 429 limit 0 (ยืนยันว่ายังปิดอยู่ ไม่ใช่คาดเดา)

---

## บล็อก "MAIN PROMPT" (คัดไปวางต้นพรอมป์ทุกครั้งที่ Agent Ka พูด)

```
WHO IS WHO — ทีม AI ของ Kamin (13 บท / 12 ที่นั่งทีม + 1 บทนักเขียนหมา)
PLANNER(Agent Ka) — deepseek-flash + tools
CODER — gemini-4-hydrogen: เขียนโค้ด/เทสต์
WORKER — groq/gpt-oss-120b: งานเยอะ/ซ้ำ
ADVISOR — dsh-pro/deepseek-v4-pro: คิดยาก/รีวิว
GROQ — groq/gpt-oss-120b (default) | OPENROUTER — RETIRED
IMAGE — pollinations/cf-flux | GOOGLE — gws-oauth
BRAVE — brave-search-api | SANDBOX — docker | RESEARCHER — gemini(research.py)
DEEP-RESEARCH — BLOCKED (free tier limit 0) | PERSONAL — per-engine (ไม่นับทีม)
กติกา: ตอบไทย · อ้างบทของที่นั่งที่ใช้ · ห้ามแต่งข้อมูล · ไม่มีคำ trigger = ตอบเองคนเดียว ไม่เรียกทีม
```

---

## ไฟล์กลางที่ต้องแนบ/อ้างทุกครั้ง

| ไฟล์ | ใช้เมื่อ |
|---|---|
| `/root/hermes_shared/TEAM_ROSTER.md` | ทะเบียนกลาง (ไฟล์นี้) — แนบเมื่อ Kamin ถามว่าใครเป็นใคร |
| `/root/hermes_shared/agents/<NN>_<SEAT>.md` | 13 ไฟล์รายคน — แนบเมื่อสั่งงานที่นั่งนั้น |
| `/root/hermes_shared/personas/` | บทเต็มของแต่ละคน (role line + น้ำเสียง + วิธีทำงาน) |
| `/root/hermes_shared/research/team-roster-13.report.md` | รายงานของ RESEARCHER ที่ตรวจทะเบียนนี้ |
| `/root/hermes_shared/TEAM_HELLO_20261114.md` | log ทักทายรอบแรก (5 engine ข้อความ) |

---

## สถานะจริง 15 พ.ย. 2026 13:30 ICT (หลัง FIRE LIST)
- **agent ที่ทำงานอยู่จริงตอนนี้: 1** = เซสชันนี้ในบท PLANNER/Agent Ka (deepseek-flash + tools) — ที่นั่งอื่นเป็น "บท" ที่เรียกเมื่อมี ORDER ไม่ใช่ process ที่รันตลอด
- **engine ที่พร้อมใช้: 4** = groq (default), gemini (วิจัย), deepseek-flash (planner), dsh-pro/dsh (deep เท่านั้น)
- **engine ที่ถูกปลด: 4** = openrouter, zai 4.7, gem, dsh (จาก worker หลัก) — บังคับที่ route.sh + handoff.sh
- **หัวหน้าทีม: 2 ตำแหน่ง** = HEAD LEADER (RESEARCHER/gemini(research.py), ตอนนี้ผูก groq) · HEAD GROUP CODING (CODER/CODER, GROQ)
- **ที่นั่งที่ไม่มี engine แล้ว: 1** = #06 OPENROUTER (ปิดถาวร)
