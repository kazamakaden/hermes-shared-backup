# C# 12 (.NET 8) — มาตรฐานการเขียนโค้ด (ทีม Agent Ka)

> สร้างโดย engine `groq` · 2026-11-15 15:04 · ใช้กับ bin/gen_code.py

## 1) เวอร์ชันที่ล็อก — ระบุเวอร์ชันและเครื่องมือมาตรฐาน (build/test/lint)

- **C#**: 12.0  
- **.NET**: 8.0 (SDK 8.0.x)  
- **Build**: `dotnet build` (แบบ Release)  
- **Test**: `dotnet test` (ใช้ xUnit)  
- **Lint / Format**: `dotnet format` + `dotnet analyzers` (Microsoft.CodeAnalysis.FxCopAnalyzers)  
- **CI**: GitHub Actions / Azure Pipelines – รัน `dotnet restore`, `dotnet build`, `dotnet test`, `dotnet format --verify-no-changes`

---

## 2) กติกาบังคับ — 5‑8 ข้อ ที่ห้าม/ต้องทำ

1. **ห้าม**ใช้ `var` ในกรณีที่ประเภทไม่ชัดเจนจากค่าเริ่มต้น (ต้องระบุประเภทอย่างชัดเจน)  
2. **ต้อง**ใช้ `async`/`await` สำหรับ I/O ที่อาจบล็อก (เช่น DB, HTTP) และกำหนด `CancellationToken` เสมอ  
3. **ห้าม**ใช้ `null` reference โดยไม่ได้ตรวจสอบ (เปิด `nullable` reference types)  
4. **ต้อง**ทำการจับ `Exception` ที่เฉพาะเจาะจง (เช่น `ArgumentException`, `InvalidOperationException`) ไม่จับ `Exception` ทั่วไป  
5. **ห้าม**ใช้ `goto`, `dynamic` หรือ `unsafe` เว้นแต่ในโค้ดที่จำเป็นต้องทำ low‑level อย่างชัดเจนและมีรีวิวพิเศษ  
6. **ต้อง**ตั้งค่า `readonly`/`const` ให้กับค่าที่ไม่เปลี่ยนแปลงและใช้ `record` สำหรับ DTO ที่เป็น immutable  
7. **ห้าม**สร้าง class ที่ไม่มีการทำ unit test อย่างน้อย 80 % coverage  
8. **ต้อง**ตั้งค่า `logging` ด้วย `ILogger<T>` และหลีกเลี่ยงการใช้ `Console.WriteLine` ใน production code  

---

## 3) โครงสร้างโปรเจกต์ — โฟลเดอร์/ไฟล์มาตรฐาน พร้อมหน้าที่สั้น ๆ

```
/src
│   ├─ /MyApp.Api                 // ASP.NET Core Web API
│   │   ├─ Program.cs             // entry point, host building
│   │   ├─ appsettings.json       // configuration
│   │   └─ Controllers/
│   │        └─ WeatherForecastController.cs
│   │
│   ├─ /MyApp.Core                // Domain & business logic
│   │   ├─ Entities/              // POCO / record
│   │   ├─ Interfaces/            // IRepository, IService
│   │   └─ Services/              // implementation ของ business logic
│   │
│   ├─ /MyApp.Infrastructure       // Data access, external integrations
│   │   ├─ Data/                  // DbContext, migrations
│   │   ├─ Repositories/          // EF Core implementations
│   │   └─ External/              // HTTP clients, message bus
│   │
│   └─ /MyApp.Common               // Shared utilities, extensions, constants
│        ├─ Extensions/
│        └─ Guard.cs               // guard clauses
│
/tests
│   ├─ /MyApp.Api.Tests           // integration tests for API
│   ├─ /MyApp.Core.Tests          // unit tests for services/domain
│   └─ /MyApp.Infrastructure.Tests// unit tests for repos & adapters
│
/build
│   └─ ci.yml                     // GitHub Actions workflow
│
/tools
│   └─ dotnet-format.json         // custom formatting rules
│
.gitignore
README.md
Directory.Build.props              // common MSBuild properties (target framework, nullable)
```

---

## 4) การจัดการข้อผิดพลาด — วิธีที่ถูกของภาษานี้ 1 วิธีหลัก + ตัวอย่างรูปแบบ (pseudo หรือสั้น)

**หลักการ:** ใช้ **Exception Filtering** ร่วมกับ **Domain‑specific exception types** เพื่อแยกการจัดการตามบริบท

```csharp
public async Task<UserDto> GetUserAsync(Guid id, CancellationToken ct)
{
    try
    {
        var user = await _userRepository.FindAsync(id, ct);
        if (user is null)
            throw new NotFoundException($"User {id} not found");

        return _mapper.Map<UserDto>(user);
    }
    // จัดการเฉพาะกรณีที่เป็น NotFoundException
    catch (Exception ex) when (ex is NotFoundException)
    {
        _logger.LogWarning(ex, "User not found");
        throw;   // re‑throw เพื่อให้ middleware จัดการ response 404
    }
    // จัดการข้อผิดพลาดที่เป็น ValidationException
    catch (Exception ex) when (ex is ValidationException ve)
    {
        _logger.LogError(ve, "Validation failed");
        throw new BadRequestException(ve.Message);
    }
}
```

- ใช้ `when` filter เพื่อทำให้ **catch block** ทำงานเฉพาะกับชนิดที่ต้องการ
- ไม่ทำการ swallow exception โดยไม่มีการ log หรือแปลงใหม่
- ให้ middleware (เช่น `ProblemDetailsMiddleware`) สร้าง HTTP response ที่เหมาะสม

---

## 5) เทสต์ — เฟรมเวิร์กที่ใช้ + ข้อกำหนดขั้นต่ำ (จำนวนเคส/สิ่งที่ต้องครอบ)

- **Framework:** xUnit + `Microsoft.NET.Test.Sdk` + `coverlet.collector` (code coverage)  
- **Mocking:** Moq (หรือ NSubstitute)  
- **Assertions:** FluentAssertions  

**ข้อกำหนดขั้นต่ำ**

| ประเภทเทสต์ | จำนวนขั้นต่ำ | ครอบคลุม |
|------------|--------------|----------|
| Unit Test  | 1 case ต่อ method (ขั้นต่ำ 80 % line coverage) | Business logic, validation, exception paths |
| Integration Test | 1 case ต่อ endpoint (POST/GET/PUT/DELETE) | API routing, model binding, middleware |
| Performance / Load | 1 case สำหรับ critical path (เช่น batch job) | ตรวจสอบว่าเวลา response ≤ SLA |
| Security | 1 case ตรวจสอบการป้องกัน **SQL Injection** / **XSS** ผ่าน integration test | ใช้ test server เพื่อตรวจสอบ response header |

---

## 6) คุณภาพโค้ด — lint/format/type‑check ที่ต้องผ่านก่อน merge

| เครื่องมือ | กฎหลัก | ผลลัพธ์ที่ต้องเป็น “Pass” |
|-----------|--------|---------------------------|
| **dotnet format** | ใช้ไฟล์ `dotnet-format.json` ที่กำหนด **dotnet_style_qualification_for_field = true**, **csharp_new_line_before_open_brace = true** ฯลฯ | No formatting changes detected (`--verify-no-changes`) |
| **Roslyn Analyzers** (FxCopAnalyzers) | `CA1303` (localize strings), `CA2007` (configure await), `CA1822` (mark members as static) ฯลฯ | ไม่มี warning ระดับ `warning` หรือ `error` |
| **Nullable Reference Types** | `#nullable enable` ในทุกไฟล์ | ไม่มี warnings `CS8618`, `CS8602` ฯลฯ |
| **StyleCopAnalyzers** | การจัดเรียง `using` (system first), ชื่อ namespace, ชื่อไฟล์ตรงกับชนิด | ไม่มี violation |
| **Code Coverage** (Coverlet) | ≥ 80 % line coverage, ≥ 70 % branch coverage | รายงาน coverage ผ่าน pipeline |
| **SonarQube / GitHub CodeQL** (optional) | No new bugs, security hotspots, or code smells | “Clean” scan report |

---

## 7) เช็กลิสต์ก่อนส่งงาน — 6 ข้อ เป็น checkbox

- [ ] โค้ดผ่าน `dotnet build -c Release` ไม่มี error  
- [ ] ทุกไฟล์ผ่าน `dotnet format --verify-no-changes`  
- [ ] Unit test coverage ≥ 80 % และทั้งหมด **pass** (`dotnet test`)  
- [ ] ไม่มี warning จาก Roslyn / StyleCop analyzers (`dotnet build` แสดงเพียง 0 warnings)  
- [ ] Documentation (XML comments) ครอบคลุม public API ที่สำคัญ  
- [ ] Pull Request มี **review** อย่างน้อย 2 คน และผ่าน CI pipeline ทั้งหมด
