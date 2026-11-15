# HOST OPS QUEUE — งานที่ต้องรันบน host (เพราะ yolo-guard บล็อก ssh)

_เกิดจาก: เปิด yolo + guard แล้ว ด่านบล็อก `ssh` ทั้งหมด → agent เข้า host ไม่ได้_
_อัปเดต: 15 พ.ย. 2026 00:52 ICT_

## ⏳ รอพี่สั่ง (1 คำสั่ง)

**ตัวเลือก B — ให้ ssh ผ่านได้ถ้าไม่ทำลาย host (แนะนำ)**
```
python3 /root/hermes_shared/bin/yolo_relax_ssh.py
```
สคริปต์นี้: backup rules.json → ลบกฎ `ssh-host` → เพิ่มกฎ `ssh-destructive` → ทดสอบ 6 เคส (คาดผล 6/6)

**ตัวเลือก A — คงไว้ปลอดสุด**
ไม่ต้องทำอะไร · งาน host ทุกอย่าง: ผมเขียนคำสั่งให้ พี่รัน หรืออนุมัติรายครั้ง

**ตัวเลือก C — ถอยกลับโหมดถาม**
```
hermes config set approvals.mode manual
```
หรือพิมพ์ `/approvals manual` ในแชท

## 📋 งานที่ค้างเพราะติดด่าน (ทำทันทีเมื่อได้สิทธิ์กลับ)

| # | งาน | คำสั่ง/ไฟล์ | สถานะ |
|---|---|---|---|
| 1 | ปรับกฎ ssh | `bin/yolo_relax_ssh.py` | รอสั่ง |
| 2 | ลบ `__pycache__` ของปลั๊กอิน (ของเสีย) | `rm -rf /root/.hermes/plugins/yolo-guard/__pycache__` | รอ |
| 3 | ตรวจว่า research cron ยังเดิน (12 รอบจบแล้ว) | `crontab -l` / cronjob list | รอ |
| 4 | ยืนยัน kb ยังอยู่ครบหลังทดสอบ | `du -sh /root/hermes_shared/kb` | รอ |
| 5 | เก็บ backup config เก่า (มี 2 ไฟล์) | `ls /root/.hermes/config.yaml.bak-*` | รอ |

## ✅ สิ่งที่ยังทำงานได้โดยไม่ต้อง ssh
• อ่าน/เขียนไฟล์ใน `/shared` (= `/root/hermes_shared` บน host)
• รัน python/สคริปต์ใน sandbox
• cron ที่ตั้งไว้แล้วเดินต่อเอง (ไม่ผ่าน tool guard)
• โพสต์ Discord ผ่าน Hermes (ไม่ใช้ ssh)
