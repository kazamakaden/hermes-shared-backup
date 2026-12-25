### 1) บทสรุปผู้บริหาร
จากการตรวจความสอดคล้องระหว่าง `HOUSE_RULES.md`, `CPP_STACK.md` และ `CSHARP_STACK.md` ใน digest (ความมั่นใจ: **สูง** สำหรับข้อเท็จจริงในข้อความที่ปรากฏ แต่ไม่มีผลรันโค้ดจริง) พบความขัดแย้งหลักคือ Stack ภาษา, โครงสร้างไฟล์, การใช้ ORM (`EF Core`), ข้อยกเว้น `unsafe` และมาตรฐานการทดสอบ/ตรวจงาน รวมถึงความขัดแย้งภายในไฟล์ `CPP_STACK.md` และ `CSHARP_STACK.md` เอง นอกจากนี้ยังพบกฎที่ขาดแต่จำเป็นเมื่อนำทั้งสามไฟล์มาใช้ร่วมกัน เช่น การอ้างอิงลำดับความสำคัญใน `*_STACK.md`, กฎอนุมัติ dependency, เกณฑ์ความปลอดภัย/API และเวอร์ชันที่ล็อกใน `HOUSE_RULES.md` (digest ไม่มีเครื่องหมายตัดเนื้อหา และไม่มีข้อมูล URL มีเฉพาะชื่อไฟล์)

---

### 2) ข้อค้นพบสำคัญ (โฟกัส: กฎที่ขัดกัน และ กฎที่ขาดแต่จำเป็น)

#### (ก) กฎที่ขัดกันระหว่างไฟล์และภายในไฟล์เดียวกัน
- **Stack และภาษาที่อนุญาตขัดกัน**: `[HOUSE_RULES.md §1]` ล็อกเฉพาะ React + TypeScript (strict) + Tailwind + shadcn/ui และ Rust (axum) + sqlx (SQLite → PostgreSQL) แต่ `[CPP_STACK.md §1]` กำหนด C++20 และ `[CSHARP_STACK.md §1]` กำหนด C# 12 (.NET 8) โดยไม่ระบุข้อยกเว้นจาก `[HOUSE_RULES.md หัวไฟล์]` ซึ่งระบุว่าถ้าขัดกับ spec ภาษา ให้ `HOUSE_RULES.md` ชนะและต้องถามก่อน
- **ข้อห้าม ORM ขัดกับโครงสร้างโปรเจกต์ C#**: `[HOUSE_RULES.md §2 ข้อ 3]` ห้ามใช้ ORM และ SQL ต่อสตริง (ต้อง `sqlx::query!`/`query_as!`) แต่ `[CSHARP_STACK.md §3]` ระบุให้มี `EF Core implementations` ใน `MyApp.Infrastructure/Repositories/`
- **โครงสร้างโปรเจกต์/ชื่อไฟล์ขัดกัน**: `[HOUSE_RULES.md §7]` บังคับ Template (`src/main.rs`, `src/routes/<resource>.rs`, `src/state.rs`, `src/error.rs`, `src/models.rs`, `src/types.ts`, `migrations/NNNN_<verb>_<table>.sql`) และห้ามตั้งชื่อเอง แต่ `[CPP_STACK.md §3]` ใช้ `include/project/`, `src/core.cpp`, `CMakeLists.txt` และ `[CSHARP_STACK.md §3]` ใช้ `/src/MyApp.Api`, `MyApp.Core`, `MyApp.Infrastructure`, `MyApp.Common`
- **ความเด็ดขาดเรื่อง `unsafe` ขัดกัน**: `[HOUSE_RULES.md §2 ข้อ 5]` ห้าม `unsafe` ใน Rust แบบเด็ดขาด ส่วน `[CSHARP_STACK.md §2 ข้อ 5]` ห้าม `unsafe` แต่เปิดข้อยกเว้นให้ใช้ในงาน low-level ที่มีรีวิวพิเศษ
- **รูปแบบ Error response และ API ไม่ตรงกัน**: `[HOUSE_RULES.md §3]` บังคับ status `200`/`201`/`404` + `{"error": "..."}`/`422`/`500` และ `camelCase`/`snake_case` ขณะที่ `[CSHARP_STACK.md §4]` ใช้ `ProblemDetailsMiddleware` สร้าง HTTP response โดยไม่ระบุ schema/status code `422` หรือกฎการตั้งชื่อ field
- **มาตรฐานเทสต์และเครื่องมือวัดผลต่างกัน**: `[HOUSE_RULES.md §4, §9]` กำหนด ≥3 `#[tokio::test]` และวัดผ่านด้วย `bin/check_script.py --contract <contract.json>` (≥90%) แต่ `[CPP_STACK.md §5]` กำหนด coverage ≥80%, ≥5 เคสต่อคลาส, benchmark latency ≤10% และ `[CSHARP_STACK.md §5–§7]` กำหนด ≥80% line / ≥70% branch, security test, และ PR review ≥2 คน โดยทั้งสองไฟล์ไม่ได้อ้างถึง `check_script.py`
- **ความขัดแย้งภายใน `CPP_STACK.md`**: `[CPP_STACK.md §2 ข้อ 4]` บังคับใช้กลไกจัดการ error กลไกเดียว (exception หรือ `std::expected`) แต่ `[CPP_STACK.md §4]` ให้ใช้ทั้ง exception และ `std::optional`/`std::expected` ร่วมกัน · `[CPP_STACK.md §1]` ระบุ GoogleTest ≥1.13 **หรือ** Catch2 ≥3.5 และ `cppcheck --enable=warning,style,performance,portability` แต่ `[CPP_STACK.md §5]` ล็อกเฉพาะ GoogleTest ≥1.13 และ `[CPP_STACK.md §6]` ใช้ `cppcheck --enable=all` · `[CPP_STACK.md §5]` ระบุ `≥5 เคสต่อคลาส` แต่ `[CPP_STACK.md §7]` ระบุ `ทุก public API มีอย่างน้อย 5 test case`
- **ความขัดแย้งภายใน `CSHARP_STACK.md`**: `[CSHARP_STACK.md §2 ข้อ 4]` ห้ามจับ `Exception` ทั่วไป แต่ตัวอย่าง `[CSHARP_STACK.md §4]` ใช้ `catch (Exception ex) when (ex is ...)` · `[CSHARP_STACK.md §2 ข้อ 1]` ห้ามใช้ `var` เมื่อประเภทไม่ชัดเจนจากค่าเริ่มต้น แต่ตัวอย่าง `[CSHARP_STACK.md §4]` ใช้ `var user = await _userRepository.FindAsync(id, ct);` · `[CSHARP_STACK.md §1]` ระบุ `FxCopAnalyzers` แต่ `[CSHARP_STACK.md §6]` เพิ่ม `StyleCopAnalyzers` และ `Coverlet`
- **ข้อยกเว้น `unwrap()`/`expect()` ใน `HOUSE_RULES.md` ไม่ถูกระบุรวมไว้ใน §2**: `[HOUSE_RULES.md §2 ข้อ 1]` ห้าม `unwrap()`/`expect()` ในเส้นทางที่รับ input จากผู้ใช้ แต่มีข้อยกเว้น `expect` ใน bootstrap (`[HOUSE_RULES.md §8]`) และ `unwrap()` ในเทสต์ (`[HOUSE_RULES.md §8.1]`) แยกไว้คนละหัวข้อ

#### (ข) กฎที่ขาดแต่จำเป็น (อ้างอิงช่องว่างจากการเทียบไฟล์ใน digest)
- **กฎความสัมพันธ์ระหว่าง `HOUSE_RULES.md` กับ `*_STACK.md`**: `[CPP_STACK.md]` และ `[CSHARP_STACK.md]` ไม่อ้างอิง `HOUSE_RULES.md` หรือระบุเงื่อนไขว่าเมื่อใดใช้ไฟล์ภาษาเหล่านี้ได้แทน Stack หลัก และไม่ระบุการเชื่อมโยงระหว่าง `bin/gen_code.py` (หัวไฟล์ `CPP_STACK.md`/`CSHARP_STACK.md`) กับ `bin/check_script.py` (`[HOUSE_RULES.md §9]`)
- **กฎควบคุมการเพิ่ม dependency**: มีใน `[HOUSE_RULES.md §1]` แต่ขาดใน `[CPP_STACK.md]` และ `[CSHARP_STACK.md]` ทั้งที่ทั้งสองไฟล์เสนอทางเลือกไลบรารี (เช่น `tl::expected`, `Catch2`, `Moq`/`NSubstitute`, `FluentAssertions`)
- **กฎความปลอดภัย, การไม่ leak internals และรายการไฟล์ขยะ**: `[CPP_STACK.md]` ไม่มีกฎห้าม SQL ต่อสตริง/input validation/ไม่ leak internals, ไม่มีกฎห้ามใช้ `std::cerr`/log ค้างใน production (ปรากฏใน `[CPP_STACK.md §4]`), และไม่มีรายการไฟล์ขยะที่ต้องห้ามก่อนส่งงาน · `[CSHARP_STACK.md §5]` กำหนดให้เทสต์ป้องกัน SQL Injection / XSS แต่ `[CSHARP_STACK.md §2]` ขาดกฎห้ามเขียนโค้ดเสี่ยง SQL Injection/XSS และการไม่ leak internals รวมถึงรายการไฟล์ขยะก่อนส่งงาน
- **เวอร์ชันที่ล็อกและรายละเอียด lint/coverage ใน `HOUSE_RULES.md`**: `[HOUSE_RULES.md §8]` ระบุเฉพาะ `axum 0.7` แต่ขาดการล็อกเวอร์ชันของ React, TypeScript, Tailwind, shadcn/ui, Rust, sqlx, SQLite/PostgreSQL, `ts-rs`, ขาดเกณฑ์ % code coverage / security / performance test, และ `[HOUSE_RULES.md §4]` อ้างถึง `ruff`/`eslint` ทั้งที่หัวข้อ `§1` ไม่มี Python และไม่มีไฟล์ config ของ formatter/lint
- **นิยามขั้นตอนรีวิวพิเศษและเกณฑ์ PR review**: `[CSHARP_STACK.md §2 ข้อ 5]` อ้างถึง "รีวิวพิเศษ" สำหรับ `unsafe` และ `[CSHARP_STACK.md §7]` บังคับ PR review ≥2 คน แต่ไม่ระบุผู้มีสิทธิ์อนุมัติ และกฎ PR review ขาดใน `[HOUSE_RULES.md]` และ `[CPP_STACK.md]`
- **กฎห้ามใส่ตัวเลขโดยไม่มีแหล่งอ้างอิงและมาตรฐานรายงานภาษาไทย**: มีใน `[HOUSE_RULES.md §2 ข้อ 6, §5, §6]` แต่ขาดใน `[CPP_STACK.md]` และ `[CSHARP_STACK.md]`

---

### 3) ตัวเลข/ราคา ถ้ามี
- **ราคา/ค่าใช้จ่าย**: ไม่พบข้อมูล
- **ตัวเลขเวอร์ชันและเกณฑ์ที่ปรากฏใน digest**:
  - `HOUSE_RULES.md`: Rust `≥3 #[tokio::test]` (`§4`), `axum 0.7` / ห้าม API `0.6`, port `127.0.0.1:8080` (`§8`), HTTP status `200`, `201`, `404`, `422`, `500` (`§3`), เกณฑ์ผ่าน `check_script.py` `≥90%` (`§9`)
  - `CPP_STACK.md`: วันที่สร้าง `2026-11-15 15:03`, C++`20` (ISO/IEC `14882:2020`), GCC `≥11.1`, Clang `≥13.0`, MSVC `≥19.30` (VS `2022`), CMake `≥3.20`, GoogleTest `≥1.13`, Catch2 `≥3.5`, clang-tidy `≥15`, clang-format `≥15`, cppcheck `≥2.10` (`§1`), coverage `≥80%`, `≥5` เคสต่อคลาส/public API (`§5`, `§7`), integration test `≥1` ชุด, latency regression `≤10%` (`§5`), checklist `6` ข้อ (`§7`)
  - `CSHARP_STACK.md`: วันที่สร้าง `2026-11-15 15:04`, C# `12.0`, .NET `8.0` (SDK `8.0.x`) (`§1`), line coverage `≥80%` (`§2, §5, §6, §7`), branch coverage `≥70%` (`§6`), unit test `1` case ต่อ method, integration test `1` case ต่อ endpoint, performance/load `1` case, security `1` case (`§5`), checklist `6` ข้อ, PR review `≥2` คน (`§7`)

---

### 4) ข้อมูลที่ยังไม่ยืนยัน หรือข้อขัดแย้ง
- **ตัวอย่างฟีเจอร์ C++20/C++23 ใน `CPP_STACK.md`**: `[CPP_STACK.md §2 ข้อ 1]` เขียนว่า "ฟีเจอร์ที่ยังไม่อยู่ใน C++20 (เช่น `concepts` ของ C++23)" และ `[CPP_STACK.md §2 ข้อ 4, §4]` อ้าง `std::expected` ร่วมกับ C++20 โดยไม่ระบุแหล่งอ้างอิงเวอร์ชันมาตรฐาน (ตามกฎ `[HOUSE_RULES.md §2 ข้อ 6]` จึงยังถือเป็นข้อมูลที่ไม่ได้ยืนยันแหล่งอ้างอิงจาก digest)
- **ไฟล์สเปกภาษาอื่นที่อาจมี**: digest แสดงเฉพาะ `HOUSE_RULES.md`, `CPP_STACK.md` และ `CSHARP_STACK.md` จึงยังไม่พบข้อมูลว่ามีไฟล์ `*_STACK.md` สำหรับ Rust/TypeScript หรือไม่
- **ข้อมูลเมตาเวลาที่สร้าง**: `CPP_STACK.md` และ `CSHARP_STACK.md` ระบุ `สร้างโดย engine groq · 2026-11-15 15:03 / 15:04` โดยไม่มีประวัติการตรวจทานโดยมนุษย์
- **ข้อขัดแย้งทั้งหมด**: สรุปไว้แล้วในหัวข้อ `2(ก)`

---

### 5) จุดแข็ง / ข้อดี (Pros)
- **`HOUSE_RULES.md` วางกรอบปฏิบัติการชัดเจน**: มี Golden example (`§8`, `§8.1`), template ชื่อไฟล์/ฟังก์ชัน (`§7`), รูปแบบ API (`§3`), DoD (`§5`) และเกณฑ์ตรวจอัตโนมัติ `check_script.py` ≥90% (`§9`)
- **`CPP_STACK.md` และ `CSHARP_STACK.md` ครอบคลุมวงจรคุณภาพโค้ด**: ทั้งสองไฟล์ล็อกเวอร์ชันภาษา/เครื่องมือ build/test/lint/CI ชัดเจน (`§1`, `§6`), มีเกณฑ์ code coverage (`≥80%`), และ `CSHARP_STACK.md §5` เพิ่มมิติ security test (SQL Injection/XSS) กับ performance/load test

---

### 6) จุดอ่อน / ข้อจำกัด / ข้อเสีย (Cons & Limitations)
- **สเปกสามไฟล์ไม่เชื่อมโยงกันและขัดกันเอง**: `HOUSE_RULES.md` บังคับ Rust/TS แต่ไฟล์ลูกเป็น C++/C# ที่สร้างอัตโนมัติ (`groq`) ซึ่งมีความขัดแย้งทั้งระหว่างไฟล์และภายในตัวอย่างโค้ดของตัวเอง ทำให้ agent ที่อ่านรวมกันอาจตีความผิดและไม่ผ่านเกณฑ์ `check_script.py`
- **ขาดข้อมูลเชิงปฏิบัติจริงและอาจเอียง**: digest มีเพียงเอกสารสเปก 3 ไฟล์ ไม่มีซอร์สโค้ดจริง, ไม่มี `contract.json`, ไม่มีผล CI/test จริง จึงไม่สามารถยืนยันได้ว่ากฎที่เขียนไว้ถูกบังคับใช้จริงหรือไม่ (`หลักฐานยังไม่พอ/อาจเอียง`)
- **มาตรฐานความปลอดภัยและการตรวจทานไม่เท่าเทียมกัน**: `CPP_STACK.md` และ `CSHARP_STACK.md` ขาดข้อห้ามหลายข้อที่มีใน `HOUSE_RULES.md` (เช่น ไฟล์ขยะ, การอ้างแหล่งตัวเลข, การอนุมัติ dependency) และ `HOUSE_RULES.md` ขาดการล็อกเวอร์ชัน dependency ครบชุด

---

### 7) ฝ่ายเห็นต่าง (Counterpoints)
ยังไม่มีข้อมูลฝ่ายเห็นต่างใน digest (ไม่มีบันทึกการถกเถียงหรือเหตุผลของเจ้าของโปรเจกต์ที่สนับสนุนการใช้ C++/C# คู่กับ `HOUSE_RULES.md`)

---

### 8) คำแนะนำเชิงปฏิบัติ 3 ข้อ
1. **กำหนดขอบเขตการใช้ `HOUSE_RULES.md` กับ `*_STACK.md` ให้ชัดเจน**: ระบุใน `HOUSE_RULES.md` หรือหัวไฟล์ `CPP_STACK.md`/`CSHARP_STACK.md` ว่าไฟล์ใดใช้กับโปรเจกต์ Rust/TS หลัก และไฟล์ใดเป็นสเปกเฉพาะโปรเจกต์อื่น (รวมถึงข้อยกเว้นเรื่อง `EF Core`, โครงสร้างไฟล์, `unsafe` และวิธีตรวจด้วย `check_script.py` หรือ `gen_code.py`)
2. **แก้ข้อขัดแย้งภายในไฟล์ก่อนนำไปใช้**: ปรับ `CPP_STACK.md` ให้เลือกแนวทาง error handling, test framework (GoogleTest/Catch2), เกณฑ์จำนวนเคส (`ต่อคลาส` vs `ต่อ public API`) และคำสั่ง `cppcheck` ให้ตรงกันทุกหัวข้อ · ปรับตัวอย่างใน `CSHARP_STACK.md §4` ให้สอดคล้องกับกฎห้าม `var`/ห้ามจับ `Exception` ทั่วไปใน `§2` · ย้ายข้อยกเว้น `expect`/`unwrap` ใน `HOUSE_RULES.md §8, §8.1` ไปอ้างอิงให้ชัดใน `§2`
3. **เติมกฎที่ขาดให้ครบทุกไฟล์**: เพิ่มตารางเวอร์ชันที่ล็อกและ config lint/format ของ Rust/TS ใน `HOUSE_RULES.md` และเพิ่มกฎควบคุม dependency, ข้อกำหนดความปลอดภัย (SQLi/XSS/ไม่ leak internals), การไม่ทิ้งไฟล์ขยะ และกฎการอ้างอิงแหล่งตัวเลขลงใน `CPP_STACK.md` และ `CSHARP_STACK.md`

---

### 9) แหล่งอ้างอิงท้ายรายงาน
- `HOUSE_RULES.md` (§1–§9)
- `CPP_STACK.md` (§1–§7)
- `CSHARP_STACK.md` (§1–§7)
*(หมายเหตุ: digest ไม่มี URL มีเฉพาะชื่อไฟล์ทั้ง 3 รายการ)*

---
**สรุปท้ายงาน:**
- **ทำอะไร:** ตรวจความสอดคล้องของ `HOUSE_RULES.md`, `CPP_STACK.md`, และ `CSHARP_STACK.md` จาก digest ทั้งหมด
- **ได้อะไร:** รายการกฎที่ขัดกัน (ทั้งข้ามไฟล์และภายในไฟล์) และกฎที่ขาดแต่จำเป็น พร้อมคำแนะนำแก้ไข 3 ข้อ
- **ติดอะไร:** ยังไม่พบข้อมูลไฟล์ `*_STACK.md` ของ Rust/TS, `contract.json`, และความเห็นฝ่ายเห็นต่างใน digest
- **ต่ออะไร:** ให้เจ้าของโปรเจกต์ยืนยันว่าจะปรับ `CPP_STACK.md`/`CSHARP_STACK.md` เป็นข้อยกเว้นแยกโปรเจกต์ หรือปรับให้สอดคล้องกับ `HOUSE_RULES.md` ทั้งหมด