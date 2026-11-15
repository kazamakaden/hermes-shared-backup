# RUST + TYPESCRIPT STACK — มาตรฐานการเขียนโค้ด (ให้ AI อ่านก่อนเขียน)

> ไฟล์นี้คือ "สัญญา" ของโปรเจกต์ ใช้แทนการอธิบายซ้ำทุกครั้ง
> เวลาสั่งงาน ให้แนบไฟล์นี้ใน brief เสมอ (bin/gen_code.py ทำให้อัตโนมัติ)

## 1) เวอร์ชันที่ล็อก
```toml
axum = "0.7"
tokio = { version = "1", features = ["rt-multi-thread", "macros"] }
serde = { version = "1", features = ["derive"] }
serde_json = "1"
thiserror = "1"
sqlx = { version = "0.8", features = ["runtime-tokio", "sqlite", "macros", "migrate"] }
ts-rs = "10"
tower = "0.5"           # dev-dependency สำหรับเทสต์ oneshot
```
ห้ามเปลี่ยนเวอร์ชันเอง ห้ามเพิ่ม dependency ที่ไม่อยู่ในรายการโดยไม่ถาม

## 2) กติกา Rust (บังคับ)
1. **ห้าม `.unwrap()` / `.expect()` ในเส้นทางที่รับ input จากผู้ใช้** — ใช้ `?` กับ error type ของเรา
2. ทุก endpoint คืน **error type เดียว** ที่ implement `IntoResponse`:
```rust
#[derive(Debug, thiserror::Error)]
pub enum AppError {
    #[error("not found")] NotFound,
    #[error("bad request: {0}")] BadRequest(String),
    #[error(transparent)] Other(#[from] anyhow::Error),
}
```
3. `main.rs` ต้องบาง — ซอยเป็น `routes/`, `state.rs`, `error.rs`, `models.rs`
4. State ใช้ `#[derive(Clone)] struct AppState { db: SqlitePool }` หรือ `Arc<Mutex<...>>` สำหรับ in-memory
5. ฟังก์ชันสาธารณะต้องมี `///` doc comment 1 บรรทัด
6. หลีกเลี่ยง `clone()` ที่ไม่จำเป็น และห้าม `unsafe`

## 3) สัญญา API (บังคับ)
- สำเร็จ: `200` + JSON ตรง type
- สร้างใหม่: `201` + JSON ของ object ที่สร้าง
- ไม่พบ: `404` + `{"error": "..."}`
- input ผิด: `422` + `{"error": "..."}`
- ภายในพัง: `500` + `{"error": "..."}` (ห้าม leak รายละเอียด internal)

## 4) SQL
- ใช้ `sqlx::query!` หรือ `query_as!` (ตรวจตอน compile) ไม่ใช่ SQL ต่อสตริง
- migration ทุกครั้ง: `migrations/<timestamp>_<name>.sql`
- คอลัมน์เวลาใช้ TEXT ISO-8601 (SQLite) หรือ TIMESTAMPTZ (Postgres)

## 5) TypeScript
- type ของ API **generate จาก Rust** ด้วย `#[derive(TS)] #[ts(export)]` → `web/src/types.ts`
- ห้ามประกาศ interface ซ้ำมือ
- fetch wrapper ต้องมี:
```ts
async function api<T>(path: string, init?: RequestInit): Promise<T> {
  const r = await fetch(path, init);
  if (!r.ok) throw new Error((await r.json().catch(() => ({ error: r.statusText }))).error);
  return r.json() as Promise<T>;
}
```
- ห้าม `any` (ใช้ `unknown` + narrow)
- UI: React + Tailwind + shadcn/ui · ปุ่ม/ช่องกรอก ≥28px · ไม่ล้นแนวนอนที่ 375px

## 6) เทสต์ (บังคับอย่างน้อย)
- Rust: **≥3 `#[tokio::test]`** ใช้ `tower::ServiceExt::oneshot` ยิง router ตรง ๆ (200, 404, 422)
- TS: type check ผ่าน `tsc --noEmit` และ `npm run build` ผ่าน
- ต้องรัน `cargo clippy -- -D warnings` ผ่าน

## 7) รูปแบบคำตอบของ AI
- ตอบเป็น code block แยกไฟล์ พร้อมหัวกำกับ `// FILE: path/to/file`
- ทุกไฟล์ต้อง compile ได้ด้วยตัวมันเองเมื่อรวมกัน (imports ครบ)
- ห้ามใส่ `...` หรือ `// เติมเอง` — เขียนให้ครบ
