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

## 7) ชื่อไฟล์/ฟังก์ชันที่ต้องใช้ (Template — ห้ามตั้งชื่อเอง)
```
Rust:   src/main.rs (บาง), src/routes/<resource>.rs, src/state.rs, src/error.rs, src/models.rs
        handler: list_<resource>, get_<resource>, create_<resource>, update_<resource>, delete_<resource>
        query fn: <resource>_by_id, all_<resource>
TS:     src/types.ts (gen จาก ts-rs), src/api/client.ts, src/components/<Name>.tsx
        API wrapper: apiGet/apiPost/apiPut/apiDelete
SQL:    migrations/NNNN_<verb>_<table>.sql
```

## 8) Golden example (ลอกให้ตรง — axum 0.7)
```rust
use axum::{extract::State, http::StatusCode, routing::get, Json, Router};
use std::sync::Arc;
use tokio::sync::Mutex;

/// state ที่ใช้ร่วมกัน (ใช้ tokio::sync::Mutex เท่านั้น)
#[derive(Clone)]
pub struct AppState { pub items: Arc<Mutex<Vec<Product>>> }

/// คืนรายการทั้งหมด
pub async fn list_products(State(st): State<AppState>) -> Json<Vec<Product>> {
    let v = st.items.lock().await;
    Json(v.clone())
}

#[tokio::main]
async fn main() {
    let app = Router::new().route("/api/products", get(list_products)).with_state(AppState {
        items: Arc::new(Mutex::new(Vec::new())),
    });
    let l = tokio::net::TcpListener::bind("127.0.0.1:8080").await.expect("bind");  // bootstrap เท่านั้นที่ expect ได้
    axum::serve(l, app).await.expect("serve");
}
```
**ห้ามใช้**: `axum::Server::bind` (เป็น API ของ 0.6) · `std::sync::Mutex` ข้าม `.await` (จะได้ error E0277) · `hold lock แล้ว await`


### 8.1 Golden example — เทสต์ axum 0.7 (ลอกให้ตรง)
```rust
#[cfg(test)]
mod tests {
    use super::*;
    use axum::body::Body;
    use axum::http::{Request, StatusCode};
    use http_body_util::BodyExt;
    use tower::ServiceExt;   // import ที่นี่เท่านั้น ห้าม import ระดับบนไฟล์

    #[tokio::test]
    async fn list_returns_200() {
        let app = app();                        // fn app() -> Router ในไฟล์เดียวกับ main
        let res = app.oneshot(Request::builder().uri("/api/products").body(Body::empty()).unwrap()).await.unwrap();
        assert_eq!(res.status(), StatusCode::OK);
        let _ = res.into_body().collect().await.unwrap().to_bytes();
    }
}
```
**ห้ามใช้ในเทสต์**: `axum::Server`, `hyper::Client`, `reqwest` — ใช้ `tower::ServiceExt::oneshot` เท่านั้น

## 9) การวัด "ทำตามสคริปต์"
- ใช้ `bin/check_script.py --contract <contract.json>` → รายงาน % ความสอดคล้อง
- ผ่านเกณฑ์เมื่อ ≥90% (ไฟล์ครบ + ชื่อฟังก์ชันครบ + เทสต์ขั้นต่ำ + ไม่มีของต้องห้าม)
