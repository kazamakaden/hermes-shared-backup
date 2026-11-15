# PHP 8.4 — มาตรฐานการเขียนโค้ด (ทีม Agent Ka)

> สร้างโดย engine `groq` · 2026-11-15 15:03 · ใช้กับ bin/gen_code.py

## 1) เวอร์ชันที่ล็อก — ระบุเวอร์ชันและเครื่องมือมาตรฐาน (build/test/lint)

- **PHP** : `8.4.0` (locked in `composer.json` → `"php": "^8.4"` )
- **Composer** : `2.7.x` (dependency management)
- **Build** : `phpunit/phpunit` ≥ `11.0` (ใช้ `vendor/bin/phpunit`)
- **Test** : `PHPUnit` + `Pest` (เลือกอย่างใดอย่างหนึ่ง) – คำสั่ง `vendor/bin/pest` หรือ `vendor/bin/phpunit`
- **Lint/Static Analysis** : `PHPStan` ≥ `2.0`, `Psalm` ≥ `5.0` (เลือกอย่างใดอย่างหนึ่ง) – คำสั่ง `vendor/bin/phpstan analyse` หรือ `vendor/bin/psalm`
- **Format** : `PHP_CodeSniffer` (PSR‑12) + `PHP-CS-Fixer` (optional) – คำสั่ง `vendor/bin/phpcs` / `vendor/bin/phpcbf`

---

## 2) กติกาบังคับ — 5‑8 ข้อ ที่ห้าม/ต้องทำ

1. **ห้าม**ใช้ `var` หรือ `global` variable ภายนอก scope (ต้องใช้ DI หรือ static method ที่มีการ inject)  
2. **ต้อง**ใช้ type declaration ทุกระดับ (parameter, return, property) – `strict_types=1` ต้องเปิดในทุกไฟล์  
3. **ห้าม**ใช้ `@` error‑suppression operator (เช่น `@file_get_contents`) – ให้จัดการด้วย `try/catch`  
4. **ต้อง**ใช้ `match` แทน `switch` หากต้องการเปรียบเทียบค่าแบบ strict  
5. **ห้าม**ใช้ฟังก์ชันที่ล้าสมัยหรือ deprecated (เช่น `each()`, `create_function()`)  
6. **ต้อง**ใช้ `nullsafe operator` (`?->`) แทนการตรวจสอบ `null` หลายบรรทัด  
7. **ห้าม**เขียน SQL แบบ concatenation – ต้องใช้ prepared statements (PDO) หรือ query builder  
8. **ต้อง**จัดการ exception ทุกระดับโดย **rethrow** หรือ **log** (ไม่ให้ exception หลุดโดยไม่มีการจับ)

---

## 3) โครงสร้างโปรเจกต์ — โฟลเดอร์/ไฟล์มาตรฐาน พร้อมหน้าที่สั้น ๆ

```
/project-root
│
├─ composer.json            # ขึ้นอยู่กับ PHP 8.4, autoload, scripts
├─ phpunit.xml.dist        # การตั้งค่า PHPUnit
├─ phpstan.neon             # การตั้งค่า PHPStan
│
├─ src/                     # โค้ดแอปพลิเคชัน
│   ├─ Controller/          # Controllers (MVC)
│   ├─ Service/             # Business logic
│   ├─ Repository/          # Data access (PDO, ORM)
│   └─ Model/               # DTO / Entity
│
├─ tests/                   # Unit / Integration tests
│   ├─ Unit/
│   └─ Integration/
│
├─ bin/                     # CLI entry points (ex: console)
│
├─ public/                  # เว็บราก (index.php)
│
├─ config/                  # คอนฟิก (dotenv, php config)
│
└─ scripts/                 # CI/CD scripts (build, lint, format)
```

---

## 4) การจัดการข้อผิดพลาด — วิธีที่ถูกของภาษานี้ 1 วิธีหลัก + ตัวอย่างรูปแบบ (pseudo หรือสั้น)

**หลักการ:** ใช้ `try / catch` กับ `Throwable` แล้วบันทึกลง logger (PSR‑3) พร้อม context แล้วตอบกลับหรือ rethrow ตามระดับความสำคัญ  

```php
<?php
declare(strict_types=1);

use Psr\Log\LoggerInterface;

function fetchUser(int $id, LoggerInterface $logger): User
{
    try {
        $stmt = $pdo->prepare('SELECT * FROM users WHERE id = :id');
        $stmt->execute(['id' => $id]);
        $data = $stmt->fetch(PDO::FETCH_ASSOC);
        if ($data === false) {
            throw new NotFoundException("User $id not found");
        }
        return new User($data);
    } catch (PDOException $e) {
        $logger->error('Database error while fetching user', ['id' => $id, 'exception' => $e]);
        throw new RuntimeException('Unable to fetch user', 0, $e);
    } catch (Throwable $e) {
        $logger->critical('Unexpected error', ['exception' => $e]);
        throw $e; // หรือ return fallback object ขึ้นกับ use‑case
    }
}
```

---

## 5) เทสต์ — เฟรมเวิร์กที่ใช้ + ข้อกำหนดขั้นต่ำ (จำนวนเคส/สิ่งที่ต้องครอบ)

- **Framework** : `PHPUnit 11.x` (หรือ `Pest` 2.x) – ต้องกำหนดใน `composer.json` ภายใต้ `require-dev`
- **Coverage Minimum** :  
  - 80 % code coverage (รวม branch)  
  - ทุก public method ต้องมี unit test อย่างน้อย 1 เคส  
- **Test Types** :  
  - Unit tests – ตรวจสอบ logic ธรรมดา  
  - Integration tests – ทดสอบการทำงานร่วมกับ database (ใช้ in‑memory SQLite)  
  - End‑to‑End (optional) – ใช้ `Symfony BrowserKit` หรือ `Pest Plugin`  
- **Naming** : ไฟล์ test ต้องลงท้ายด้วย `Test.php` และอยู่ใน `tests/` ที่สอดคล้องกับ namespace ของ `src/`

---

## 6) คุณภาพโค้ด — lint/format/type‑check ที่ต้องผ่านก่อน merge

| ขั้นตอน | เครื่องมือ | คำสั่ง CI | เกณฑ์ผ่าน |
|--------|-----------|-----------|------------|
| Lint / Syntax | `php -l` | `php -l src/` | 0 error |
| Static Analysis | `PHPStan` (level max) หรือ `Psalm` | `vendor/bin/phpstan analyse` | No errors |
| Coding Standard | `PHP_CodeSniffer` (PSR‑12) | `vendor/bin/phpcs src/` | 0 violations |
| Formatting | `PHP-CS-Fixer` (dry‑run) | `vendor/bin/php-cs-fixer fix --dry-run` | No changes needed |
| Security Scan (optional) | `Rector` หรือ `Psalm` security plugin | `vendor/bin/rector process` | No security warnings |

ทั้งหมดต้องผ่าน **ก่อน** ทำ `git merge` หรือเปิด Pull Request (CI ต้อง status “green”).

---

## 7) เช็คลิสต์ก่อนส่งงาน — 6 ข้อ เป็น checkbox

- [ ] เวอร์ชัน PHP 8.4 และเครื่องมือทั้งหมด (Composer, PHPUnit, PHPStan) ตรงตาม `composer.lock`
- [ ] ทุกไฟล์เปิด `declare(strict_types=1);` และไม่มี `@` suppression
- [ ] ครอบคลุม unit test อย่างน้อย 80 % ของโค้ด (รวม branch coverage)
- [ ] ผ่าน lint, static analysis, และ format ตามมาตรฐาน PSR‑12
- [ ] จัดการ exception ทั้งหมดตามแนวทาง “try/catch → log → rethrow/handle”
- [ ] เอกสาร README มีขั้นตอน build/test/lint อย่างชัดเจน (optional)
