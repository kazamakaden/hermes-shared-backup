# HOUSE_RULES — กฎเหล็กของทีม (ทุก agent ต้องอ่านก่อนเขียนโค้ด)

> ไฟล์นี้น้ำหนักเท่าคำสั่งของเจ้าของ ถ้าขัดกับ spec ภาษา ให้ HOUSE_RULES ชนะ และต้องถามก่อนจะทำต่อ

## 1) Stack ที่อนุญาต
- Frontend: **React + TypeScript (strict) + Tailwind + shadcn/ui**
- Backend: **Rust (axum) + sqlx** · ฐานข้อมูล **SQLite → PostgreSQL**
- ห้ามเพิ่ม dependency ใหม่เอง ถ้าจำเป็นต้องบอกเหตุผล + ขนาด + ทางเลือก

## 2) ของต้องห้าม (ห้ามเด็ดขาด)
1. `unwrap()` / `expect()` ในเส้นทางที่รับ input จากผู้ใช้
2. `any` ใน TypeScript (ใช้ `unknown` + narrow)
3. ORM และ SQL ต่อสตริง (ต้อง `sqlx::query!`/`query_as!`)
4. `console.log` / `print()` ค้างในโค้ดที่ส่งงาน
5. `unsafe` ใน Rust และ `eval`/`innerHTML` ใน frontend
6. ใส่ตัวเลข/ราคา/ขีดความสามารถในเอกสารโดยไม่มีแหล่งอ้างอิง

## 3) รูปแบบ API (ทุก endpoint)
- สำเร็จ: `200` + JSON ตรง type · สร้างใหม่: `201`
- ไม่พบ: `404` + `{"error": "..."}` · input ผิด: `422` · ภายในพัง: `500` (ไม่ leak internals)
- ชื่อ field: `camelCase` ฝั่ง TS, `snake_case` ฝั่ง DB/Rust (แปลงด้วย `#[serde(rename_all)]`)

## 4) เทสต์ (ขาดไม่ได้)
- Rust: ≥3 `#[tokio::test]` ยิง router ด้วย `tower::ServiceExt::oneshot` (happy path, 404, 422)
- TS: `tsc --noEmit` + `npm run build` ผ่าน
- ทุกงานต้องรัน `cargo clippy -- -D warnings` และ `ruff`/`eslint` ตามภาษา

## 5) ก่อนส่งงานทุกครั้ง (Definition of Done)
- [ ] คอมไพล์/ไทป์ผ่าน
- [ ] เทสต์ผ่านตามจำนวนขั้นต่ำ
- [ ] ไม่มีของต้องห้ามในข้อ 2
- [ ] มี doc comment/คำอธิบายสั้น ๆ ในฟังก์ชันสาธารณะ
- [ ] ไม่มีไฟล์ขยะ (target/, node_modules/, .env, ไฟล์ทดสอบชั่วคราว)
- [ ] ถ้ามีตัวเลขในคำอธิบาย ต้องมีแหล่งอ้างอิง

## 6) ภาษาไทยในงานที่ส่ง Kamin
- ตอบไทย กระชับ มีตัวเลข/หลักฐาน · ห้ามคำเปรียบเทียบ (ที่สุด/ดีกว่า/การันตี) ถ้าไม่มีตัวเลขรองรับ
- รายงานปิดท้ายด้วย: ทำอะไร / ได้อะไร / ติดอะไร / ต่ออะไร
