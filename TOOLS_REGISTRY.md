# TOOLS REGISTRY — ทำงานต่อได้แม้ไม่มี MCP (15 พ.ย. 2026)

## หลักคิด
MCP แต่ละตัวโหลด tool definitions เข้า **ทุกข้อความ** (สูงสุด 18,000 tokens/รอบ/ตัว)
เป้าหมาย: เก็บความสามารถไว้ แต่ย้ายไปเป็น **สคริปต์ในเครื่อง** ที่เรียกเมื่อใช้ ไม่กิน token ตอนไม่ใช้

## ตารางแทนที่ (ทดสอบแล้วจริง)

| MCP เดิม | แทนด้วย | คำสั่ง | ทดสอบ |
|---|---|---|---|
| `context7` (เอกสารไลบรารี) | `bin/docs_local.py` | `python3 bin/docs_local.py "fastapi dependency injection"` | ✅ 2,233 bytes · เนื้อหาจริง |
| `deepwiki` (ถามเรื่อง repo) | `bin/repo_local.py` | `python3 bin/repo_local.py modelcontextprotocol/servers` | ✅ 11,019 bytes (README+ไฟล์) |
| `supabase` (ฐานข้อมูล) | `bin/db_local.py` | `python3 bin/db_local.py projects` | ✅ คืน project list ผ่าน Management API |
| — | `terminal` + `curl` + `gh` | งาน shell ทั้งหมด | ใช้อยู่แล้ว |

## ที่เก็บข้อมูล (KB) — คุมขนาด
- `kb/docs/<slug>.md` — แคชเอกสาร · **เพดาน 60KB/ไฟล์ · รวม ≤5MB** (ลบเก่าสุดอัตโนมัติ)
- `kb/repo/<owner>__<repo>.md` — README + รายชื่อไฟล์ · **เพดาน 80KB/repo** · **ไม่ clone repo** (ไม่กินดิสก์)
- ปัจจุบันใช้จริง **28KB** ทั้งหมด

## ข้อมูล Supabase
- โปรเจกต์ `plsevkiwvivrqjjuuvgn` (AFT nexgen cloud) · **INACTIVE** · region ap-southeast-1
- ข้อมูลยังอยู่ที่ Supabase ไม่ถูกลบเมื่อถอด MCP — เข้าถึงได้ด้วย `SUPABASE_ACCESS_TOKEN` (มีใน .env แล้ว)
- ถ้าจะปลุกโปรเจกต์: `python3 bin/db_local.py projects` แล้วใช้ dashboard/SQL ตามปกติ

## วิธีทำงานหลังถอด MCP
1. ต้องการความรู้ไลบรารี → `docs_local.py` (แคชซ้ำได้ ไม่ต้องค้นใหม่)
2. ต้องการเข้าใจ repo → `repo_local.py` (อ่าน README/โครงสร้าง ไม่ clone)
3. ต้องการข้อมูล DB → `db_local.py` (Management API) หรือ REST/SQL ตรง
4. งาน filesystem/git/GitHub → `terminal`, `gh`, `git` (ถูกกว่า MCP 4–32 เท่า)
5. งานเบราว์เซอร์/เว็บ → `browser_exec`, `web_extract`

## ค่าใช้จ่าย token (ประมาณ)
MCP 3 ตัว = **49 tools** (supabase 36 · deepwiki 7 · context7 6)
ประมาณ 600 ตัวอักษร/สคีมา → ~29,400 ตัวอักษร ≈ **~7,300 tokens ต่อรอบ** ที่จ่ายฟรีทุกครั้งแม้ไม่ได้ใช้
(*ตัวเลขนี้เป็นการประมาณจากการนับ tool ไม่ใช่การวัด byte ของสคีมาทั้งก้อน*)
