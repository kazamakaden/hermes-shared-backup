# Rust 1.85 (edition 2021) — มาตรฐานการเขียนโค้ด (ทีม Agent Ka)

> สร้างโดย engine `groq` · 2026-11-15 15:06 · ใช้กับ bin/gen_code.py

## 1) เวอร์ชันที่ล็อก — ระบุเวอร์ชันและเครื่องมือมาตรฐาน (build/test/lint)

- **Rust compiler**: `rustc 1.85.0 (2024‑07‑15)`
- **Cargo** (build & dependency manager): version ที่มาพร้อม Rust 1.85
- **Test runner**: `cargo test` (ใช้ harness ของ Cargo)
- **Lint/format**: `cargo clippy` + `cargo fmt` (Rustfmt)
- **Continuous integration**: ใช้ `cargo check --locked` เพื่อยืนยัน lock‑file
- **Lock file**: `Cargo.lock` ต้องถูกคอมมิตใน repository ทุกครั้ง (เวอร์ชันไลบรารีต้องแน่นอน)

---

## 2) กติกาบังคับ — 5‑8 ข้อ ที่ห้าม/ต้องทำ (เช่น ห้ามใช้ pattern ที่ผิด, จัดการ error อย่างไร)

1. **ห้าม**ใช้ `unwrap()`, `expect()` ในโค้ด production; ต้องจัดการ error อย่างเป็นระบบ
2. **ห้าม**ใช้ `unsafe` เว้นแต่มีการรีวิวจากผู้เชี่ยวชาญและมี comment อธิบายเหตุผล
3. **ต้อง**ใช้ `Result<T, E>` หรือ `Option<T>` เพื่อบรรลุการจัดการ error อย่างชัดเจน
4. **ต้อง**ใช้ `match` หรือ `if let` แทนการ pattern matching ที่กว้างเกินไป (เช่น `_ => unreachable!()`)
5. **ห้าม**ใช้ `std::mem::replace`/`swap` เพื่อหลีกเลี่ยงการละเมิด borrowing rules; ใช้ `std::mem::take` หรือ `Option::take` แทน
6. **ต้อง**ใส่ documentation comment (`///`) บนทุก public API พร้อมตัวอย่างการใช้ (doctest)
7. **ต้อง**ตั้งค่า `#![deny(warnings)]` ใน crate root เพื่อบังคับให้ไม่มี warning
8. **ห้าม**ใช้ `#[allow(...)]` โดยไม่มี justification ใน comment

---

## 3) โครงสร้างโปรเจกต์ — โฟลเดอร์/ไฟล์มาตรฐาน พร้อมหน้าที่สั้น ๆ

```
my_crate/
├─ Cargo.toml            # ข้อมูลเมต้า, dependencies, edition = "2021"
├─ Cargo.lock            # lock เวอร์ชัน dependencies
├─ src/
│   ├─ lib.rs            # entry point ของ library (public API)
│   ├─ main.rs           # (optional) entry point ของ binary
│   ├─ mod_a.rs          # โมดูลตัวอย่าง A
│   └─ mod_b/
│       ├─ mod.rs        # re-export ของ sub‑modules
│       └─ sub_x.rs      # sub‑module X
├─ tests/
│   └─ integration_test.rs   # integration test (ใช้ cargo test)
├─ benches/
│   └─ bench.rs          # benchmark (cargo bench)
├─ examples/
│   └─ usage.rs          # ตัวอย่างการใช้ crate
├─ .github/workflows/
│   └─ ci.yml            # CI pipeline (cargo fmt, clippy, test)
└─ .rustfmt.toml         # การตั้งค่า rustfmt สไตล์เดียวกัน
```

- `src/` : โค้ดหลักของ crate (library หรือ binary)
- `tests/` : integration test ที่เรียกใช้ crate ทั้งหมด
- `benches/` : benchmark (optional)
- `examples/` : ตัวอย่างการใช้งานที่คอมไพล์ได้
- `.github/workflows/` : CI pipeline สำหรับอัตโนมัติ

---

## 4) การจัดการข้อผิดพลาด — วิธีที่ถูกของภาษานี้ 1 วิธีหลัก + ตัวอย่างรูปแบบ (pseudo หรือสั้น)

**วิธีหลัก**: ใช้ `Result<T, E>` ร่วมกับ `?` operator เพื่อส่งต่อ error ไปยัง caller

```rust
// pseudo code
pub fn read_config(path: &Path) -> Result<Config, std::io::Error> {
    let content = std::fs::read_to_string(path)?;   // propagate IOError
    let cfg = toml::from_str(&content)?;            // propagate TOML error (requires From impl)
    Ok(cfg)
}
```

- ทุกฟังก์ชันที่อาจล้มเหลวต้องคืนค่า `Result<_, E>`
- ใช้ `?` แทนการ `match` ซ้ำซ้อน
- กำหนด type ของ `E` ให้เป็น enum ที่รวม error ของ crate (implement `std::error::Error`)

---

## 5) เทสต์ — เฟรมเวิร์กที่ใช้ + ข้อกำหนดขั้นต่ำ (จำนวนเคส/สิ่งที่ต้องครอบ)

- **Framework**: `cargo test` (built‑in) + `assert_eq!`, `assert!`, `#[should_panic]`
- **หน่วยทดสอบ** (`mod tests` ภายในไฟล์ source) ต้องครอบคลุม **≥ 80 %** ของ public functions
- **Integration test** (`tests/` directory) ต้องมีอย่างน้อย **2** ไฟล์ ที่ตรวจสอบ:
  1. การทำงานร่วมกันของหลายโมดูล
  2. พฤติกรรม edge‑case (เช่น error propagation)
- **Property‑based testing** (optional) ใช้ `proptest` หรือ `quickcheck` อย่างน้อย **1** test case สำหรับ logic ที่ซับซ้อน
- ทุก test ต้องรันผ่านบน **stable**, **beta**, **nightly** (CI pipeline)

---

## 6) คุณภาพโค้ด — lint/format/type-check ที่ต้องผ่านก่อน merge

1. `cargo fmt -- --check` – ต้องไม่มีการผิดรูปแบบ
2. `cargo clippy -- -D warnings` – ต้องไม่มี warning หรือ lint error
3. `cargo check --locked` – ตรวจสอบ type‑checking ทั้ง crate
4. `cargo test --quiet` – ทั้ง unit และ integration tests ต้องผ่าน 100 %
5. `cargo doc --no-deps --document-private-items` – ต้องสร้าง documentation โดยไม่มี error
6. ถ้ามี `unsafe` ต้องมี `#[allow(unsafe_code)]` comment อธิบายเหตุผลและผู้รีวิว

---

## 7) เช็คลิสต์ก่อนส่งงาน — 6 ข้อ เป็น checkbox

- [ ] โค้ดทั้งหมดผ่าน `cargo fmt -- --check`
- [ ] ไม่มี warning หรือ lint error จาก `cargo clippy`
- [ ] ทุก public API มี documentation (`///`) พร้อม doctest
- [ ] มี unit test ครอบคลุม ≥ 80 % ของ public functions
- [ ] ทุก error ถูกจัดการด้วย `Result` + `?` (ไม่มี `unwrap`/`expect`)
- [ ] CI pipeline ผ่านทุกขั้นตอน (fmt, clippy, test, doc) on stable/beta/nightly
