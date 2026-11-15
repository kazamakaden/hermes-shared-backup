# TEAM & TOOL INVENTORY — รายงานเต็ม (14 พ.ย. 2026)

> **ถอดถอนถาวร 15 พ.ย. 2026:** ที่นั่ง OPENROUTER ถูกถอดออกจากทีม (ไม่ผ่านเกณฑ์: rework 4 งาน, content ว่าง, report เพี้ยน 3 ครั้ง) — ห้ามอ้างถึงในฐานะที่นั่ง/engine ที่ใช้ได้

**เจ้าของ:** Kamin · **ผู้จัดทำ:** Agent Ka + RESEARCHER · **หลักฐาน:** `logs/capability_probe_20261114-224510.md`, `APPOINTMENTS.md`, `ENGINE_MATRIX.md`, `HIRING_LIST.md`

---

## 1) ทดสอบซ้ำ "พนักงานใหม่" ด้วยงาน 5 ด้าน (11 คะแนน)

| Engine | เขียนโค้ด | JSON | ทำตามกฎ | สรุปสั้น | หาบั๊ก | รวม |
|---|---|---|---|---|---|---|
| **cer** (Cerebras gpt-oss-120b) | 3/3 | **3/3** | 2/3 | 0/1 | 1/1 | **9/11** |
| **cf** (Cloudflare Llama 3.3 70B) | 3/3 | 0/3 | 2/3 | 0/1 | 1/1 | 6/11 |
| **zai** (GLM-4.5-Flash) | 3/3 | 0/3 | 2/3 | 0/1 | 1/1 | 6/11 |

**อ่านผล:** ทั้งสามเขียนโค้ดง่ายได้และหาบั๊กง่ายได้ · **cer เป็นตัวเดียวที่คืน JSON ถูกต้อง** · ทุกตัวตก "สรุปสั้น" เพราะใส่คำอังกฤษปน (กฎห้ามอักษรอังกฤษ) · ทุกตัวเสีย 1 คะแนนเรื่อง "กฎ" เพราะใส่บรรทัดเกินที่กำหนด
⇒ **cer = ตัวที่ใช้งานได้กว้างที่สุดในสามตัว** · cf/zai = ใช้ด้านเดียวตามบท

## 2) รายชื่อทีมทั้งหมด (ตอนนี้)

### 2.1 ที่นั่ง (registry) — 14 บท
PLANNER(Agent Ka) · CODER · WORKER · ADVISOR · GROQ · OPENROUTER · IMAGE · GOOGLE · BRAVE · SANDBOX · RESEARCHER · DEEP-RESEARCH · WRITER · PERSONAL(ไม่นับทีม)

### 2.2 Engine ที่จ้างอยู่จริง — 9 config (ฟรี 6)
| Engine | สถานะ | เก่งอะไร |
|---|---|---|
| deepseek-flash | จ่าย (~$0.16/เดือน) | Agent Ka: สั่งงาน/ตรวจ/รายงาน |
| deepseek-v4-pro (dsh-pro) | จ่าย | **ลึกสุด 84%** · HEAD LEADER engine |
| gemini-4-hydrogen | ฟรี 20/วัน | RESEARCHER เขียนรายงาน |
| groq gpt-oss-120b | ฟรี 1,000 RPD | **ครบทุกด้าน 14/14** · HEAD CODING engine |
| cf Llama 3.3 70B | ฟรี 10k neurons/วัน | เขียนโค้ด |
| cer Cerebras gpt-oss-120b | ฟรี | โค้ด + JSON |
| zai GLM-4.5-Flash | ฟรี | JSON (variable) |
| openrouter | ฟรี 50 RPD | สำรองงานสั้น |
| dsh (deepseek-flash ผ่าน CLI) | จ่ายถูก | งานปริมาณ/แก้โค้ด |

### 2.3 หัวหน้า (แต่งตั้งแล้ว)
- **HEAD LEADER = RESEARCHER (RESEARCHER)** บน dsh-pro
- **HEAD GROUP CODING = CODER (Pike)** บน groq
- **HEAD GROUP RESEARCH = Agent Ka** (PLANNER voice)

## 3) ใครถูก "ปลด/ไม่จ้าง" และเพราะอะไร — 9 ราย

| ราย | เหตุผล |
|---|---|
| **glm-4.7-flash** (โมเดล) | คืนคำตอบว่างทุกครั้ง (overload) → ปลด ใช้ 4.5 แทน |
| **HuggingFace Inference Providers** | Free = ไม่มีเครดิต · PRO $9/เดือนได้เครดิต $2 (ขาดทุน 4.5 เท่า) |
| **Mistral free tier** | ตัด API ออกจากแผนฟรีตั้งแต่ ~5 พ.ย. 2026 · ต้องเปิด billing |
| **SambaNova Cloud** | ถอดจากรายชื่อฟรี 23 ก.ย. 2026 · console บังคับผูกบัตร |
| **Cohere trial** | ห้ามใช้ production/เชิงพาณิชย์ |
| **NVIDIA NIM** | ห้ามใช้ production |
| **Fireworks** | เครดิต $1 ครั้งเดียว = ไม่ฟรีต่อเนื่อง |
| **OpenCode Zen** | โมเดลฟรีต้องใช้ผ่าน client + ใส่ข้อมูลจ่ายเงิน |
| **GitHub Models** | ปิดบริการ 30 ก.ค. 2026 |

## 4) นับเครื่องมือ/สกิล/ปลั๊กอิน/MCP

| ประเภท | จำนวน | รายละเอียด |
|---|---|---|
| **Agent cards** (`agents/*.md`) | **19** | 14 ที่นั่ง + 2 หัวหน้า + 3 พนักงานใหม่ (E_CF, E_CER, E_ZAI) |
| **Skills** (`SKILL.md`) | **77** | อยู่ใน 15 หมวด (productivity, research, devops, creative, meta ฯลฯ) |
| **Plugins** | **0** | ยังไม่ได้ติดตั้ง |
| **MCP servers** | **3** | `supabase` · `context7` · `deepwiki` |
| **Engine scripts** (`bin/*.py`) | 9 | gemini, research, imagen, check_output, check_header, order_log, quota_guard, cf/zai/cerebras engines |
| **Team scripts** (`bin/*.sh`) | 8 | handoff, route, team, b2b, daily_battery, g, nlm, nlm_import |
| **Research reports** | 18 | 334 KB รวม |

## 5) กฎใหม่ที่ตั้งเป็น global: การวิจัยต้องใช้ NotebookLM

**คำสั่ง Kamin:** "set research must use notebooklm too for better data"
**ติดตั้งแล้วใน `AGENTS.md` (2 ไฟล์):** งานวิจัยทุกชิ้นต้อง (1) ค้นเว็บ ≥3 แหล่ง → (2) ป้อนเข้า **NotebookLM** ผ่าน `bin/nlm.sh` เพื่ออ่าน/ตรวจแหล่ง → (3) เขียนรายงานด้วย `bin/research.py` โดยอ้างทั้งเว็บและ NotebookLM
**เครื่องมือที่มีอยู่:** `bin/nlm.sh` (382B) · `bin/nlm_import.sh` (1,742B) — ใช้ venv `/root/.local/venvs/nlm`, $0
**หมายเหตุ:** NotebookLM ใช้เป็น "ผู้อ่านที่สอง" ไม่ใช่搜索引擎 — ต้องมี digest จากเราก่อน (ตรงกับ skill deep-research)

## 6) สรุปตัวเลขสุดท้าย

- **ที่นั่ง 14** · **จ้างจริง 9 engine (ฟรี 6)** · **ปลด/ไม่จ้าง 9** · **หัวหน้า 2**
- **สกิล 77** · **MCP 3** · **ปลั๊กอิน 0** · **agent cards 19**
- **รายงานวิจัย 18 ฉบับ** · **ค่าใช้จ่ายจริง ~$0.16/เดือน** + VPS $3
