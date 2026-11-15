# TEAM CODING + TEAM RESEARCH — รายชื่อทีมและสิ่งที่แต่ละตัวใช้

> **ถอดถอนถาวร 15 พ.ย. 2026:** ที่นั่ง OPENROUTER ถูกถอดออกจากทีม (ไม่ผ่านเกณฑ์: rework 4 งาน, content ว่าง, report เพี้ยน 3 ครั้ง) — ห้ามอ้างถึงในฐานะที่นั่ง/engine ที่ใช้ได้

อัปเดต: 14 พ.ย. 2026 · เจ้าของ: Kamin · ตรวจสถานะสด: `/root/hermes_shared/bin/team.sh`

---

# 1) TEAM CODING (ทีมเขียนโค้ด) — 10 ที่นั่ง

| # | ชื่อ | บทบาท | ENGINE / MODEL ID | PROVIDER | ค่าใช้จ่าย | เพดาน |
|---|---|---|---|---|---|---|
| 1 | **PLANNER** | สั่งงาน, เขียน order, review diff, รัน test, commit, รายงาน | `deepseek-flash` (DeepSeek-V4.1-Flash) + tools | deepseek-official ผ่าน Hermes | $0.30 in / $1.20 out ต่อ M (off-peak $0.15/$0.60) | 1M ctx, vision |
| 2 | **CODER** | เขียน/แก้โค้ด, refactor, เขียน test | `groq/gpt-oss-120b` → `cer` → `cf` → `gemini-4-hydrogen` | Groq / Cerebras / Cloudflare / Google | **ฟรี** (free tiers) | groq 300/วัน · gemini 250/วัน |
| 3 | **WORKER** | งานเยอะ/ซ้ำ, batch, gen doc | `groq/gpt-oss-120b` (bulk; dsh ปลดจาก worker หลัก 15 พ.ย.) | Groq | **ฟรี** | 300 req/วัน |
| 4 | **ADVISOR** | งานคิดยาก, สถาปัตยกรรม, review ลึก | `deepseek-v4-pro` (V4-Pro-0813) ผ่าน `dsh --patch dsh-pro.yml` | DeepSeek + dsh | $1.32/$3.96 (peak) | 1M ctx |
| 5 | **GROQ** | งานเร็ว/สำรอง (เร็วสุด 0.7-1.6 วิ) | `openai/gpt-oss-120b` | api.groq.com (OpenAI-compatible) | **ฟรี** | 1,000 RPD, 200K tokens/วัน (รวม 14,400 req/วัน) |
| 6 | **OPENROUTER** | ~~failover ชั้นสุดท้าย~~ | **RETIRED 15 พ.ย.** (rework ทั้ง 4 งาน) | — | — | ปลดใน route.sh + handoff.sh |
| 7 | **IMAGE** | สร้างรูปฟรี 2 ทาง | `pollinations` (default) / `flux-1-schnell` (cf) | image.pollinations.ai / Cloudflare Workers AI | **ฟรี** | Pollinations rate-limited / CF 10,000 neurons/วัน (~50-200 รูป) |
| 8 | **GOOGLE** | Gmail / Calendar / Drive / Sheets / Docs | Google Workspace API ผ่าน `bin/g.sh` | OAuth (kaminsunta@gmail.com) | **ฟรี** | ตาม quota Google |
| 9 | **BRAVE** | ค้นเว็บ (สำหรับทีมวิจัย) | Brave Search API (ไม่ใช่โมเดล) | api.search.brave.com | **ฟรี** (free tier) | ตามแผน |
| 10 | **SANDBOX** | รัน/ทดสอบแยกสภาพแวดล้อม | Docker 29.9.3 (ไม่ใช่โมเดล) | VPS | **ฟรี** | — |

**โมเดลจริงที่ใช้: 4 ตัว** → `deepseek-flash`, `deepseek-v4-pro` (deep only), `gemini-4-hydrogen`, `groq/gpt-oss-120b` (+ cer/cf เป็นตัวสำรองเงื่อนไขแคบ)
**จ่ายเงินจริง: 2 ตัว** (DeepSeek flash/pro) · ที่เหลือฟรีทั้งหมด

---

# 2) TEAM RESEARCH (ทีมค้นข้อมูล) — 3 ที่นั่ง

| # | ชื่อ | บทบาท | ENGINE / MODEL ID | PROVIDER | ค่าใช้จ่าย | สถานะ |
|---|---|---|---|---|---|---|
| 1 | **PLANNER** | ตั้งคำถามวิจัย, ค้นเว็บ, คัดแหล่ง | `deepseek-flash` + `web_search` / `web_extract` + Brave | Hermes | จ่ายตามใช้ | ✅ OK |
| 2 | **RESEARCHER** | สังเคราะห์รายงานไทย + อ้างอิง | `gemini` → `groq` → `cf` (failover ในตัว `bin/research.py`) | Google / Groq / Cloudflare | **ฟรี** | ✅ OK (ทดสอบ failover 14 พ.ย.: key เสีย → groq เขียนรายงานเต็ม) |
| 3 | **DEEP-RESEARCH** | วิจัยเชิงลึกอัตโนมัติของ Google | `deep-research-preview-04-2026` (reroute จาก `deep-research-pro-preview-12-2025`) | Google API | ต้องจ่าย | ❌ **BLOCKED — free tier limit 0** |

---

# 3) กติกาการเรียกทีม (global)

| ข้อความที่มีคำ | ผลลัพธ์ |
|---|---|
| `team coding` | TEAM CODING ทำงานโค้ด/เว็บ (PLANNER เขียน order → CODER/WORKER/ADVISOR → PLANNER ตรวจ) |
| `team research` | TEAM RESEARCH ค้นข้อมูล + ทำรายงาน |
| `make image free` | IMAGE → Pollinations (ฟรี, ติด watermark) |
| `make image free no watermark` | IMAGE → Cloudflare flux (ฟรี, ไม่ติด watermark) |
| ไม่มีคำใดเลย | PLANNER (Hermes) ตอบเองคนเดียว ไม่เรียกทีม ไม่กินโควตา |

- `need_data: <คำถาม>` ใน order = TEAM CODING ขอข้อมูลจาก TEAM RESEARCH ก่อนเขียนโค้ด (ห้ามเดา API เอง)
- TEAM RESEARCH ไม่มีข้อมูล → ต้องตอบ "ไม่พบข้อมูล" ห้ามแต่ง

---

# 4) Failover chains

- `gemini` → `groq` → `cf` (ฟรี 3 ชั้น)
- `dsh` → `dsh-pro` (จ่าย)
- `kind: free` ใน order = Groq ตรง ๆ (ไม่แตะโควตา Gemini)

---

# 5) สถานะระบบล่าสุด (14 พ.ย. 2026)

- dsh **0.2.2-rc.1** · Node **v24.22.3** · Docker **29.9.3** · Python **3.12.3**
- คีย์ใน `/root/.hermes/.env`: `DEEPSEEK_API_KEY`, `GEMINI_API_KEY`, `GROQ_API_KEY`, `OPENROUTER_API_KEY`, `BRAVE_API_KEY`, `CF_ACCOUNT_ID`, `CF_API_TOKEN`, `GROQ_MODEL`, `OPENROUTER_MODEL`
- ดิสก์: ว่าง **17 GB** (ใช้ 53%) · `data/` 28 KB · `research/` 52 KB · `images/` 552 KB
- ต้นทุนจริง: **~$0.40/เดือน** (DeepSeek) + VPS $3/เดือน = **$0.23/วัน**

---

# 6) ไฟล์ในระบบ

| ไฟล์ | หน้าที่ |
|---|---|
| `bin/team.sh` | ตรวจสถานะทั้ง 2 ทีม |
| `bin/route.sh` | เลือก engine + failover ตาม header `engine:` / `kind:` |
| `bin/handoff.sh` | รัน engine (gemini/groq/openrouter/dsh/dsh-pro) + timeout + log |
| `bin/gemini.py` | REST wrapper ของ Gemini (เลี่ยง CLI streaming ที่พังบน VPS) |
| `bin/research.py` | สังเคราะห์รายงานจาก digest (RESEARCHER) |
| `bin/imagen.py` | สร้างรูป (pollinations / cf) |
| `orders/TASK_TEMPLATE.md` | เทมเพลต order (Goal / Acceptance / ห้ามทำ / Output) |
| `data/`, `research/`, `images/`, `logs/` | ข้อมูลดิบ / รายงาน / รูป / log |

---

# 6) งานอัตโนมัติเช้า (cron, เวลาไทย)

| เวลา | Job ID | ทำอะไร | ส่งไป |
|---|---|---|---|
| 08:00 ทุกวัน | `7a5f65da513c` | World Impact Daily Brief (TH) — ข่าวโลกที่กระทบตลาด | #new-agent |
| 08:40 ทุกวัน | `420badad0f3c` | Morning Research Follow-up — เลือก 1 ข่าวที่กระทบคนไทยชัดสุด, ค้นเว็บจริง, เขียนรายงานด้วย `bin/research.py`, โพสต์สรุป + ที่อยู่ไฟล์เต็ม | #new-agent |

- job 08:40 ใช้ `context_from=7a5f65da513c` → ได้เนื้อข่าวเช้าเข้ามาเอง, `timezone=Asia/Bangkok`
- **ไม่เก็บไฟล์** (กติกา Kamin 14 พ.ย.): รอบเช้าใช้ scratch ใน `/tmp` แล้วลบจบในรอบเดียว — ผลลัพธ์อยู่บน Discord อย่างเดียว ไม่มี .md ค้าง ไม่เขียน memory ไม่มี index/DB ใด ๆ
- ถ้าอยากได้หลายเรื่องต่อวัน: พิมพ์ `team research <หัวข้อ>` เอง ระบบเดียวกัน

---

# 7) PERSONA ของทุกที่นั่ง (คนจริง 1 คน = 1 บท)

ไฟล์บทเต็ม: `/root/hermes_shared/personas/` (host) · สำเนา `/root/.hermes/personas/`
ใช้งาน: วางบรรทัด `role line` ลงใน prompt แล้วแนบไฟล์บททั้งไฟล์

| ที่นั่ง | บทเป็นคนจริง | ทำไมคนนี้ | ไฟล์ |
|---|---|---|---|
| PLANNER / HEAD | **Simon PLANNER** | WHY ก่อน, infinite game, servant leadership — ผู้นำที่ทำให้คนอื่นกล้าคิด | `01_PLANNER_SIMON-SINEK.md` |
| CODER | **CODER (gemini-4-hydrogen)** | โค้ดที่ง่ายที่สุดที่ทำงานได้; ผู้ร่วมสร้าง Go/UTF-8 | `02_CODER_ROB-PIKE.md` |
| WORKER | **W. Edwards WORKER (groq/gpt-oss-120b)** | งานซ้ำต้องวัด variance; ระบบ PDCA | `03_WORKER_DEMING.md` |
| ADVISOR | **Charlie ADVISOR (dsh-pro)** | inversion + mental models, ตัดสินด้วย base rate | `04_ADVISOR_MUNGER.md` |
| GROQ | **GROQ (groq/gpt-oss-120b)** | เร็วเพราะผ่อนคลายและเตรียมชัด | `05_GROQ_USAIN-BOLT.md` |
| OPENROUTER | **OPENROUTER (RETIRED)** | แผนสำรอง = ความรับผิดชอบ; พาทุกคนกลับบ้าน | `06_OPENROUTER_SHACKLETON.md` |
| IMAGE | **IMAGE (pollinations/cf-flux)** | แสงและองค์ประกอบ; Zone System | `07_IMAGE_ANSEL-ADAMS.md` |
| GOOGLE | **GOOGLE (gws-oauth)** | GTD: capture→clarify→calendar | `08_GOOGLE_DAVID-ALLEN.md` |
| BRAVE | **BRAVE (brave-search-api)** | คุณภาพแหล่งตัดสินที่การอ้างอิงย้อนกลับ (SCI) | `09_BRAVE_EUGENE-GARFIELD.md` |
| SANDBOX | **SANDBOX (docker)** | Skunk Works: ทดสอบในกล่องแยกก่อนแตะของจริง | `10_SANDBOX_KELLY-JOHNSON.md` |
| RESEARCHER | **Barbara RESEARCHER** | Pyramid Principle: สรุปก่อน หลักฐานตาม | `11_RESEARCHER_BARBARA-MINTO.md` |
| DEEP-RESEARCH | **DEEP-RESEARCH (BLOCKED)** | Memex / "As We May Think" — การเชื่อมโยงคือความรู้ | `12_DEEP-RESEARCH_VANNEVAR-BUSH.md` |

**ลำดับชั้น:** Head = Simon PLANNER · Research lead = Barbara RESEARCHER · Coding lead = CODER (gemini-4-hydrogen)
**กติการ่วม:** พูดไทย สุภาพ ลงท้าย "ครับ" เรียกผู้ใช้ว่า "พี่" · ห้ามแต่งข้อมูล · ปิดด้วยคำถามเดียวเฉพาะ PLANNER/RESEARCHER
