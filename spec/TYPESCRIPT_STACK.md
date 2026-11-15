# TypeScript 5.x (strict) — มาตรฐานการเขียนโค้ด (ทีม Agent Ka)

> สร้างโดย engine `groq` · 2026-11-15 15:01 · ใช้กับ bin/gen_code.py

## 1) เวอร์ชันที่ล็อก — ระบุเวอร์ชันและเครื่องมือมาตรฐาน (build/test/lint)

- **TypeScript**: `5.x` (enable `"strict": true` ใน `tsconfig.json`)
- **Node.js**: `>=20.0.0`
- **Package manager**: `npm 10.x` หรือ `pnpm 9.x`
- **Build**: `esbuild` `0.21.x` (หรือ `vite` `5.x` หากเป็น SPA)
- **Test runner**: `vitest` `1.x`
- **Lint/Format**: `eslint` `9.x` + `@typescript-eslint/parser` `7.x`, `prettier` `3.x`

```json
// ตัวอย่าง tsconfig.json
{
  "compilerOptions": {
    "target": "ES2022",
    "module": "ESNext",
    "strict": true,
    "noImplicitAny": true,
    "noImplicitReturns": true,
    "noUnusedLocals": true,
    "noUnusedParameters": true,
    "skipLibCheck": true,
    "forceConsistentCasingInFileNames": true,
    "moduleResolution": "NodeNext",
    "esModuleInterop": true,
    "resolveJsonModule": true,
    "sourceMap": true,
    "outDir": "./dist"
  },
  "include": ["src"]
}
```

---

## 2) กติกาบังคับ — 5‑8 ข้อ ที่ห้าม/ต้องทำ

1. **ห้าม**ใช้ `any` หรือ `unknown` โดยไม่ได้ทำ type‑guard ก่อน
2. **ต้อง**ประกาศประเภทของฟังก์ชัน (parameter + return) เสมอ; อย่าพึ่งพา inference ทั้งหมด
3. **ห้าม**ใช้ `null`/`undefined` ผสมกันโดยไม่มี `strictNullChecks` ตรวจสอบ
4. **ต้อง**ใช้ `try…catch` ร่วมกับ `Error` ที่สืบทอดจาก `CustomError` สำหรับ error domain ของแอป
5. **ห้าม**ใช้ `require` หรือ `module.exports`; ใช้ ES module (`import` / `export`) เท่านั้น
6. **ต้อง**ตั้งค่า `eslint` rule `@typescript-eslint/no-explicit-any`, `no-console` (เฉพาะใน production)
7. **ห้าม**ใช้ `Object` หรือ `Function` เป็น type generic; ใช้ `Record<string, unknown>` หรือ `(...args: any[]) => unknown` แทน
8. **ต้อง**ทำให้ทุกฟังก์ชันเป็น pure หรือระบุ side‑effect อย่างชัดเจน (เช่น ใช้ `/* @sideEffect */` comment)

---

## 3) โครงสร้างโปรเจกต์ — โฟลเดอร์/ไฟล์มาตรฐาน พร้อมหน้าที่สั้น ๆ

```
my-app/
│
├─ src/                     # โค้ดต้นฉบับ
│   ├─ index.ts             # entry point
│   ├─ main.ts              # bootstrap ของแอป
│   ├─ config/              # การตั้งค่า (environment, constants)
│   │   └─ index.ts
│   ├─ services/            # business logic / API client
│   │   └─ *.service.ts
│   ├─ models/              # interfaces & type definitions
│   │   └─ *.model.ts
│   ├─ utils/               # ฟังก์ชันช่วยเหลือ (pure)
│   │   └─ *.util.ts
│   ├─ hooks/ (สำหรับ React) # custom hooks
│   └─ components/          # UI components (ถ้ามี)
│
├─ tests/                   # test suites
│   └─ *.spec.ts
│
├─ scripts/                 # สคริปต์ build / lint / release
│   └─ *.ts
│
├─ .eslintrc.cjs            # config ของ ESLint
├─ .prettierrc              # config ของ Prettier
├─ tsconfig.json
├─ vitest.config.ts
└─ package.json
```

---

## 4) การจัดการข้อผิดพลาด — วิธีที่ถูกของภาษานี้ 1 วิธีหลัก + ตัวอย่างรูปแบบ

**หลักการ:** ใช้ `Error` subclass ร่วมกับ `Result<T, E>` แบบ functional (หรือ `Either`) เพื่อบังคับให้ผู้เรียกต้องจัดการ error ก่อนใช้ค่า

```ts
// errors.ts
export class AppError extends Error {
  constructor(public readonly code: string, message: string) {
    super(message);
    this.name = 'AppError';
  }
}

// result.ts (pseudo)
export type Result<T> = { ok: true; value: T } | { ok: false; error: AppError };

// ตัวอย่างฟังก์ชัน
function parseJson(json: string): Result<object> {
  try {
    const obj = JSON.parse(json);
    return { ok: true, value: obj };
  } catch (e) {
    return {
      ok: false,
      error: new AppError('JSON_PARSE_ERROR', 'Invalid JSON string')
    };
  }
}

// การใช้
const res = parseJson(input);
if (!res.ok) {
  // จัดการ error ที่นี่ (log, throw, หรือแปลงเป็น response)
  console.error(res.error.code, res.error.message);
  throw res.error;
}
const data = res.value; // ได้ type‑safe object แล้ว
```

---

## 5) เทสต์ — เฟรมเวิร์กที่ใช้ + ข้อกำหนดขั้นต่ำ (จำนวนเคส/สิ่งที่ต้องครอบ)

- **Framework**: `vitest` (รวมกับ `@testing-library` หากเป็น UI)
- **Assertion**: `expect` จาก Vitest
- **Coverage**: ใช้ `c8` หรือ `nyc` เพื่อให้ได้ **≥ 80%** ของทุกไฟล์ (`lines`, `functions`, `branches`)

**ขั้นต่ำ**  
1. **Unit tests**: อย่างน้อย **หนึ่งเคส** ต่อ public function / method  
2. **Integration tests**: ครอบคลุมทุก service ที่ติดต่อกับภายนอก (mock ด้วย `vi.mock`)  
3. **Edge cases**: ตรวจสอบ error path อย่างน้อย 1 เคสต่อ `Result` หรือ `throw` branch  
4. **Type safety test**: ใช้ `tsd` ตรวจสอบว่าชนิดที่ส่งออกตรงกับที่กำหนด (optional)  

```json
// ตัวอย่าง script ใน package.json
{
  "scripts": {
    "test": "vitest run --coverage",
    "test:watch": "vitest"
  }
}
```

---

## 6) คุณภาพโค้ด — lint/format/type-check ที่ต้องผ่านก่อน merge

| ขั้นตอน                | คำสั่ง (npm script)          | ผลลัพธ์ที่ต้องเป็น 0 |
|----------------------|-----------------------------|----------------------|
| Type checking        | `npm run type-check` (tsc --noEmit) | ไม่มี error |
| Lint                 | `npm run lint` (eslint src --ext .ts) | 0 lint error |
| Format check         | `npm run format:check` (prettier --check .) | 0 formatting issue |
| Test + coverage      | `npm test` (vitest --coverage) | coverage ≥ 80% |
| Build (optional)     | `npm run build` (esbuild)   | สร้างสำเร็จไม่มี error |

*Merge guard* (GitHub Actions หรือ GitLab CI) ควรรันขั้นตอนทั้งหมดโดยอัตโนมัติและบล็อก PR หากมีการล้มเหลว

---

## 7) เช็คลิสต์ก่อนส่งงาน

- [ ] โค้ดทั้งหมดผ่าน `tsc --noEmit` (strict mode)
- [ ] ไม่มี `any` / `unknown` ที่ไม่ได้ guard
- [ ] Lint (`eslint`) ผ่าน 0 error, 0 warning
- [ ] Format (`prettier`) ผ่านทุกไฟล์
- [ ] Test ครอบคลุม ≥ 80% ของโค้ด, ทุกกรณี error มีการทดสอบ
- [ ] `README.md` มีคำอธิบายการรัน build/test/lint อย่างครบถ้วน
