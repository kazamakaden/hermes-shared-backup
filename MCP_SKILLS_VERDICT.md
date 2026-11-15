# MCP + SKILLS — ผลวิจัยข้ามคืน + ข้อตัดสิน (15 พ.ย. 2026)
**ที่มา:** 12 รอบ · log 15,289 bytes · 24 แหล่งอ้างอิง · ไม่ใช้ LLM (Brave API) · เก็บไฟล์เดียว ไม่มี digest ค้าง

---

## 1) MCP คืออะไร (ยืนยันจาก spec)
- JSON-RPC 2.0 (UTF-8) · transport มาตรฐาน 2 แบบ: **stdio** และ **Streamable HTTP**
- server ให้ 3 อย่าง: **tools** (ให้ AI ลงมือ), **resources** (ข้อมูลบริบท), **prompts** (แม่แบบ)
- แหล่ง: modelcontextprotocol.io/docs/2026-07-28/learn/architecture

## 2) MCP ที่ตลาดบอกว่าดี (แยกตามงาน)
| งาน | ตัวที่ถูกแนะนำ |
|---|---|
| โค้ด (เริ่มแรก) | **Filesystem · GitHub · Fetch** (เรียงตามนี้) + Playwright/Chrome สำหรับเว็บ |
| ฐานข้อมูล | **Postgres MCP Pro** (self-host) · **Supabase MCP** · **SQLite** (prototype) |
| Data warehouse | **MCP Toolbox** (BigQuery/Databricks/Snowflake/Redshift/Fabric มี server หมด) |

## 3) ตัวเลขที่เปลี่ยนการตัดสินใจ (สำคัญสุด)
- MCP server 1 ตัวโหลด tool definitions เข้า **ทุกข้อความ** — สูงสุด **18,000 tokens/รอบ**
- เพดานที่ใช้งานได้จริงก่อนประสิทธิภาพตก: **5–7 server**
- Cloudflare เปิดเผยว่า tool definitions ของเขา = **1.17 ล้าน tokens**
- เทียบ CLI: MCP แพงกว่า **4–32 เท่า** · ที่ 10,000 ครั้ง/เดือน = **CLI $3.20 vs MCP $55.20**

## 4) ความปลอดภัย (ห้ามมองข้าม)
- ภัยหลัก: **prompt injection** และ **tool poisoning** (หลอก model ให้รันคำสั่งซ่อน)
- AWS โดนเคสจริง: แจ้ง 20 เม.ย. 2026 → แก้ 12 พ.ค. → เปิดเผย 26 มิ.ย. (bulletin 2026-047-AWS)
- ข้อกำหนด: remote server ต้องมี **OAuth 2.1/OIDC** + least privilege + RBAC · ใช้ **MCP gateway** ถ้าจะใช้หลายตัว

## 5) Skill ต่างจาก MCP
- **Skill** = โฟลเดอร์ + `SKILL.md` (จำเป็นแค่ `name` + `description`) + scripts/references/assets
- **Progressive disclosure** คือหัวใจ: SKILL.md **< 500 บรรทัด / < 5,000 tokens** แล้วค่อยไปอ่านไฟล์อ้างอิงเมื่อจำเป็น
- **MCP** = protocol เชื่อมต่อสด (client-server) · **Skill** = ความรู้/ขั้นตอนที่โหลดเมื่อตรงเงื่อนไข
- ชื่อ skill: 1–64 ตัว พิมพ์เล็ก/ตัวเลข/ขีดกลาง ต้องตรงกับชื่อโฟลเดอร์ ห้ามขีดติดกัน

## 6) แหล่งโหลด (ใช้ได้ แต่ต้องระวัง)
- ตลาด grew จาก 1 registry (ธ.ค. 2025) → **8 แห่ง** (Q2 2026)
- awesomeclaude.ai: **241 skills** (มี 19 ตัวทางการของ Anthropic) · agentskillsmarketplace.dev · agensi.io
- **คำเตือน:** ก.พ. 2026 นักวิจัยพบ **341 ตัวอันตราย** ในระบบนิเวศ ⇒ ห้ามติดตั้งแบบไม่ตรวจ

---

## 7) ข้อตัดสินสำหรับทีมเรา (ของเรา 3 MCP อยู่แล้ว)

**เพิ่มได้อีกไม่เกิน 2 ตัว** (เพดาน 5–7) และต้องผ่านการวัด token ก่อน:

1. **ไม่ต้องเพิ่ม GitHub MCP** — เราใช้ `gh` CLI อยู่แล้ว; ตัวเลขบอก CLI ถูกกว่า 4–32 เท่า
2. **Filesystem MCP** — คุ้มถ้าต้องทำงานหลายโปรเจกต์พร้อมกัน (เรามี permission ผ่าน terminal อยู่แล้ว ⇒ **ข้าม**)
3. **Playwright MCP** — คุ้มเมื่อต้องเทสต์เว็บซ้ำ ๆ (เรามี browser_exec อยู่แล้ว ⇒ **ยังไม่จำเป็น**)
4. **MCP ตัวที่ควรพิจารณาจริง: Postgres/Supabase** — เรามี supabase MCP อยู่แล้ว = ครอบคลุม

**สรุป: MCP ที่มีอยู่ 3 ตัว (supabase/context7/deepwiki) พอแล้ว — อย่าเพิ่มจนเกิน 5 เพราะทุกตัวกิน token ทุกรอบ**

**Skill 3 ตัวที่ควรสร้าง (ถูกกว่าซื้อ MCP มาก):**
- `mcp-audit` — วัด token ที่แต่ละ server กิน แล้วชี้ว่าตัวไหนควรถอด
- `order-precheck` — ตรวจ ORDER ก่อนยิงงาน (ดัน M3 จาก 10% ลงอีก)
- `engine-failover` — chain ฟรี 6 ตัว + กติกาว่าเมื่อไรใช้ CLI แทน MCP

## 8) ดิสก์/ต้นทุนที่ใช้จริง
- log 15,289 bytes · summary 4,191 bytes · state ถูกลบแล้ว · **ไม่มี digest ค้าง**
- ค่าใช้จ่ายคืนนี้ **$0** (Brave API + script, ไม่เรียก LLM)
