# SQL (PostgreSQL 16 + SQLite) — มาตรฐานการเขียนโค้ด (ทีม Agent Ka)

> สร้างโดย engine `groq` · 2026-11-15 15:02 · ใช้กับ bin/gen_code.py

## 1) เวอร์ชันที่ล็อก — ระบุเวอร์ชันและเครื่องมือมาตรฐาน (build/test/lint)

| รายการ | เวอร์ชัน |
|--------|----------|
| PostgreSQL | 16.x |
| SQLite | 3.45.x |
| pg_dump / pg_restore | มาพร้อม PostgreSQL 16 |
| Docker (สำหรับสภาพแวดล้อม) | 24.0+ |
| build tool (Make) | 4.4+ |
| test runner | **pgTAP** (v1.2.0) + **sqlite‑tcl** (v3.34.0) |
| lint/format | **SQLFluff** (v2.4.0) – dialect `postgres` / `sqlite` |
| schema migration | **sqitch** (v1.2.0) – target `postgres` + `sqlite` |

*Dockerfile* ควรระบุ tag ที่แน่นอน เช่น `postgres:16-alpine` และ `nouchka/sqlite3:3.45`.

---

## 2) กติกาบังคับ — 5‑8 ข้อ ที่ห้าม/ต้องทำ

1. **ห้าม** ใช้ `SELECT *` ใน production query; ต้องระบุคอลัมน์อย่างชัดเจน.  
2. **ต้อง** ใช้ snake_case สำหรับชื่อ table, column, constraint, index.  
3. **ห้าม** ใช้ `VARCHAR` โดยไม่มีความยาว; ต้องระบุ `VARCHAR(n)` หรือใช้ `TEXT` หากความยาวไม่จำกัด.  
4. **ต้อง** จัดการข้อผิดพลาดด้วย `EXCEPTION` (PostgreSQL) หรือ `RAISE` (SQLite) และบันทึกลงตาราง `error_log` พร้อม `error_code`, `error_message`, `stack_trace`.  
5. **ห้าม** ใส่ค่า hard‑coded credentials หรือ path ในสคริปต์ SQL; ใช้ `pgcrypto` หรือ `sqlite3_key` สำหรับ encryption.  
6. **ต้อง** ใช้ `BEGIN … COMMIT` หรือ `SAVEPOINT` เพื่อทำ transaction ที่เป็น atomic; อย่าปล่อย autocommit เปิดนานเกินไป.  
7. **ห้าม** สร้าง index บน column ที่มี cardinality ต่ำกว่า 5% ของ row count; ตรวจสอบด้วย `pg_stats` ก่อนสร้าง.  
8. **ต้อง** ทุก DDL ต้องผ่าน migration tool (sqitch) และต้องมี comment อธิบายเหตุผลของการเปลี่ยนแปลง.

---

## 3) โครงสร้างโปรเจกต์ — โฟลเดอร์/ไฟล์มาตรฐาน พร้อมหน้าที่สั้น ๆ

```
/sql-project
│
├─ src/
│   ├─ migrations/          # sqitch migration scripts (deploy, revert, verify)
│   ├─ functions/           # user‑defined functions / procedures (PostgreSQL)
│   ├─ views/               # materialized / normal views
│   ├─ triggers/            # trigger definitions
│   └─ seed/                # initial data seeding (INSERT scripts)
│
├─ tests/
│   ├─ tap/                 # pgTAP test files (*.tap)
│   └─ sqlite/              # sqlite‑tcl test suites
│
├─ docs/
│   └─ schema.md            # schema overview, ER diagram reference
│
├─ .sqlfluff                # configuration for lint/format
├─ Makefile                 # build / test / lint shortcuts
├─ Dockerfile               # build image with PostgreSQL 16 & SQLite
└─ sqitch.conf              # sqitch configuration (targets)
```

---

## 4) การจัดการข้อผิดพลาด — วิธีที่ถูกของภาษานี้ 1 วิธีหลัก + ตัวอย่างรูปแบบ (pseudo หรือสั้น)

**หลักการ:** ใช้ block `EXCEPTION` (PostgreSQL) หรือ `RAISE` (SQLite) เพื่อจับข้อผิดพลาดทั้งหมด, บันทึกลงตาราง `error_log`, แล้ว re‑raise หรือทำ rollback ตามความต้องการ

**Pseudo‑code (PostgreSQL):**

```sql
DO $$
BEGIN
    INSERT INTO orders (customer_id, total) VALUES (123, 250);
EXCEPTION WHEN OTHERS THEN
    INSERT INTO error_log (error_code, error_message, raised_at)
    VALUES (SQLSTATE, SQLERRM, now());
    RAISE;  -- optional: re‑throw เพื่อให้ caller รู้ว่าเกิด error
END;
$$;
```

**Pseudo‑code (SQLite):** (ใช้ `RAISE` ภายใน trigger)

```sql
CREATE TRIGGER trg_check_balance
BEFORE INSERT ON transactions
FOR EACH ROW
BEGIN
    SELECT CASE
        WHEN (SELECT balance FROM accounts WHERE id = NEW.account_id) < NEW.amount
        THEN RAISE(ABORT, 'Insufficient balance')
    END;
END;
```

---

## 5) เทสต์ — เฟรมเวิร์กที่ใช้ + ข้อกำหนดขั้นต่ำ (จำนวนเคส/สิ่งที่ต้องครอบ)

| ส่วน | เฟรมเวิร์ก | ข้อกำหนดขั้นต่ำ |
|------|------------|-------------------|
| Unit test (SQL functions / procedures) | **pgTAP** | ≥ 30 test cases, ครอบทุกฟังก์ชันอย่างน้อย 1 case + edge case |
| Integration test (migration + seed) | **sqitch test** + **pgTAP** | ตรวจสอบว่า `sqitch deploy` สำเร็จ, schema version ตรง, ข้อมูล seed มี record ≥ 10 |
| SQLite compatibility test | **sqlite‑tcl** | รันทั้งหมด ≥ 20 test suites, ตรวจสอบว่า query ที่เขียนด้วย ANSI‑SQL ทำงานโดยไม่มี error |
| Performance regression | **pgBench** (optional) | ต้องมี benchmark baseline และตรวจสอบว่าเวลา query ไม่เพิ่ม > 20% หลังการเปลี่ยนแปลง |

ทุก test ต้องทำงานอัตโนมัติผ่าน `make test` และต้องผ่านใน CI (GitHub Actions / GitLab CI).

---

## 6) คุณภาพโค้ด — lint/format/type‑check ที่ต้องผ่านก่อน merge

| ขั้นตอน | เครื่องมือ | เกณฑ์ |
|---------|------------|-------|
| Syntax & style lint | **SQLFluff** (dialect `postgres` + `sqlite`) | `sqlfluff lint` ต้องคืนค่า 0 warning / error |
| Auto‑format | **SQLFluff** (`sqlfluff fix`) | ไฟล์ต้องถูก format ตาม `.sqlfluff` config |
| Static analysis | **pg_hint_plan** (optional) | ตรวจสอบว่าไม่มี hint ที่ขัดแย้งกับ optimizer |
| Migration consistency | **sqitch verify** | ทุก migration ต้องตรวจสอบว่า `verify` script ผ่าน |
| Code review checklist | GitHub PR template | ผู้ reviewer ต้องยืนยันว่าตรงตาม checklist (หัวข้อ 7) |

CI pipeline จะหยุดเมื่อ lint หรือ test ใดล้มเหลว.

---

## 7) เช็คลิสต์ก่อนส่งงาน — 6 ข้อ เป็น checkbox

- [ ] เวอร์ชันของ PostgreSQL, SQLite, และเครื่องมือทั้งหมดตรงกับที่ระบุในหัวข้อ 1  
- [ ] ปฏิบัติตามกติกาบังคับทั้งหมด (หัวข้อ 2) ไม่มี `SELECT *` หรือ hard‑coded credentials  
- [ ] โครงสร้างโฟลเดอร์และไฟล์ตามมาตรฐาน (หัวข้อ 3) ไม่มีไฟล์ซ้ำหรือไฟล์ที่ไม่ได้ใช้  
- [ ] ทุกฟังก์ชัน/trigger มีการจัดการข้อผิดพลาดตามวิธีหลัก (หัวข้อ 4)  
- [ ] ครอบคลุม test case ตามข้อกำหนดขั้นต่ำและทั้งหมดผ่าน CI (หัวข้อ 5)  
- [ ] Lint, format, และ migration verification ผ่านทั้งหมด (หัวข้อ 6)
