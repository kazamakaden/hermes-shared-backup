# webdemo — เว็บเดโมที่รันบน VPS (Docker + Node ไม่มี dependency)

## URL ที่ใช้งานได้แล้ว
- http://162.35.23.55:8080/          หน้าเว็บ
- http://162.35.23.55:8080/health    JSON สถานะ (ใช้ทำ health check)
- http://162.35.23.55:8080/api/info  ข้อมูลเครื่อง/โปรเซส
- POST http://162.35.23.55:8080/api/visit  ตัวนับ (ทดสอบว่าเป็นแอปจริง)

## ไฟล์ที่อยู่บน VPS
- /root/webdemo/server.js          เซิร์ฟเวอร์ (Node http ล้วน ไม่มี npm dependency)
- /root/webdemo/public/index.html  หน้าเว็บ (inline CSS/JS)

## คำสั่งที่ใช้จริง (รันบน VPS)
```bash
# 1) รันเป็น container, ผูกพอร์ต 8080 และ mount โค้ดเข้าไป (แก้ไฟล์แล้ว restart อย่างเดียว)
docker run -d --name webdemo --restart unless-stopped \
  -p 8080:8080 -v /root/webdemo:/app -w /app node:20-alpine node server.js

# 2) เปิดพอร์ตที่ไฟร์วอลล์ของเครื่อง (UFW default DROP)
ufw allow 8080/tcp

# 3) ตรวจสอบ
curl -s http://127.0.0.1:8080/health
docker logs --tail 20 webdemo
```

## ชีวิตประจำวัน
```bash
docker restart webdemo        # หลังแก้ server.js / index.html
docker logs -f webdemo        # ดู log สด
docker stop webdemo           # ปิดเว็บ
docker start webdemo          # เปิดกลับ
docker rm -f webdemo          # ลบทิ้ง (พอร์ตจะว่าง)
```

## ถ้าอยากให้ "เฉพาะเราเห็น" (ไม่เปิดสู่อินเทอร์เน็ต)
รันผูกกับ loopback เท่านั้น แล้วเปิด tunnel จากเครื่องตัวเอง:
```bash
# บน VPS: ผูกเฉพาะ localhost
docker run -d --name webdemo-local -p 127.0.0.1:8080:8080 \
  -v /root/webdemo:/app -w /app node:20-alpine node server.js

# บนเครื่อง Windows ของคุณ (ไม่ใช่บน VPS): เปิด tunnel
ssh -N -L 8080:127.0.0.1:8080 root@162.35.23.55
# แล้วเปิดเบราว์เซอร์ http://localhost:8080
```

## ข้อจำกัดตอนนี้ (ควรรู้)
- เป็น HTTP ธรรมดา ไม่มี HTTPS — ถ้าจะใช้จริงควรมีโดเมน + nginx/Caddy + Let's Encrypt
- เปิดพอร์ต 8080 สู่อินเทอร์เน็ต (UFW allow) — ถ้าไม่ใช้แล้วปิดด้วย `ufw delete allow 8080/tcp`
- ตัวนับ visits เก็บใน memory: restart container แล้วกลับไป 0
- ไม่มีฐานข้อมูล/ไม่มี auth — เหมาะกับเดโมเท่านั้น

## ขั้นต่อไป (ถ้าจะทำจริง)
1. ชี้โดเมน (A record) มาที่ 162.35.23.55
2. ติดตั้ง Caddy หรือ nginx เป็น reverse proxy: 80/443 → 127.0.0.1:8080 (แล้วปิด 8080 ไม่ให้เปิดตรง)
3. Caddy จะขอ certificate ให้อัตโนมัติ (HTTPS ฟรี)
4. ใช้ systemd หรือ docker compose + `.env` สำหรับค่าลับ ไม่ hardcode ในโค้ด
