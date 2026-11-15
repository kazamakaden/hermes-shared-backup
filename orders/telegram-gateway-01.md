ORDER:  telegram-gateway-01
TYPE:   research
TO:     RESEARCHER
JOB:    หาวิธีต่อ Agent Ka เข้า Telegram + gateway
DONE:   แผน 5 ขั้น + คำสั่งจริง + สิ่งที่ Kamin ต้องทำ
FORMAT: ขั้นตอนเป็นข้อ ๆ ไม่เกิน 40 บรรทัด
REPORT: ทำ/ได้/ติด/ต่อ 4 บรรทัด
FACTS: Hermes gateway รองรับ 19 platform · telegram ใช้ TELEGRAM_BOT_TOKEN
CAP: ห้ามเดา config key · ห้ามใส่ token ปลอมในคำสั่ง · 1 รอบ

## ที่มา
Kamin 15 พ.ย.: "make agent ka got telegram and gateway and let team coding check"

## DONE (ละเอียด)
1) ระบุวิธีที่สั้นที่สุด (dashboard QR vs BotFather manual)
2) ระบุ env ที่ต้องมี และคำสั่ง gateway ที่ต้องรัน
3) ระบุสิ่งที่ทีมโค้ดตรวจได้เอง vs สิ่งที่ Kamin ต้องทำ
4) ระบุเกณฑ์ทดสอบว่าต่อสำเร็จ (send/receive + gateway status)

## EVIDENCE ที่ต้องมี
- อ้าง docs page ที่ใช้ (url)
- ผลทดสอบ reachability ของ api.telegram.org จาก VPS
