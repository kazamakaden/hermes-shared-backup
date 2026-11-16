**บทสรุปผู้บริหาร**  
- HOUSE_RULES.md กำหนดสแตคหลักของทีมเป็น **React + TypeScript** (frontend) และ **Rust + axum + sqlx** (backend) พร้อมกฎเข้มงวดเกี่ยวกับการใช้ `unwrap()` , `unsafe` และการตรวจสอบโค้ดด้วย `cargo clippy`/`ruff`/`eslint` [HOUSE_RULES.md]  
- CPP_STACK.md ให้มาตรฐานการเขียน **C++20** พร้อมการบิลด์ด้วย CMake, lint ด้วย `clang‑tidy`/`cppcheck` และการทดสอบด้วย GoogleTest [CPP_STACK.md]  
- มีความขัดแย้งในเรื่อง **ขอบเขตสแตคที่อนุญาต** (Rust vs C++) และการขาดกฎที่ครอบคลุม C++ ใน HOUSE_RULES ทำให้ผู้พัฒนาอาจสับสนเมื่อใช้ C++ ร่วมกับโปรเจกต์เดียวกัน  

---

### ข้อค้นพบสำคัญ  

- **ขัดแย้งสแตค** – HOUSE_RULES ระบุ “Backend: **Rust (axum) + sqlx**” เท่านั้น ไม่ได้อธิบายหรืออนุญาตให้ใช้ C++ เป็น backend ขณะเดียวกัน CPP_STACK.md ให้มาตรฐาน C++20 สำหรับโค้ดที่อาจใช้ในโปรเจกต์เดียวกัน [HOUSE_RULES.md][CPP_STACK.md]  
- **กฎการลินท์/ฟอร์แมตไม่สอดคล้อง** – HOUSE_RULES กำหนดให้ใช้ `cargo clippy`, `ruff`, `eslint` แต่ไม่ได้ระบุเครื่องมือสำหรับ C++ ส่วน CPP_STACK.md บังคับ `clang‑tidy`, `clang‑format`, `cppcheck` [HOUSE_RULES.md][CPP_STACK.md]  
- **ขาดข้อกำหนดการทดสอบสำหรับ C++** – HOUSE_RULES มีขั้นต่ำ “≥3 `#[tokio::test]`” สำหรับ Rust แต่ไม่มีข้อกำหนดจำนวนหรือ coverage สำหรับ C++ ที่ระบุไว้ใน CPP_STACK.md (ต้อง ≥80 % coverage) [HOUSE_RULES.md][CPP_STACK.md]  
- **ข้อกำหนดชื่อฟิลด์/สไตล์ที่ไม่สอดคล้อง** – HOUSE_RULES บังคับ `camelCase` สำหรับ TS และ `snake_case` สำหรับ DB/Rust, ส่วน CPP_STACK.md ไม่ได้กำหนดรูปแบบชื่อตัวแปร/ฟังก์ชัน จึงอาจทำให้โค้ดสองภาษาไม่มีมาตรฐานเดียวกัน [HOUSE_RULES.md]  
- **ไม่มีการอ้างอิงตัวเลข/ราคา** – ทั้งสองไฟล์ไม่มีข้อมูลตัวเลขหรือราคาใด ๆ ที่ต้องอ้างอิงตามข้อ 5 ของ HOUSE_RULES [HOUSE_RULES.md]  

---

### ตัวเลข / ราคา  

- ไม่พบข้อมูลตัวเลขหรือราคาใน digest ทั้งสองไฟล์ [HOUSE_RULES.md][CPP_STACK.md]  

---

### ข้อมูลที่ยังไม่ยืนยัน / ข้อขัดแย้ง  

- **ความจำเป็นของ C++** – ไม่มีการอธิบายใน HOUSE_RULES.md ว่าโปรเจกต์ต้องใช้หรือไม่ต้องใช้ C++ จึงไม่แน่ใจว่าการรวม CPP_STACK.md เข้ากับโปรเจกต์นี้เป็นการขัดกันจริงหรือเป็นการเพิ่มสแตคเสริม [HOUSE_RULES.md][CPP_STACK.md]  
- **การจัดการข้อผิดพลาด** – HOUSE_RULES ไม่ได้ระบุวิธีจัดการ error ใน Rust (ยกเว้นห้าม `unwrap()`/`expect()`), แต่ CPP_STACK.md กำหนดให้ใช้ exception หรือ `std::expected` สำหรับ C++ [HOUSE_RULES.md][CPP_STACK.md] – ความสอดคล้องของแนวทาง error handling ระหว่างสองภาษายังไม่ชัดเจน  

---

### คำแนะนำเชิงปฏิบัติ  

1. **กำหนดนโยบายสแตคที่ชัดเจน** – เพิ่มส่วนใน HOUSE_RULES.md ที่อธิบายว่า C++20 สามารถใช้ได้หรือไม่ (เช่น “Backend สามารถเขียนด้วย Rust หรือ C++20 ตามความต้องการของโมดูล”) เพื่อหลีกเลี่ยงความสับสน [HOUSE_RULES.md]  
2. **รวมข้อกำหนด lint/format สำหรับ C++** – เพิ่มรายการเครื่องมือ `clang‑tidy`, `clang‑format`, `cppcheck` ลงในหัวข้อ 4 ของ HOUSE_RULES.md หรือสร้างไฟล์ RULES_Cpp.md แยกออกมา แล้วอ้างอิงใน HOUSE_RULES เพื่อให้ทุกคนตรวจสอบโค้ด C++ ด้วยมาตรฐานเดียวกัน [CPP_STACK.md]  
3. **กำหนดเกณฑ์การทดสอบข้ามภาษา** – เพิ่มข้อกำหนดใน HOUSE_RULES.md ที่บังคับให้ทุกโค้ด (Rust หรือ C++) มี coverage ขั้นต่ำ ≥80 % และจำนวน test case ขั้นต่ำ (เช่น “Rust ≥3 test, C++ ≥5 test per public API”) เพื่อให้การรับรองคุณภาพเป็นมาตรฐานเดียวกัน [HOUSE_RULES.md][CPP_STACK.md]  

---

### แหล่งอ้างอิง  

- HOUSE_RULES.md – กฎเหล็กของทีม (Rust/TS stack)  
- CPP_STACK.md – มาตรฐานการเขียนโค้ด C++20  

*หมายเหตุ: หากต้องการอ้างอิงเป็น URL จริง ให้แทนที่ชื่อไฟล์ด้วยลิงก์ที่เก็บไฟล์บน repository ของทีม*