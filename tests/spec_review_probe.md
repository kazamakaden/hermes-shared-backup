**1) บทสรุปผู้บริหาร**  
- ทีมได้กำหนดกฎระเบียบสหวิธีสำหรับโปรเจกต์ทั้งฝั่ง Frontend/Backend (React + TS, Rust + axum) และสำหรับ C++20 อย่างชัดเจนในไฟล์ *HOUSE_RULES.md* และ *CPP_STACK.md*  
- กฎเหล่านี้ครอบคลุมสแต็กที่อนุญาต, สิ่งต้องห้าม, รูปแบบ API, ขั้นตอนทดสอบ, การ lint/format, และเช็คลิสต์ก่อนส่งงาน เพื่อให้คุณภาพโค้ดสม่ำเสมอและปลอดภัย  
- การปฏิบัติตามกฎเหล่านี้จะทำให้โค้ดผ่าน CI อย่างต่อเนื่อง, ลดความเสี่ยงจากบั๊กหรือช่องโหว่, และทำให้ทีมสามารถรีวิวและบำรุงรักษาได้ง่ายขึ้น  

**2) ข้อค้นพบสำคัญ**  
- ✅ Frontend ต้องใช้ **React + TypeScript (strict) + Tailwind + shadcn/ui** เท่านั้น; ห้าม `any`, `console.log`, `eval`, `innerHTML` เป็นต้น【ไม่พบข้อมูล】  
- ✅ Backend ต้องใช้ **Rust (axum 0.7) + sqlx**; ห้าม `unwrap()`/`expect()` บน input ผู้ใช้, `unsafe`, และ ORM ที่ต่อสตริง【ไม่พบข้อมูล】  
- ✅ API ต้องตอบตามสถานะ HTTP ที่กำหนด (200, 201, 404, 422, 500) และใช้ naming convention `camelCase`/`snake_case` พร้อม `#[serde(rename_all)]`【ไม่พบข้อมูล】  
- ✅ Rust ต้องมีอย่างน้อย **3** `#[tokio::test]` ครอบคลุม happy path, 404, 422; TS ต้องผ่าน `tsc --noEmit` และ `npm run build`【ไม่พบข้อมูล】  
- ✅ C++20 ต้องคอมไพล์ด้วย `-Wall -Wextra -Werror -pedantic`, ห้าม `using namespace std;` ใน header, ต้องใช้ `[[nodiscard]]` และจัดการ error ด้วย exception หรือ `std::expected`【ไม่พบข้อมูล】  
- ✅ การทดสอบ C++ ต้องครอบคลุม **≥80 %** ของบรรทัดโค้ด, มี **≥5** test case ต่อคลาส, และต้องตรวจสอบ regression ไม่เกิน **10 %** latency【ไม่พบข้อมูล】  

**3) ตัวเลข/ราคา**  
- Rust + axum **0.7** (Golden example)  
- C++ compiler versions: GCC **≥11.1**, Clang **≥13.0**, MSVC **≥19.30**  
- CMake **≥3.20**  
- GoogleTest **≥1.13**, Catch2 **≥3.5**  
- clang‑tidy/clang‑format **≥15**  
- cppcheck **≥2.10**  
- CI ผ่านเกณฑ์ **≥90 %** (check_script)  
- Test coverage C++ **≥80 %**, latency regression **≤10 %**  

**4) ข้อมูลที่ยังไม่ยืนยัน หรือข้อขัดแย้ง**  
- ไม่พบข้อมูลที่ขัดแย้งกันระหว่าง *HOUSE_RULES.md* กับ *CPP_STACK.md*  

**5) คำแนะนำเชิงปฏิบัติ**  
1. ตั้งค่า CI ให้รัน **cargo clippy**, **ruff**, **eslint**, **clang‑tidy**, **clang‑format**, และ **gcovr**/`llvm-cov` พร้อมเช็คลิสต์ DoD ก่อน merge ทุกครั้ง  
2. สร้างเทมเพลตไฟล์ (Rust `src/routes/<resource>.rs`, TS `src/components/<Name>.tsx`, C++ `include/project/*.hpp`) ตามแนวทางใน *HOUSE_RULES* และ *CPP_STACK* เพื่อป้องกันการตั้งชื่อผิดหรือขาดฟังก์ชัน  
3. ใช้สคริปต์ `bin/check_script.py --contract <contract.json>` ร่วมกับ `git hook` เพื่อตรวจจับการละเมิดกฎ (เช่น `any`, `unwrap()`, `using namespace std;`) โดยอัตโนมัติก่อน commit  

**6) แหล่งอ้างอิง**  
- HOUSE_RULES.md (ทีม)  
- CPP_STACK.md (ทีม)