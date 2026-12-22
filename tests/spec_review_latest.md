**บทสรุปผู้บริหาร**  
- HOUSE_RULES.md กำหนดสแตคหลักเป็น React + TypeScript (frontend) และ Rust + axum + sqlx (backend) พร้อมกฎการเขียนโค้ดที่เข้มงวด [HOUSE_RULES.md]  
- CPP_STACK.md และ CSHARP_STACK.md ระบุสแตค C++ 20 และ C# 12/.NET 8 ตามลำดับ [CPP_STACK.md][CSHARP_STACK.md] ซึ่งขัดกับข้อกำหนด “สแตคที่อนุญาต” ของ HOUSE_RULES.md  
- ทั้งสองสแตคมีข้อกำหนดคุณภาพโค้ด (coverage ≥ 80 % , test ขั้นต่ำ) แต่ไม่ได้อ้างอิงกฎ API หรือรูปแบบฟิลด์ของ HOUSE_RULES.md  

---

### ข้อค้นพบสำคัญ  

- **ข้อขัดแย้งสแตค** – HOUSE_RULES.md ระบุว่า Backend ต้องใช้ **Rust (axum) + sqlx** เท่านั้น [HOUSE_RULES.md] แต่ CPP_STACK.md และ CSHARP_STACK.md กำหนดให้ใช้ **C++ 20** หรือ **C# 12/.NET 8** [CPP_STACK.md][CSHARP_STACK.md] ทำให้เกิดความไม่สอดคล้องระหว่างไฟล์.  
- **กฎ “ของต้องห้าม” ไม่ครอบคลุม** – HOUSE_RULES.md ระบุห้าม `unsafe` ใน Rust [HOUSE_RULES.md] แต่ไม่มีข้อกำหนดเทียบเท่าใน CPP_STACK.md หรือ CSHARP_STACK.md (เช่น ห้าม `unsafe` ใน C#) → ขาดกฎที่สอดคล้องกันระหว่างสแตค.  
- **รูปแบบ API ไม่ได้ระบุใน C++/C#** – HOUSE_RULES.md กำหนดให้ใช้ `camelCase` สำหรับ TS และ `snake_case` สำหรับ DB/Rust [HOUSE_RULES.md] แต่สเปคของ C++ และ C# ไม่ได้ระบุรูปแบบฟิลด์เดียวกัน → ขาดกฎที่จำเป็นสำหรับ API ของสแตคเหล่านี้.  
- **ตัวเลขสำคัญ**  
  - Rust tests ≥ 3 cases [HOUSE_RULES.md]  
  - C++ coverage ≥ 80 % และ test per class ≥ 5 cases [CPP_STACK.md]  
  - C# coverage ≥ 80 % และ unit‑test coverage ≥ 80 % [CSHARP_STACK.md]  
  - เวอร์ชันคอมไพเลอร์/เครื่องมือ: GCC ≥ 11.1, Clang ≥ 13.0, MSVC ≥ 19.30; .NET 8 SDK, C# 12 [CPP_STACK.md][CSHARP_STACK.md]  

---

### ตัวเลข/ราคา  

- ไม่มีข้อมูลราคาใน digest ใด ๆ → **ไม่พบข้อมูล**  

---

### ข้อมูลที่ยังไม่ยืนยัน หรือข้อขัดแย้ง  

| ประเด็น | รายละเอียด | แหล่งอ้างอิง |
|---------|------------|--------------|
| สแตค Backend | HOUSE_RULES.md กำหนดให้ใช้ Rust แต่ CPP_STACK.md / CSHARP_STACK.md เสนอ C++ / C# | [HOUSE_RULES.md] / [CPP_STACK.md] / [CSHARP_STACK.md] |
| กฎ “ของต้องห้าม” ระหว่างสแตค | HOUSE_RULES.md ห้าม `unsafe` ใน Rust; CPP_STACK.md ห้าม raw pointer แต่ไม่ได้กล่าวถึง `unsafe`; CSHARP_STACK.md ห้าม `unsafe` เว้นแต่กรณีพิเศษ | [HOUSE_RULES.md] / [CPP_STACK.md] / [CSHARP_STACK.md] |
| รูปแบบฟิลด์ API | HOUSE_RULES.md ระบุด้วย camelCase / snake_case; ไม่มีการกำหนดใน C++/C# | [HOUSE_RULES.md] (กำหนด) – ไม่มีใน [CPP_STACK.md] / [CSHARP_STACK.md] |

---

### คำแนะนำเชิงปฏิบัติ  

1. **กำหนดสแตค Backend ให้ชัดเจน** – เลือกใช้หนึ่งสแตค (เช่น Rust) หรืออัปเดต HOUSE_RULES.md ให้รวม C++ 20 / C# 12 เป็นตัวเลือกที่อนุญาต พร้อมอธิบายเงื่อนไขการเลือกใช้.  
2. **สร้างกฎ “ของต้องห้าม” สากล** – เพิ่มข้อห้าม `unsafe` (หรือเทียบเท่า) และ `raw pointer` ใน C# (เช่น `unsafe` keyword) เพื่อให้สอดคล้องกับข้อ 2 ของ HOUSE_RULES.md และ CPP_STACK.md.  
3. **เพิ่มมาตรฐาน API ให้กับทุกสแตค** – ระบุรูปแบบฟิลด์ (`camelCase` / `snake_case`) และวิธีแปลงในสเปคของ C++ และ C# เพื่อให้สอดคล้องกับ HOUSE_RULES.md และลดความสับสนในการพัฒนา API ระหว่างทีม.  

---

### แหล่งอ้างอิงท้ายรายงาน  

- HOUSE_RULES.md – กฎทีมหลักและสแตคที่อนุญาต [HOUSE_RULES.md]  
- CPP_STACK.md – มาตรฐานการเขียน C++ 20 และคุณภาพโค้ด [CPP_STACK.md]  
- CSHARP_STACK.md – มาตรฐานการเขียน C# 12/.NET 8 และคุณภาพโค้ด [CSHARP_STACK.md]