# Java 21 LTS — มาตรฐานการเขียนโค้ด (ทีม Agent Ka)

> สร้างโดย engine `groq` · 2026-11-15 15:02 · ใช้กับ bin/gen_code.py

## 1) เวอร์ชันที่ล็อก — ระบุเวอร์ชันและเครื่องมือมาตรฐาน (build/test/lint)  
- **Java:** 21 LTS (JDK 21)  
- **Build:** Maven 3.9.x (pom.xml) หรือ Gradle 8.x (build.gradle.kts) – ต้อง lock เวอร์ชัน plugin ทั้งหมดใน `dependencyManagement` / `versions`  
- **Test:** JUnit 5.10, Mockito 5, Testcontainers 1.19 (ถ้าใช้ Docker)  
- **Lint / Static Analysis:** SpotBugs 4.8, Checkstyle 10.12, PMD 6.55, Error Prone 2.23  

---

## 2) กติกาบังคับ — 5‑8 ข้อ ที่ห้าม/ต้องทำ  
1. **ห้าม**ใช้ raw types หรือ unchecked conversion ที่ไม่ได้ suppress ด้วย `@SuppressWarnings("unchecked")`  
2. **ต้อง**ใช้ `record` สำหรับ DTO ที่ไม่มี behaviour พิเศษ (Java 21)  
3. **ห้าม**ใช้ `null` เพื่อส่งค่า – ใช้ `Optional<T>` หรือ `java.util.Objects.requireNonNull` แทน  
4. **ต้อง**จัดการ `Exception` ด้วย `try‑with‑resources` หรือ `finally` ที่ปิด resource อย่างถูกต้อง  
5. **ห้าม**เขียน `catch (Exception e)` ที่ swallow error – ต้องทำอย่างน้อย `log` แล้ว `throw` หรือแปลงเป็น custom exception ที่มี context  
6. **ต้อง**ตั้งค่า `final` ให้กับทุก field ที่ไม่ได้เปลี่ยนแปลงหลังการสร้าง (immutability)  
7. **ห้าม**ใช้ `System.out.println` ใน production code – ใช้ SLF4J + Logback (หรือ Log4j2) แทน  
8. **ต้อง**ทำให้ทุก public API มี JavaDoc ที่อธิบายพารามิเตอร์, return, และ thrown exceptions  

---

## 3) โครงสร้างโปรเจกต์ — โฟลเดอร์/ไฟล์มาตรฐาน พร้อมหน้าที่สั้น ๆ  
```
my-app/
├─ src/
│  ├─ main/
│  │  ├─ java/                 # โค้ดแอปพลิเคชัน (package ตาม domain)
│  │  ├─ resources/            # คอนฟิก, static files, logback.xml
│  └─ test/
│     ├─ java/                 # unit / integration test
│     └─ resources/            # test‑specific resources
├─ pom.xml (หรือ build.gradle.kts)   # dependency & plugin lock
├─ .checkstyle.xml            # กฎ Checkstyle
├─ spotbugs-exclude.xml       # ยกเว้น false‑positive
├─ .github/
│  └─ workflows/
│     └─ ci.yml               # GitHub Actions: compile, test, lint, sonar
└─ README.md
```

---

## 4) การจัดการข้อผิดพลาด — วิธีที่ถูกของภาษานี้ 1 วิธีหลัก + ตัวอย่างรูปแบบ  
**หลักการ:** ใช้ **checked exception** สำหรับข้อผิดพลาดที่คาดว่าจะเกิดได้และต้องการให้ caller จัดการ, ใช้ **unchecked exception** (RuntimeException) สำหรับข้อผิดพลาดโปรแกรม (logic error)  

```java
public class FileProcessingService {

    // checked exception – caller ต้องทำ try‑catch หรือ declare
    public void process(Path file) throws IOException {
        try (var reader = Files.newBufferedReader(file)) {
            // ทำงานกับไฟล์
        } catch (IOException e) {
            // เพิ่ม context ก่อนโยนต่อ
            throw new IOException("Failed to process file: " + file, e);
        }
    }
}
```

---

## 5) เทสต์ — เฟรมเวิร์กที่ใช้ + ข้อกำหนดขั้นต่ำ (จำนวนเคส/สิ่งที่ต้องครอบ)  
- **Framework:** JUnit 5 (Jupiter) + Mockito + AssertJ  
- **ขั้นต่ำ:**  
  1. **Unit test coverage** ≥ 80 % ของบรรทัดโค้ด (เช็คด้วย JaCoCo)  
  2. ทุก public method ต้องมีอย่างน้อย **หนึ่ง** test case ครอบคลุม **ปกติ** และ **exception** path  
  3. Integration test สำหรับทุก API ที่มีการติดต่อกับ database หรือ external service (ใช้ Testcontainers)  
  4. การทดสอบ concurrency ต้องมีอย่างน้อย **หนึ่ง** test ที่ตรวจสอบ thread‑safety (ถ้ามี)  

---

## 6) คุณภาพโค้ด — lint/format/type-check ที่ต้องผ่านก่อน merge  
- **Format:** Google Java Format 1.15 (`google-java-format`) – ต้องผ่าน `mvn formatter:validate` หรือ `./gradlew spotlessCheck`  
- **Lint:** Checkstyle (Google style) + PMD (basic rules) – ทุก error ต้องเป็น **FAIL** (ไม่มี warning)  
- **Static analysis:** SpotBugs + Error Prone – ต้องไม่มี **high** severity issue; **medium** severity ต้องได้รับ review และยืนยันว่าปลอดภัย  
- **Type‑check:** ใช้ `javac -Xlint:all -Werror` เพื่อให้ warnings กลายเป็น errors  

---

## 7) เช็กลิสต์ก่อนส่งงาน — 6 ข้อ เป็น checkbox  
- [ ] โค้ดคอมไพล์ผ่าน `mvn clean verify` (หรือ `./gradlew build`)  
- [ ] ครอบคลุม unit test ≥ 80 % (JaCoCo)  
- [ ] ไม่มี Checkstyle / PMD / SpotBugs error (ระดับ high)  
- [ ] ทุก public API มี JavaDoc ครบถ้วน  
- [ ] ใช้ `final`/`record`/`Optional` ตามกติกาบังคับ  
- [ ] CI pipeline (GitHub Actions) ผ่านทุก stage (compile, test, lint, sonar)
