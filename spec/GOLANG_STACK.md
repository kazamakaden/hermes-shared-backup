# Go 1.23 — มาตรฐานการเขียนโค้ด (ทีม Agent Ka)

> สร้างโดย engine `groq` · 2026-11-15 15:05 · ใช้กับ bin/gen_code.py

## 1) เวอร์ชันที่ล็อก — ระบุเวอร์ชันและเครื่องมือมาตรฐาน (build/test/lint)

| รายการ | เวอร์ชัน |
|--------|----------|
| Go    | **1.23** |
| go build   | ใช้ `go build ./...` |
| go test    | ใช้ `go test ./... -cover` |
| golangci-lint | **v1.58** (หรือเวอร์ชันล่าสุดที่รองรับ Go 1.23) |
| gofmt / gofumpt | ใช้ `gofmt -s -w .` หรือ `gofumpt -w .` |
| staticcheck | **v0.5** (ตรวจสอบ static analysis) |

> **หมายเหตุ**: ทุก CI pipeline ควรล็อกเวอร์ชันผ่านไฟล์ `go.mod` และไฟล์คอนฟิกของ `golangci-lint`/`staticcheck` เพื่อความสอดคล้องระหว่างเครื่องพัฒนาและเซิร์ฟเวอร์

---

## 2) กติกาบังคับ — 5‑8 ข้อ ที่ห้าม/ต้องทำ

1. **ห้าม**ใช้ `panic` ในโค้ด production ยกเว้นกรณีที่เป็น fatal error ที่ไม่สามารถกู้คืนได้  
2. **ต้อง**ตรวจสอบ error ทุกครั้งที่รับค่าจากฟังก์ชันที่ส่ง error กลับมา (`if err != nil { … }`)  
3. **ห้าม**ใช้ `global variables` ที่มีสถานะ mutable หากไม่มีเหตุผลที่จำเป็นต้องใช้  
4. **ต้อง**ใช้ context (`context.Context`) สำหรับทุกฟังก์ชันที่ทำ I/O หรือทำงานแบบ asynchronous  
5. **ห้าม**ใช้การแปลงประเภท (type conversion) ที่อาจทำให้ข้อมูลเสีย (`interface{}` → concrete type) โดยไม่มีการตรวจสอบ (`type assertion` หรือ `type switch`)  
6. **ต้อง**ตั้งชื่อแพคเกจให้สั้น, ชัดเจน, และเป็นคำนาม (เช่น `store`, `service`, `handler`)  
7. **ห้าม**มีไฟล์ที่มีความยาวเกิน 400 บรรทัด (ควรแยกเป็นหลายไฟล์)  
8. **ต้อง**ใส่ comment แบบ GoDoc (`// FooBar ทำอะไร...`) สำหรับทุก exported type, function, constant, variable  

---

## 3) โครงสร้างโปรเจกต์ — โฟลเดอร์/ไฟล์มาตรฐาน พร้อมหน้าที่สั้น ๆ

```
myapp/
├─ cmd/                # entry point ของแอป (main packages)
│   └─ myapp/          # main.go ของแอปพลิเคชัน
├─ internal/           # โค้ดที่ใช้เฉพาะภายในโมดูล
│   ├─ config/         # การโหลดและ validation config
│   ├─ domain/         # entity, value objects, business logic
│   ├─ repository/     # implementation ของ data access
│   ├─ service/        # use‑case / application services
│   └─ transport/      # HTTP/gRPC handlers, router
├─ pkg/                # โค้ดที่อาจนำไป reuse ภายนอก (ควรมี GoDoc ครบ)
├─ test/               # integration test, test utilities
├─ api/                # OpenAPI/Proto definition
├─ scripts/            # scripts สำหรับ build, lint, generate ฯลฯ
├─ go.mod
├─ go.sum
├─ .golangci.yml       # config ของ golangci‑lint
└─ Makefile            # คำสั่งสั้นๆ: build, test, lint, fmt
```

---

## 4) การจัดการข้อผิดพลาด — วิธีที่ถูกของภาษานี้ 1 วิธีหลัก + ตัวอย่างรูปแบบ (pseudo หรือสั้น)

**หลักการ:** ใช้ `error` แบบ “wrap” ด้วย `%w` เพื่อคงสาเหตุเดิมและเพิ่ม context

```go
func GetUser(ctx context.Context, id string) (*User, error) {
    user, err := repo.FindByID(ctx, id)
    if err != nil {
        // เพิ่ม context แล้วส่งต่อ
        return nil, fmt.Errorf("GetUser: ไม่พบผู้ใช้ %s: %w", id, err)
    }
    return user, nil
}
```

*ตรวจสอบ error* ด้วย `errors.Is` หรือ `errors.As` ที่ระดับที่ต้องการ

```go
if err := GetUser(ctx, "123"); err != nil {
    if errors.Is(err, sql.ErrNoRows) {
        // จัดการกรณีไม่พบข้อมูล
    } else {
        // log แล้วส่งต่อ
    }
}
```

---

## 5) เทสต์ — เฟรมเวิร์กที่ใช้ + ข้อกำหนดขั้นต่ำ (จำนวนเคส/สิ่งที่ต้องครอบ)

| ประเภท | เครื่องมือ | ข้อกำหนดขั้นต่ำ |
|--------|------------|-------------------|
| Unit Test | `testing` (built‑in) + `testify/assert` | **ทุก exported function** ต้องมีอย่างน้อย 1 test case ครอบคลุมเส้นทางสำคัญ (happy path, error path) |
| Integration Test | `testing` + `dockertest` หรือ `testcontainers-go` | ครอบคลุม **ทุก endpoint** (HTTP/gRPC) อย่างน้อย 1 success case + 1 failure case |
| Benchmark | `testing` (`func BenchmarkXxx(b *testing.B)`) | มี benchmark สำหรับโค้ดที่คาดว่าจะเป็น bottleneck (เช่น DB query, serialization) |
| Coverage | `go test -cover` | **Coverage** อย่างน้อย **80 %** ของไฟล์ source (excluding `cmd/` entry point) |

---

## 6) คุณภาพโค้ด — lint/format/type‑check ที่ต้องผ่านก่อน merge

1. **gofmt / gofumpt** – ทุกไฟล์ต้องผ่าน `gofmt -s -w .` (หรือ `gofumpt -w .`)  
2. **golangci-lint** – ต้องไม่มีข้อผิดพลาดของ `govet`, `staticcheck`, `revive`, `gocritic`, `ineffassign` ฯลฯ  
3. **staticcheck** – ตรวจสอบปัญหา static analysis ทั้งหมด (เช่น unused code, nil‑pointer deref)  
4. **go vet** – ตรวจสอบการใช้ `printf`‑style, คีย์เวิร์ด `copy`, `slice` ฯลฯ  
5. **go build ./...** – คอมไพล์สำเร็จทั้งหมดโดยไม่มี error  
6. **go test ./... -run=^$ -cover** – ต้องไม่มี compilation error ใน test files  

> **CI** ควรทำขั้นตอนข้างต้นทั้งหมดเป็นขั้นตอน “lint‑check” ก่อนให้ merge.

---

## 7) เช็คลิสต์ก่อนส่งงาน — 6 ข้อ เป็น checkbox

- [ ] โค้ดผ่าน `gofmt` / `gofumpt` แล้วไม่มี diff
- [ ] `golangci-lint` รันแล้วไม่มี warning หรือ error
- [ ] มี unit test ครอบคลุม **≥80 %** ของ source file
- [ ] ทุก error ถูกตรวจสอบและห่อหุ้มด้วย context
- [ ] มี `GoDoc` ที่ครบถ้วนสำหรับทุก exported symbol
- [ ] `Makefile` หรือ CI pipeline สามารถ `build`, `test`, `lint` ได้สำเร็จโดยไม่มีข้อผิดพลาด
