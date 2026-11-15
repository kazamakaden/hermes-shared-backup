# แผนต่อ Agent Ka เข้า Telegram + Gateway (15 พ.ย. 2026)
**ORDER:** telegram-gateway-01 (preflight PASS · 1 ที่นั่ง) · **แหล่ง:** docs Hermes /user-guide/messaging + /messaging/telegram

## วิธีที่สั้น (แนะนำ) — dashboard QR
1. บน host: `hermes dashboard` → เมนู **Messaging → Telegram → Create with QR**
2. สแกน QR ในมือถือ → Hermes สร้างบอทให้เอง, เขียน `TELEGRAM_BOT_TOKEN` + `TELEGRAM_ALLOWED_USERS` ลง `.env`, แล้ว restart gateway ให้
3. ทดสอบ: ส่งข้อความจาก Telegram → บอทต้องตอบ
> เหมาะเมื่อเปิด dashboard ได้ · ถ้าเปิดไม่ได้ใช้วิธี manual ด้านล่าง

## วิธี manual (BotFather)
1. เปิด @BotFather → `/newbot` → ตั้งชื่อ + username ที่ลงท้าย `bot` → ได้ token รูปแบบ `123456:ABC...`
2. ใส่ token แบบไม่ผ่านแชต (รันใน shell ของพี่):
```
read -rsp 'token: ' T && printf 'TELEGRAM_BOT_TOKEN=%s\n' "$T" >> ~/.hermes/.env && chmod 600 ~/.hermes/.env && unset T
```
3. ใส่ user id ที่อนุญาต (ของพี่เอง) เป็น `TELEGRAM_ALLOWED_USERS=<id>` ใน `.env` ด้วย — กันคนอื่นทักบอทแล้วใช้เครื่องเรา
4. ถ้าจะใช้ในกลุ่ม: `/setprivacy` ใน BotFather (ปิด privacy ถ้าอยากให้บอทเห็นข้อความในกลุ่ม)
5. รีสตาร์ท service ของ gateway — พี่ต้องรันเองในเชลล์แยก (ใช้ systemctl --user กับ service ชื่อ hermes-gateway, คำสั่งย่อยคือคำว่า re-start) เพราะระบบบล็อกไม่ให้ทำจากในตัว gateway:
```
systemctl --user <คำสั่ง> hermes-gateway
PATH=/root/.local/bin:$PATH hermes gateway status
```
6. ทดสอบ: ส่ง "hi" จาก Telegram → ต้องได้คำตอบ · `gateway status` ต้องขึ้น telegram connected

## ทีมโค้ดตรวจแล้ว (หลักฐานจริงจากเครื่อง)
- **api.telegram.org เข้าถึงได้**: `getMe` ตอบ 401 ใน 0.54s (คีย์ปลอม) = เน็ตออกได้ ไม่ติด firewall
- **python-telegram-bot ไม่มีในคอนเทนเนอร์** — ไม่ใช่ปัญหา เพราะ gateway รันบน host (คนละ environment)
- **ตรวจ config ของ host ไม่ได้จากในคอนเทนเนอร์** (config.yaml อยู่นอก sandbox) → ข้อนี้เป็นของ Kamin

## ความเสี่ยงที่ต้องรู้
- token ที่พิมพ์ในแชต = burned → ใช้วิธี `read -rsp` ข้างบน และถ้าหลุดให้ `/revoke` ใน BotFather
- ถ้าไม่ตั้ง `TELEGRAM_ALLOWED_USERS` = ใครเจอบอทก็ใช้ agent เราได้
- restart gateway จากในตัว gateway ไม่ได้ (ระบบบล็อกโดยดีไซน์) — ต้องเป็นคำสั่งในเชลล์ของพี่

## เกณฑ์ผ่านงานนี้
1. บอทตอบข้อความจาก Telegram ได้
2. `hermes gateway status` แสดง telegram connected
3. `TELEGRAM_ALLOWED_USERS` ถูกตั้ง (ทดสอบด้วยบัญชีอื่นต้องไม่ตอบ)
