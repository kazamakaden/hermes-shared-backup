# BRIEF — เปิด YOLO (auto-approve) ให้ Agent Ka จะมีปัญหาอะไรไหม ในเมื่อเรามี Docker ไว้ทดสอบ

## บริบทจริงของเครื่องเรา (ต้องอ้างในคำตอบ)
- Agent Ka รันใน container (docker backend) แต่มี **ssh ไป root@172.17.0.1 (host)** ได้โดยไม่ต้องรหัส
- host มี **39 คีย์** ใน /root/.hermes/.env (DeepSeek, Gemini, Groq, OpenRouter, Brave, Supabase, Discord bot token)
- `/shared` (= /root/hermes_shared บน host) เป็น bind mount → ลบใน container = ลบของจริงบน host
- docker CLI มีใน container แต่ไม่มี docker socket → สั่ง docker จริงต้องไปสั่งบน host
- งานที่ทำเป็นประจำ: อ่าน/เขียนไฟล์, รัน python, ยิง curl ไป API, รายงานเข้า Discord, ตั้ง cron

## คำถามที่ต้องตอบ
1) YOLO/auto-approve ทำให้เกิดความเสี่ยงอะไรบ้าง (อ้างแหล่ง)
2) Docker ช่วยได้แค่ไหน และไม่ช่วยอะไร (sandbox escape / bind mount / ssh ไป host)
3) เคสจริงที่เคยเกิด (prompt injection / rm -rf / exfiltration)
4) ควรตั้งค่าอย่างไรให้เปิด YOLO ได้อย่างปลอดภัย (deny list, ขอบเขต, การแยกคีย์)
5) ข้อควรห้ามเด็ดขาด 3 ข้อ

## ข้อเท็จจริงที่อนุญาต (ห้ามออกนอกนี้)
- digest 15,693 bytes + เอกสาร Hermes security/configuration
- 6 ค่ายฟรี + DeepSeek จ่ายเงิน · MCP ปิดทั้ง 3 ตัวแล้ว
- ไม่มีข้อมูลเหตุการณ์ที่เกิดกับเครื่องเรา — ห้ามแต่ง
