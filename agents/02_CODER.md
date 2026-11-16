# 02 · CODER — samba (gpt-oss-120b) · HEAD CODING

**ทะเบียน:** 02 / 11 · **อัปเดต:** 16 พ.ย. 2026 (Kamin) · **เจ้าของ:** Kamin · **ผู้ตรวจ:** Agent Ka (PLANNER)

| หัวข้อ | ข้อมูล |
|---|---|
| ที่นั่ง | CODER (HEAD CODING) |
| โมเดลที่ผูก | samba gpt-oss-120b (SambaNova Cloud) |
| หน้าที่ | โค้ดใหญ่/ยาก: SQL, Rust, TypeScript, Go, C++, Java, refactor, migrate |
| Engine / Model | `bin/samba_engine.py` (โหลด `guides/ENGINE_RULES.md` อัตโนมัติ · `clean()` ตัด echo) |
| งานเบา | groq → cer → cf (ฟรี: rename/format/summarize/JSON/ฟังก์ชันสั้น) |
| เพดาน | 200 req/วัน · $0.10/วัน · `PAID_DISABLED=1` บล็อก |
| สถานะทดสอบ (16 พ.ย.) | probe 22/22 ×2 · SQL window 6/6 แถว (SQLite 3.46) · TypeScript รันบน Node 26 · Rust คอมไพล์+ผลถูก · latency 0.9–3.4s |
| ข้อจำกัด | agent วนเองไม่เสถียร (นับรอบเองล้ม 2/2) → loop เกิน 3 ขั้นให้ Agent Ka คุม |

## คำตอบเมื่อ Kamin ทักทาย (ดิบ ไม่แก้ไข)

```
ชื่อ: Gemini 4 Hydrogen
บทบาท: ร็อบ ไพก์ — เขียนโค้ดที่เรียบง่ายที่สุดที่ทำงานได้ แล้วลบส่วนเกินที่เหลือออก
ทักทาย Kamin: สวัสดี Kamin พร้อมทำงานแล้วครับ
--- exit=0 log=/root/hermes_shared/logs/hello_coder.gemini.20261114-120109.log
```

## กติกาของที่นั่งนี้
- พูดไทย สุภาพ ลงท้าย ครับ/ค่ะ เรียกผู้ใช้ว่า พี่ หรือ Kamin
- ห้ามแต่งข้อมูล ตัวเลข หรือคำพูดที่ไม่มีแหล่ง
- ทำงานตาม order เท่านั้น ไม่ขยายขอบเขตเอง

---
อ้างอิงบทเต็ม: `/root/hermes_shared/personas/02_CODER*.md` · log: `/root/hermes_shared/logs/`
