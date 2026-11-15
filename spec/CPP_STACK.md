# C++20 — มาตรฐานการเขียนโค้ด (ทีม Agent Ka)

> สร้างโดย engine `groq` · 2026-11-15 15:03 · ใช้กับ bin/gen_code.py

## 1) เวอร์ชันที่ล็อก — ระบุเวอร์ชันและเครื่องมือมาตรฐาน (build/test/lint)

- **ภาษา:** C++20 (ISO/IEC 14882:2020)  
- **คอมไพเลอร์ที่รองรับ:**  
  - GCC ≥ 11.1  
  - Clang ≥ 13.0  
  - MSVC ≥ 19.30 (Visual Studio 2022)  
- **ระบบบิลด์:** CMake ≥ 3.20 (ใช้ `CMAKE_CXX_STANDARD` = 20)  
- **การทดสอบ:** GoogleTest ≥ 1.13 หรือ Catch2 ≥ 3.5  
- **ลินท์/ฟอร์แมต:**  
  - clang‑tidy ≥ 15 (config ใน `.clang-tidy`)  
  - clang‑format ≥ 15 (style `Google` หรือ `LLVM` ตามที่กำหนดใน `.clang-format`)  
- **การวิเคราะห์สถิต:** cppcheck ≥ 2.10 (ตั้งค่าให้ตรวจสอบ `--enable=warning,style,performance,portability`)  

---

## 2) กติกาบังคับ — 5‑8 ข้อ ที่ห้าม/ต้องทำ

1. **ห้าม**ใช้ฟีเจอร์ที่ยังไม่อยู่ใน C++20 (เช่น `concepts` ของ C++23)  
2. **ต้อง**เปิด `-Wall -Wextra -Werror -pedantic` ในทุกการคอมไพล์  
3. **ห้าม**ใช้ `using namespace std;` ในไฟล์หัว (`*.h/.hpp`) หรือไฟล์ซอร์สระดับโลก  
4. **ต้อง**จัดการ error ผ่านกลไกเดียว (exception หรือ `std::expected` ตามโครงการ) และไม่ผสมกับการ return error code ปกติ  
5. **ห้าม**เขียนฟังก์ชันที่มี side‑effect ซ่อนเร้น (เช่น การแก้ไข global state) โดยไม่มีเอกสารระบุ  
6. **ต้อง**ใส่ `[[nodiscard]]` บนฟังก์ชันที่คืนค่า error‑status หรือผลลัพธ์สำคัญ  
7. **ห้าม**ใช้ raw pointer สำหรับการจัดการอายุของออบเจ็กต์; ใช้ `std::unique_ptr` หรือ `std::shared_ptr` เท่านั้น  
8. **ต้อง**เขียน comment doc‑style (`///` หรือ `/** */`) สำหรับทุก public API  

---

## 3) โครงสร้างโปรเจกต์ — โฟลเดอร์/ไฟล์มาตรฐาน พร้อมหน้าที่สั้น ๆ

```
/project-root
│
├─ CMakeLists.txt                # คอนฟิกการบิลด์หลัก
├─ .clang-format                 # กฎฟอร์แมต
├─ .clang-tidy                   # กฎลินท์
├─ cppcheck.cfg                  # คอนฟิก cppcheck
│
├─ include/                      # Header สาธารณะ
│   └─ project/                  # namespace ของโปรเจกต์
│       ├─ core.hpp
│       └─ utils.hpp
│
├─ src/                          # ไฟล์ซอร์สของไลบรารี/แอป
│   ├─ core.cpp
│   └─ utils.cpp
│
├─ tests/                        # หน่วยทดสอบ
│   ├─ CMakeLists.txt
│   ├─ core_test.cpp
│   └─ utils_test.cpp
│
├─ docs/                         # เอกสาร (Doxygen หรือ markdown)
│   └─ README.md
│
└─ scripts/                      # สคริปต์ช่วยเหลือ (เช่น run‑tests, format‑code)
    └─ format.sh
```

- `include/` – เฉพาะไฟล์หัวที่ให้ผู้ใช้รวมเข้า  
- `src/` – การทำงานของไลบรารี/แอป (ไม่เผยแพร่ header)  
- `tests/` – คำสั่ง `add_test` ของ CMake, ควบคุมการรันอัตโนมัติ  
- `docs/` – แหล่งข้อมูลอธิบาย API, วิธีใช้งาน  
- `scripts/` – สคริปต์ที่ไม่เกี่ยวกับบิลด์โดยตรง (format, lint, pre‑commit)  

---

## 4) การจัดการข้อผิดพลาด — วิธีที่ถูกของภาษานี้ 1 วิธีหลัก + ตัวอย่างรูปแบบ (pseudo หรือสั้น)

**หลักการ:** ใช้ *exception* เป็นกลไกหลักสำหรับข้อผิดพลาดที่ไม่คาดคิด; ใช้ `std::optional`/`std::expected` (หรือ `tl::expected` library) สำหรับผลลัพธ์ที่อาจล้มเหลวแต่เป็นส่วนหนึ่งของ flow ธรรมดา  

### ตัวอย่าง pseudo (exception)

```cpp
// header
class FileError : public std::runtime_error {
public:
    explicit FileError(const std::string& msg) : std::runtime_error(msg) {}
};

std::string readFile(const std::filesystem::path& p);   // throws FileError

// source
std::string readFile(const std::filesystem::path& p) {
    std::ifstream in(p);
    if (!in) {
        throw FileError("ไม่สามารถเปิดไฟล์ได้: " + p.string());
    }
    // อ่านข้อมูล...
    return content;
}

// การใช้
try {
    auto txt = readFile("data.txt");
    // ทำงานต่อ...
}
catch (const FileError& e) {
    std::cerr << "Error: " << e.what() << '\n';
    // จัดการหรือส่งต่อ
}
```

**ข้อสังเกต:**  
- ทุกฟังก์ชันที่อาจ throw ต้องมี comment ระบุชนิด exception ที่อาจเกิด  
- ไม่ควร catch `...` เว้นแต่ระดับแอปพลิเคชันสุดท้ายเพื่อทำการ log/terminate  

---

## 5) เทสต์ — เฟรมเวิร์กที่ใช้ + ข้อกำหนดขั้นต่ำ (จำนวนเคส/สิ่งที่ต้องครอบ)

- **เฟรมเวิร์ก:** GoogleTest (GoogleTest ≥ 1.13) – รองรับ CMake integration โดยอัตโนมัติ  
- **ข้อกำหนดขั้นต่ำ:**  
  1. **Coverage** อย่างน้อย 80 % ของบรรทัดโค้ด (ใช้ `gcovr`/`llvm-cov` ตรวจสอบ)  
  2. **จำนวนเคส:**  
     - หน่วยทดสอบต่อคลาส ≥ 5 เคส (cover ctor, dtor, public API, edge cases, exception)  
     - ฟังก์ชันที่มี branching ควรมี test case ครอบคลุมทุก branch อย่างน้อยหนึ่งครั้ง  
  3. **Integration test:** อย่างน้อย 1 ชุดที่ตรวจสอบการทำงานร่วมของโมดูลหลัก (เช่น I/O + business logic)  
  4. **Performance regression:** ใช้ `benchmark` library หรือ `Google Benchmark` เพื่อตรวจสอบว่าไม่มีการเพิ่ม latency เกิน 10 % เมื่อมีการเปลี่ยนแปลงโค้ดสำคัญ  

- **การรัน:** `ctest --output-on-failure` ผ่าน CI pipeline (GitHub Actions, GitLab CI, หรือ Jenkins)  

---

## 6) คุณภาพโค้ด — lint/format/type-check ที่ต้องผ่านก่อน merge

| ขั้นตอน | เครื่องมือ | คำสั่งตัวอย่าง | เกณฑ์ผ่าน |
|--------|------------|----------------|------------|
| **Static analysis** | `clang-tidy` | `clang-tidy -p build src/**/*.cpp` | ไม่มี warning ที่ระดับ `error` หรือ `warning` ที่ตั้งค่าเป็น `-warnings-as-errors` |
| **Formatting** | `clang-format` | `clang-format -dry-run -Werror src/**/*.cpp include/**/*.hpp` | ไม่มีไฟล์ที่ไม่ตรงกับ style |
| **Code style** | `cpplint` (optional) | `cpplint src/**/*.cpp include/**/*.hpp` | ไม่มี error‑level warnings |
| **Type‑checking** | `cppcheck` | `cppcheck --enable=all --project=compile_commands.json` | ไม่มี `error` หรือ `warning` ที่ระดับ `high` |
| **Build verification** | CMake/CTest | `cmake --build . && ctest` | ทั้ง build และ test ต้องสำเร็จ 100 % |

> **NOTE:** CI ต้องทำขั้นตอนทั้งหมดแบบ **fail fast** – หากขั้นตอนใดล้มเหลว, PR จะไม่สามารถ merge ได้  

---

## 7) เช็กลิสต์ก่อนส่งงาน — 6 ข้อ เป็น checkbox

- [ ] เวอร์ชัน C++20 ถูกกำหนดใน `CMakeLists.txt` (`CMAKE_CXX_STANDARD 20`)  
- [ ] ลินท์ (`clang-tidy`) และฟอร์แมต (`clang-format`) ผ่านทั้งหมดโดยไม่มี error  
- [ ] มี unit test ครอบคลุม ≥ 80 % ของโค้ดและทุก public API มีอย่างน้อย 5 test case  
- [ ] การจัดการข้อผิดพลาดใช้ exception ตามมาตรฐานและมี comment ระบุประเภท exception  
- [ ] ไม่มี `using namespace std;` ในไฟล์หัวและไฟล์ซอร์สระดับ global  
- [ ] เอกสาร API (`///` หรือ Doxygen) ครบสำหรับทุกฟังก์ชัน public และมีตัวอย่างการใช้  

---
