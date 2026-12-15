**บทสรุปผู้บริหาร**  
- HOUSE_RULES.md กำหนดสแตก Frontend React + TypeScript + Tailwind และ Backend Rust (axum) พร้อม SQLite → PostgreSQL เป็นเทคโนโลยีเดียวที่อนุญาต → ห้ามเพิ่ม dependency ที่ไม่จำเป็น  
- CPP_STACK.md กำหนดมาตรฐานการพัฒนา C++20 (compiler ≥ GCC 11.1, Clang 13, MSVC 19.30) พร้อมกระบวนการ lint, test, coverage ≥ 80 % และข้อบังคับเกี่ยวกับ error‑handling, pointer, namespace ฯลฯ  
- มีความขัดแย้งระหว่างไฟล์ : HOUSE_RULES ไม่อนุญาตให้ใช้ C++ เป็น backend แต่ CPP_STACK ให้รายละเอียดการพัฒนา C++20 → ต้องเลือกสแตกหรือปรับกฎให้สอดคล้อง  

---

### ข้อค้นพบสำคัญ  

- **สแตกที่อนุญาต** – HOUSE_RULES กำหนดให้ใช้ Rust (axum) + sqlx เป็น backend เท่านั้น [HOUSE_RULES.md]  
- **ข้อห้ามใน Rust** – ห้าม `unwrap()/expect()` บนเส้นทางรับ input, `unsafe`, `console.log`/`print()` ฯลฯ [HOUSE_RULES.md]  
- **มาตรฐาน C++20** – CPP_STACK ระบุเวอร์ชันคอมไพเลอร์ขั้นต่ำ, การบิลด์ด้วย CMake 3.20, การทดสอบด้วย GoogleTest ≥ 1.13 และต้องเปิด `-Wall -Wextra -Werror -pedantic` [CPP_STACK.md]  
- **ข้อบังคับการจัดการ error** – C++ ต้องใช้ exception (หรือ `std::expected`) เป็นกลไกหลักและต้องใส่ comment ระบุชนิด exception [CPP_STACK.md]  
- **ความต้องการด้าน test & coverage** – Rust ต้องมีอย่างน้อย 3 unit test (`#[tokio::test]`) [HOUSE_RULES.md] ; C++ ต้องมี coverage ≥ 80 % และ unit test ≥ 5 เคสต่อคลาส [CPP_STACK.md]  
- **ความขัดแย้ง** – HOUSE_RULES ไม่กล่าวถึง C++ ในส่วนของสแตกและห้ามเพิ่ม dependency ใหม่โดยไม่ได้รับเหตุผล → การนำ CPP_STACK ไปใช้กับโปรเจกต์ที่ต้องปฏิบัติตาม HOUSE_RULES จะทำให้เกิดการขัดแย้ง [HOUSE_RULES.md] vs [CPP_STACK.md]  

---

### ตัวเลข / ราคา  

- **C++ Compiler ขั้นต่ำ**: GCC ≥ 11.1, Clang ≥ 13.0, MSVC ≥ 19.30 [CPP_STACK.md]  
- **CMake ขั้นต่ำ**: 3.20 [CPP_STACK.md]  
- **GoogleTest ขั้นต่ำ**: 1.13 [CPP_STACK.md]  
- **Coverage ขั้นต่ำ**: 80 % ของบรรทัดโค้ด [CPP_STACK.md]  
- **Rust test ขั้นต่ำ**: ≥ 3 `#[tokio::test]` [HOUSE_RULES.md]  
- **API response codes**: 200, 201, 404, 422, 500 [HOUSE_RULES.md]  

---

### ข้อมูลที่ยังไม่ยืนยัน หรือข้อขัดแย้ง  

- **ไม่มีข้อมูล** ใน HOUSE_RULES เกี่ยวกับการใช้ C++ หรือการกำหนดมาตรฐาน C++20 – ทำให้ไม่แน่ใจว่าองค์กรอนุญาตหรือห้ามใช้ C++ อย่างชัดเจน [HOUSE_RULES.md]  
- **ขาดกฎ** ใน HOUSE_RULES ที่บังคับให้มีการตรวจสอบ code coverage หรือความต้องการของ unit test สำหรับภาษา C++ – จึงอาจทำให้การประเมินคุณภาพโค้ดของ C++ ไม่สอดคล้องกับข้อกำหนดของทีม [HOUSE_RULES.md] vs [CPP_STACK.md]  

---

### คำแนะนำเชิงปฏิบัติ  

1. **เลือกสแตกเดียว** – หากต้องปฏิบัติตาม HOUSE_RULES ให้ยุติการใช้ C++20 ในโปรเจกต์นี้ หรืออัปเดต HOUSE_RULES ให้รวมสแตก C++ พร้อมเงื่อนไขที่ชัดเจน (เช่น การ lint, coverage)  
2. **เพิ่มกฎให้ครบ** – เพิ่มใน HOUSE_RULES ข้อกำหนดเกี่ยวกับ code coverage, จำนวน unit testขั้นต่ำ, และการจัดการ error สำหรับภาษาที่อาจเพิ่มเข้ามา (เช่น C++) เพื่อให้สเปกครบถ้วน [HOUSE_RULES.md]  
3. **ทำเอกสารสอดคล้อง** – ทุกฟังก์ชัน public (Rust หรือ C++) ควรมี doc‑comment ตามมาตรฐานของแต่ละภาษา และต้องมีการตรวจสอบ lint/format ผ่าน CI (Rust → clippy + ruff/ESLint; C++ → clang‑tidy + clang‑format) [HOUSE_RULES.md] & [CPP_STACK.md]  

---

### แหล่งอ้างอิง  

- HOUSE_RULES.md – กฎเหล็กของทีม (Frontend React + TS, Backend Rust + sqlx)  
- CPP_STACK.md – มาตรฐานการเขียนโค้ด C++20 ของทีม Agent Ka