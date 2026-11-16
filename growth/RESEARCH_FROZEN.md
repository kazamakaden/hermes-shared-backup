# RESEARCH FROZEN — 16 พ.ย. 2026 10:51 ICT (คำสั่ง Kamin)

**สถานะ: หยุดงานวิจัยทุกสาย** จนกว่าจะมีคำสั่งใหม่

## ที่ปิดไว้ (cron)
| job | ชื่อ | สถานะ |
|---|---|---|
| d63a11fafa6e | งานวิจัยตัวเอง (self-upgrade) | paused |
| 420badad0f3c | Morning Research Follow-up | paused |
| 4a6520702f90 | gemini writer check (วิจัยทดลอง) | paused |

## ที่ยังเดินอยู่ (ไม่ใช่งานวิจัย)
- `7a5f65da513c` World Impact Daily Brief (ข่าวรายวัน) — ไม่ได้ปิด ถ้าต้องการปิดด้วยบอกคำเดียว
- spec-report / spec-review / prompt-ab / disk guard / watchdog — เป็นงานตรวจระบบ ไม่ใช่การค้นคว้า

## กติกาจนกว่าจะเปลี่ยน
- ห้าม dispatch ORDER ประเภท `research` / `deep-research` เข้าทีม
- ห้ามรัน `bin/research.py`, `deep_research.py`, `probe_engine.py`, `battery_remote.py` เพื่อ "หาความรู้ใหม่"
- งานซ่อมบั๊ก/ตรวจผลที่รันอยู่แล้วทำได้ (ไม่ใช่การวิจัย)

## วิธีเปิดกลับ
```
cronjob_manage resume d63a11fafa6e
cronjob_manage resume 420badad0f3c
cronjob_manage resume 4a6520702f90
```
แล้วแก้ไฟล์นี้เป็น "resumed" พร้อมวันที่
