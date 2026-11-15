# งานค้าง (Pending) — อัปเดตล่าสุด 2026-11-12

Kamin สั่งเลื่อนออกไป ("later / soon") — อย่าทำเองโดยไม่ถามซ้ำ แต่ถ้าเขาเปิดเรื่อง Supabase อีก ให้เริ่มจากสองข้อนี้ทันที

---

## 1. Supabase project `AFT nexgen cloud` — หยุดชั่วคราว (INACTIVE)

- ref: `plsevkiwvivrqjjuuvgn` · region `ap-southeast-1` · Postgres 17.6.1.141
- สถานะ: `INACTIVE` (ถูก pause เพราะไม่มีคนใช้) → `list_tables` / `execute_sql` ล้มด้วย
  `"Database is possibly not accessible at the moment"`
- **ผลข้างเคียงถ้า restore: เริ่มคิดค่า compute อีกครั้ง** → ต้องขออนุญาต Kamin ทุกครั้งก่อน restore
- วิธีทำเมื่อได้รับอนุญาต:
  - MCP: `mcp__supabase__restore_project` (project_id = `plsevkiwvivrqjjuuvgn`)
  - หรือ dashboard: https://supabase.com/dashboard/project/plsevkiwvivrqjjuuvgn
- หลัง restore: รอ 1–2 นาที แล้วทดสอบ `list_tables(schemas=["public"])` ก่อนรายงานว่าใช้ได้
- Kamin บอกว่าเป็นโปรเจกต์เก่า — **ห้ามสรุปว่าเสร็จ** ถ้ายังไม่เห็นผลจาก tool จริง

## 2. Rotate Supabase PAT

- Token ใน `/root/.hermes/.env` (`SUPABASE_ACCESS_TOKEN=***`) คือตัวเดียวกับที่เคยพิมพ์ในแชท Discord → ถือว่า leaked
- ขั้นตอน: สร้าง token ใหม่ที่ https://supabase.com/dashboard/account/tokens → แทนที่บรรทัดเดิมใน `.env` (perms 600) → `/reload-mcp` (ไม่ต้อง restart gateway)
- ห้ามให้ token ผ่านแชท: ถ้าเขาพิมพ์มาเอง ให้เตือนให้ revoke แล้วทำใหม่
- Backup เดิมอยู่ที่ `/root/.hermes/.env.bak.20261112T224222Z` (มี token เก่าอยู่ในนั้น — ลบได้เมื่อ rotate เสร็จ)

## 3. semgrep + globalping — OAuth ค้าง (ต้อง tunnel กลับ 127.0.0.1)

- semgrep: tunnel `ssh -L 41855:127.0.0.1:41855 root@<vps>` แล้วเปิด login.semgrep.dev URL ที่ส่งไปแล้ว
- globalping: tunnel `ssh -L 34397:127.0.0.1:34397 root@<vps>` แล้วเปิด mcp.globalping.dev URL ที่ส่งไปแล้ว
- ถ้า URL หมดอายุ: `manage_connections(action="install", connectors=[{"name":"semgrep","mcp":true}])` ใหม่เพื่อขอ URL สด

---

## สถานะ MCP ที่ใช้งานได้แล้ว (ณ วันนี้)

| MCP | สถานะ | ทดสอบแล้ว |
|---|---|---|
| supabase | ✅ 36 tools | list_projects คืน 1 โปรเจกต์ (403 หายแล้ว) |
| context7 | ✅ 6 tools | resolve + query_docs คืน SQL จริง |
| deepwiki | ✅ 7 tools | อ่าน wiki ของ NousResearch/hermes-agent ได้ |
| sentry_mcp | ✅ | find_organizations → org `kaminsunta` |
| cloudflare_mcp | ✅ ต่อได้ แต่ 0 zones | GET /accounts ได้ 1 account |
