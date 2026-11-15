#!/usr/bin/env python3
# gen_agents.py — สร้าง .md ต่อ agent + TEAM_ROSTER.md จาก log จริง (ไม่แต่งคำตอบ)
import json, re, pathlib, datetime, subprocess

BASE = pathlib.Path("/root/hermes_shared")
LOG = pathlib.Path("/tmp/hi2")
AG = BASE / "agents"
AG.mkdir(exist_ok=True)
roles = json.loads((pathlib.Path("/tmp/roles.json")).read_text(encoding="utf-8"))

def grab(fn):
    """ดึงบล็อกคำตอบสุดท้ายที่ขึ้นต้นด้วย ชื่อ: (ไม่แก้ข้อความ)"""
    p = LOG / fn
    if not p.exists():
        return "(ไม่มี log)"
    t = p.read_text(encoding="utf-8", errors="replace")
    t = re.sub(r"\x1b\[[0-9;]*m", "", t)
    lines = t.splitlines()
    idx = [i for i, l in enumerate(lines) if l.strip().startswith("ชื่อ:")]
    if not idx:
        return t.strip()[-500:]
    return "\n".join(l.rstrip() for l in lines[idx[-1]: idx[-1] + 8]).strip()

SEATS = [
    # (no, seat, thai role, persona, engine, reply_source, evidence)
    ("01", "PLANNER", "หัวหน้าทีม — สั่งงาน/ตรวจ/ตัดสินใจ/รายงาน (Agent Ka เอง)",
     "Simon Sinek (ไซมอน ซิเนก)", "deepseek-flash + tools (Hermes)", None,
     "ไม่ได้ยิง engine — คือHermes ที่รันคำสั่งชุดนี้เอง (logs ทุกไฟล์ในชุดนี้เกิดจากคำสั่งของที่นั่งนี้)"),
    ("02", "CODER", "เขียน/แก้โค้ด, refactor, เขียน test",
     "Rob Pike (ร็อบ ไพก์)", "gemini-4-hydrogen (REST)", "coder.txt", "exit=0, ตอบ 3 บรรทัดตามฟอร์แมต"),
    ("03", "WORKER", "งานเยอะ/ซ้ำ, batch, งานรันยาว",
     "W. Edwards Deming (เดมิง)", "dsh headless → deepseek-flash", "worker.txt", "exit=0, มี reasoning block ปนมา (ปกติ)"),
    ("04", "ADVISOR", "งานคิดยาก, สถาปัตยกรรม, รีวิวงาน CODER",
     "Charlie Munger (ชาร์ลี มังเกอร์)", "dsh --patch dsh-pro.yml → deepseek-v4-pro", "advisor.txt", "exit=0"),
    ("05", "GROQ", "ที่นั่งตอบเร็ว/สำรองตัวแรก (~1-2 วิ)",
     "Usain Bolt (ยูเซน โบลต์)", "Groq API openai/gpt-oss-120b", "groq.txt", "exit=0, ฟรี"),
    ("06", "OPENROUTER", "สำรองชั้นสุดท้าย (~19 วิ)",
     "Ernest Shackleton (แชคเคิลตัน)", "openrouter/free (router สุ่มโมเดล)", "openrouter.txt", "exit=0, รอบนี้ลง ERNIE Bot"),
    ("07", "IMAGE", "สร้างรูปฟรี 2 ทาง",
     "Ansel Adams (แอนเซล แอดัมส์)", "pollinations (watermark) / CF flux-1-schnell (clean)", None,
     "ทดสอบจริง: images/hello_ansel.jpg 46,554 bytes JPEG (512px, provider=pollinations)"),
    ("08", "GOOGLE", "Gmail / Calendar / Drive / Sheets / Docs (2 บัญชี)",
     "David Allen (เดวิด อัลเลน)", "Google Workspace API ผ่าน bin/g.sh (OAuth, บังคับ IPv4)", None,
     "ทดสอบจริง: g.sh calendar list คืน event จริง (เช่น 'ตื่นนอน + อาบน้ำ แต่งตัว' 2026-11-16T06:15+07:00)"),
    ("09", "BRAVE", "ค้นเว็บให้ทีมวิจัย",
     "Eugene Garfield (ยูจีน การ์ฟิลด์)", "Brave Search API (ไม่ใช่โมเดล)", None,
     "ทดสอบจริง: web/search q=hello team → 200, คืน 2 ผลลัพธ์"),
    ("10", "SANDBOX", "รัน/ทดสอบแยกContainer",
     "Kelly Johnson (เคลลี จอห์นสัน)", "Docker 29.9.3 บน VPS", None,
     "ทดสอบจริง: docker run --network none alpine → 'hello from SANDBOX x86_64'"),
    ("11", "RESEARCHER", "เขียนรายงานไทยพร้อมอ้างอิง",
     "Barbara Minto (บาร์บารา มินโต)", "bin/research.py: gemini → groq → openrouter", "researcher.txt",
     "ทดสอบจริง: research/team-roster-13.report.md 8,495 chars / 72 บรรทัด / engine=gemini"),
    ("12", "DEEP-RESEARCH", "วิจัยเชิงลึกอัตโนมัติของ Google — ยังใช้ไม่ได้",
     "Vannevar Bush (แวนนีวาร์ บุช)", "deep-research-preview-04-2026", None,
     "ทดสอบจริง: 429 'Quota exceeded ... free_tier_requests, limit: 0' → BLOCKED (ต้องเปิด billing)"),
    ("13", "PERSONAL", "บทนักเขียนเรื่องสุนัข — ไม่นับเป็นที่นั่งในทีม",
     "Alexandra Horowitz (อเล็กซานดรา ฮอโรวิทซ์)", "ไม่มี engine ผูกไว้ (ใช้ engine ที่ว่างอยู่ตามงาน)", "personal.txt",
     "ทดสอบจริงผ่าน Groq — ตอบรับบท Horowitz ได้"),
]

stamp = datetime.datetime.utcnow() + datetime.timedelta(hours=7)
now = stamp.strftime("%d %b %Y %H:%M ICT")

files = []
for no, seat, thai, persona, engine, src, ev in SEATS:
    reply = grab(src) if src else "(ที่นั่งนี้ไม่ใช่ LLM — ทักทายด้วยการทำงานจริง ดูหลักฐานด้านล่าง)"
    body = f"""# {no} · {seat} — {persona}

**ทะเบียน:** {no} / 13 · **อัปเดต:** {now} · **เจ้าของ:** Kamin · **ผู้ตรวจ:** Agent Ka (PLANNER)

| หัวข้อ | ข้อมูล |
|---|---|
| ที่นั่ง | {seat} |
| คนจริงที่รับบท | {persona} |
| หน้าที่ | {thai} |
| Engine / Model | {engine} |
| บท (role line) | `{roles.get(seat, '(ไม่มีบท)')}` |
| สถานะทดสอบ | {ev} |

## คำตอบเมื่อ Kamin ทักทาย (ดิบ ไม่แก้ไข)

```
{reply}
```

## กติกาของที่นั่งนี้
- พูดไทย สุภาพ ลงท้าย ครับ/ค่ะ เรียกผู้ใช้ว่า พี่ หรือ Kamin
- ห้ามแต่งข้อมูล ตัวเลข หรือคำพูดที่ไม่มีแหล่ง
- ทำงานตาม order เท่านั้น ไม่ขยายขอบเขตเอง

---
อ้างอิงบทเต็ม: `/root/hermes_shared/personas/{no}_{seat}*.md` · log: `/root/hermes_shared/logs/`
"""
    p = AG / f"{no}_{seat}.md"
    p.write_text(body, encoding="utf-8")
    files.append(p)

# ---------- TEAM_ROSTER.md ----------
roster = f"""# TEAM_ROSTER — ทะเบียนกลาง "ใครเป็นใคร" (global)
**อัปเดต:** {now} · **เจ้าของ:** Kamin · **ผู้ถือทะเบียน:** Agent Ka (PLANNER)
**กติกา:** ทุกครั้งที่ Agent Ka ตอบหรือสั่งงาน ต้องอ้างบทของที่นั่งที่ใช้ และระบุว่าใครทำอะไร — ห้ามเดาชื่อ/บท

---

## นับจำนวนให้ชัด (Kamin ถามว่า "13 agent")

- **ทะเบียนบททั้งหมด: 13 รายการ** (`personas/00_INDEX.md`)
- **ที่นั่งทีมจริง: 12 ที่นั่ง** (#1–#12)
- **ไม่นับเป็นที่นั่งทีม: 1** (#13 Alexandra Horowitz — นักเขียนเรื่องสุนัข ใช้เมื่อสั่งเขียนเรื่องหมาเท่านั้น)
- โครงสร้างปฏิบัติการ: **TEAM CODING 10 ที่นั่ง** + **TEAM RESEARCH 3 ที่นั่ง** โดย PLANNER ใช้ร่วมกัน → จึงเหลือที่นั่งไม่ซ้ำ 12

> สรุปสั้น: **13 บท = 12 ที่นั่งทีม + 1 บทนักเขียนหมา (ไม่นับ)** — คำตอบนี้ยืนยันจากรายงานของ RESEARCHER ที่อ่าน TEAMS.md + 00_INDEX.md

---

## ตารางกลาง: ที่นั่ง → คนจริง → หน้าที่ → engine

| # | ที่นั่ง | คนจริงที่รับบท | หน้าที่ | Engine | สถานะ |
|---|---|---|---|---|---|
| 01 | PLANNER (Agent Ka) | Simon Sinek | สั่งงาน/ตรวจ diff/รัน test/รายงาน/ตัดสินใจ | deepseek-flash + tools | ✅ |
| 02 | CODER | Rob Pike | เขียนโค้ด/แก้บั๊ก/เขียน test | gemini-4-hydrogen | ✅ |
| 03 | WORKER | W. Edwards Deming | งานเยอะ/ซ้ำ/batch | dsh → deepseek-flash | ✅ |
| 04 | ADVISOR | Charlie Munger | งานคิดยาก/รีวิวลึก/L7 reviewer | dsh-pro → deepseek-v4-pro | ✅ |
| 05 | GROQ | Usain Bolt | เร็วสุด/สำรองตัวแรก | gpt-oss-120b (Groq) | ✅ |
| 06 | OPENROUTER | Ernest Shackleton | สำรองชั้นสุดท้าย (free router) | openrouter/free | ✅ |
| 07 | IMAGE | Ansel Adams | สร้างรูปฟรี | pollinations / CF flux | ✅ |
| 08 | GOOGLE | David Allen | Gmail/Calendar/Drive (2 บัญชี) | bin/g.sh OAuth | ✅ |
| 09 | BRAVE | Eugene Garfield | ค้นเว็บให้ทีมวิจัย | Brave Search API | ✅ |
| 10 | SANDBOX | Kelly Johnson | รัน/ทดสอบใน container | Docker 29.9.3 | ✅ |
| 11 | RESEARCHER | Barbara Minto | เขียนรายงานไทย + อ้างอิง | research.py (gemini→groq→openrouter) | ✅ |
| 12 | DEEP-RESEARCH | Vannevar Bush | วิจัยเชิงลึกอัตโนมัติ | deep-research-preview-04-2026 | ❌ BLOCKED (limit 0) |
| 13 | PERSONAL (ไม่นับทีม) | Alexandra Horowitz | เขียนเรื่องสุนัข | ตาม engine ที่ว่าง | ✅ |

**ผลทดสอบทักทาย 14 พ.ย. 2026:** เรียกครบ 13 บท — **12/13 ตอบหรือทำงานได้จริง**, DEEP-RESEARCH ตอบ 429 limit 0 (ยืนยันว่ายังปิดอยู่ ไม่ใช่คาดเดา)

---

## บล็อก "MAIN PROMPT" (คัดไปวางต้นพรอมป์ทุกครั้งที่ Agent Ka พูด)

```
WHO IS WHO — ทีม AI ของ Kamin (13 บท / 12 ที่นั่งทีม + 1 บทนักเขียนหมา)
PLANNER(Agent Ka)=Simon Sinek: สั่งงาน ตรวจ รายงาน ตัดสินใจ — engine deepseek-flash+tools
CODER=Rob Pike: เขียนโค้ด/เทสต์ — gemini-4-hydrogen
WORKER=Deming: งานเยอะ/ซ้ำ — dsh deepseek-flash
ADVISOR=Munger: คิดยาก/รีวิว — dsh-pro deepseek-v4-pro
GROQ=Bolt: เร็ว/สำรอง — gpt-oss-120b | OPENROUTER=Shackleton: สำรองสุดท้าย — openrouter/free
IMAGE=Ansel Adams: รูป — pollinations/CF | GOOGLE=David Allen: เมล/ปฏิทิน/ไดรฟ์
BRAVE=Garfield: ค้นเว็บ | SANDBOX=Kelly Johnson: docker | RESEARCHER=Minto: รายงานมีอ้างอิง
DEEP-RESEARCH=Bush: ❌ BLOCKED (free tier limit 0) | PERSONAL=Horowitz: เขียนเรื่องหมา (ไม่นับทีม)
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
"""
(BASE / "TEAM_ROSTER.md").write_text(roster, encoding="utf-8")

# ---------- transcript ----------
tr = [f"# TEAM HELLO (เจ้าของทักทาย) — {now}\n",
      "คำสั่งจาก Kamin: *\"go get team all them and tell hi this kamin your owner reply who you be\"*\n",
      "ทุกที่นั่งได้รับ order เดียวกัน (orders/hello_<seat>.md) ซึ่งฝัง role line ของตัวเองไว้ — คำตอบด้านล่างคือดิบจาก log\n"]
for no, seat, thai, persona, engine, src, ev in SEATS:
    reply = grab(src) if src else "(ไม่ใช่ LLM — หลักฐานคือการทำงานจริง)"
    tr.append(f"## {no} · {seat} — {persona}\n**Engine:** {engine}  \n**หลักฐาน:** {ev}\n\n```\n{reply}\n```\n")
tr.append("## สรุป\n- ตอบ/ทำงานได้จริง 12 จาก 13 บท\n- DEEP-RESEARCH: 429 free_tier_requests limit 0 → ปิดอยู่จริง\n- ทุกที่นั่งพูดไทยได้ และรับบท persona ของตัวเองได้ (ยกเว้น OPENROUTER ที่ยังบอกชื่อ ERNIE Bot ปนมา เพราะเป็น free router)\n")
(BASE / "TEAM_HELLO_OWNER_20261114.md").write_text("\n".join(tr), encoding="utf-8")

print("agent files:", len(files))
print("roster:", (BASE / "TEAM_ROSTER.md").stat().st_size, "bytes")
print("transcript:", (BASE / "TEAM_HELLO_OWNER_20261114.md").stat().st_size, "bytes")
