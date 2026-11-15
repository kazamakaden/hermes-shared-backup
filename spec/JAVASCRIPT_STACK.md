# JavaScript (ES2024, Node 22+) — มาตรฐานการเขียนโค้ด (ทีม Agent Ka)

> สร้างโดย engine `groq` · 2026-11-15 15:01 · ใช้กับ bin/gen_code.py

## 1) เวอร์ชันที่ล็อก — ระบุเวอร์ชันและเครื่องมือมาตรฐาน (build/test/lint)

- **Node.js**: `v22.x` (LTS)  
- **ECMAScript**: `ES2024` (ใช้ฟีเจอร์ `class fields`, `top‑level await`, `import assertions` ฯลฯ)  
- **Package manager**: `npm@10` หรือ `pnpm@9` (lockfile ต้องเป็น `package-lock.json` หรือ `pnpm-lock.yaml`)  
- **Build**: `esbuild` หรือ `swc` (ตั้งค่า `target: es2024`)  
- **Test runner**: `vitest@2` (รองรับ ESM)  
- **Lint**: `eslint@9` + `eslint-config-standard` (รวม `eslint-plugin-node`, `eslint-plugin-import`)  
- **Formatter**: `prettier@3` (config `singleQuote: true`, `trailingComma: "all"`)  
- **Type checking**: `typescript@5.6` (ใช้โหมด `allowJs` + `checkJs` เพื่อให้ตรวจสอบไฟล์ `.js` ด้วย)  

---

## 2) กติกาบังคับ — 5‑8 ข้อ ที่ห้าม/ต้องทำ

1. **ห้าม**ใช้ `var` — ต้องใช้ `let` หรือ `const` เท่านั้น.  
2. **ห้าม**ใช้ callback แบบ “callback hell” — ต้องใช้ `async/await` หรือ Promise chain ที่อ่านง่าย.  
3. **ต้อง**จัดการ error ด้วย `try…catch` ภายใน async function หรือใช้ `promise.catch`.  
4. **ห้าม**ใช้ `any` (ใน TypeScript‑checked JS) — ต้องระบุประเภทให้ชัดเจนหรือใช้ `unknown`.  
5. **ต้อง**ตั้งค่า `strict` mode (`"use strict";`) ในทุกไฟล์หรือผ่าน `node --strict`.  
6. **ห้าม**ใช้ mutable global variables — ทุกตัวแปรที่ต้องแชร์ต้องอยู่ในโมดูลหรือ DI container.  
7. **ต้อง**เขียน JSDoc ที่ระบุประเภท input/output ของฟังก์ชันสำคัญ (เพื่อให้ `tsc` ตรวจสอบ).  
8. **ห้าม**ใช้ `console.log` ใน production code — ใช้ logger ที่ผ่าน abstraction (`logger.info`, `logger.error`).  

---

## 3) โครงสร้างโปรเจกต์ — โฟลเดอร์/ไฟล์มาตรฐาน พร้อมหน้าที่สั้น ๆ

```
my-project/
├─ src/                # โค้ดแอปพลิเคชันหลัก
│   ├─ index.js        # entry point (top‑level await)
│   ├─ config/         # การตั้งค่า (env, logger, db)
│   ├─ services/       # business logic แยกตาม domain
│   ├─ controllers/    # handler สำหรับ request/response
│   └─ utils/          # ฟังก์ชันช่วยเหลือทั่วไป
├─ test/               # เทสต์หน่วยและ integration
│   ├─ unit/           # unit tests (vitest)
│   └─ integration/    # integration tests
├─ .eslintrc.cjs       # กฎ lint
├─ .prettierrc.cjs     # กฎ format
├─ tsconfig.json       # ตั้งค่า type‑checking สำหรับ .js
├─ vitest.config.ts   # การตั้งค่า Vitest
├─ package.json        # dependencies + script (build, test, lint, format)
└─ README.md           # คู่มือสั้น ๆ (ไม่รวมคัมภีร์)
```

---

## 4) การจัดการข้อผิดพลาด — วิธีที่ถูกของภาษานี้ 1 วิธีหลัก + ตัวอย่างรูปแบบ (pseudo หรือสั้น)

**หลักการ:** ใช้ `try…catch` รอบฟังก์ชัน async ทุกครั้งที่ทำ I/O หรือเรียก service ภายนอก แล้วส่ง error ไปยัง error‑handling middleware / logger อย่างสม่ำเสมอ  

```js
// pseudo
async function fetchUser(id) {
  try {
    const raw = await db.query('SELECT * FROM users WHERE id = ?', [id]);
    return raw[0];
  } catch (err) {
    // เพิ่ม context แล้วโยนต่อ
    const wrapped = new Error(`fetchUser(${id}) failed`);
    wrapped.cause = err;            // Node 22+ supports .cause
    logger.error(wrapped);
    throw wrapped;                  // ให้ upper layer จัดการต่อ
  }
}
```

*ข้อสำคัญ*: อย่า swallow error (`catch {}`) โดยไม่ทำอะไร; ให้บันทึก context แล้ว re‑throw หรือ return ค่า error‑type ที่คาดไว้ (เช่น `Result` หรือ `Either`).

---

## 5) เทสต์ — เฟรมเวิร์กที่ใช้ + ข้อกำหนดขั้นต่ำ (จำนวนเคส/สิ่งที่ต้องครอบ)

- **Framework**: `vitest@2` (รองรับ ESM, TypeScript‑check, snapshot)  
- **Coverage tool**: `c8` (integrated ใน `vitest --coverage`)  
- **ข้อกำหนดขั้นต่ำ**  
  1. **Coverage**: ต้องมี **≥ 80 %** สำหรับ statements, branches, functions, lines.  
  2. **Unit tests**: ทุก public function / method ต้องมีอย่างน้อย **หนึ่ง** test case ที่ตรวจสอบผลลัพธ์ที่ถูกต้องและกรณี error.  
  3. **Integration tests**: ต้องครอบคลุมทุกเส้นทางการทำงานของ API (request → controller → service → DB mock).  
  4. **Test data**: ใช้ fixture หรือ factory ที่แยกออกจากโค้ด production (`test/fixtures/`).  
  5. **Running**: `npm test` ต้องทำให้เสร็จภายใน **30 s** บน CI ที่ใช้ Node 22.  

---

## 6) คุณภาพโค้ด — lint/format/type-check ที่ต้องผ่านก่อน merge

| ขั้นตอน | คำสั่ง (npm script) | เกณฑ์ที่ต้องผ่าน |
|--------|-------------------|-------------------|
| Lint   | `npm run lint`    | ไม่มี error (warnings สามารถตั้งเป็น error ผ่าน `eslint --max-warnings=0`) |
| Format | `npm run format:check` | ทั้งหมดต้องเป็นไปตาม Prettier config (`prettier --check .`) |
| Type‑check | `npm run typecheck` | `tsc --noEmit` ต้องไม่มี error (including JSDoc type errors) |
| Test   | `npm run test -- --coverage` | Coverage ≥ 80 % และทั้งหมดต้องผ่าน |

*Merge rule*: CI pipeline ต้องตรวจสอบว่าทุกขั้นตอนด้านบนสำเร็จ **ครบถ้วน** ก่อนอนุญาต merge.

---

## 7) เช็กลิสต์ก่อนส่งงาน — 6 ข้อ เป็น checkbox

- [ ] โค้ดใช้ `let`/`const` แทน `var` ทุกที่  
- [ ] ทุก async/await มี `try…catch` หรือถูกส่งต่อให้ error‑handler  
- [ ] `npm run lint` ผ่านไม่มี error  
- [ ] `npm run format:check` ผ่านไม่มีไฟล์ที่ไม่ตรง format  
- [ ] `npm run typecheck` ผ่านทั้งหมด  
- [ ] Coverage ≥ 80 % และเทสต์ทั้งหมดผ่านบน CI
