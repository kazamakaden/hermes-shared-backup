# COMPACT RULES (สำหรับงานประจำ — ใช้แทน spec เต็มเมื่องานไม่เสี่ยง)
STACK: rust1.85(axum0.7,sqlx,tokio) | ts5(strict,react,tailwind) | py3.13(pytest)
BAN: unwrap/expect ใน path รับ input · any · print/console.log · unsafe · ORM · SQL+string
API: 200/201/404/422/500 · body = data หรือ {error}
TEST: rust >=3 #[tokio::test] · py >=3 test_ · ts tsc+build ผ่าน
NAMES: rust list_/get_/create_<res> · ts apiGet/apiPost · files src/routes/<res>.rs, src/types.ts
GOLD: ? + AppError · tokio::sync::Mutex · axum::serve(TcpListener)
OUT: // FILE: <path> + code fence เท่านั้น
