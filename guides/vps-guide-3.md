**📂 ดู / หา / แก้ไฟล์บน Ubuntu**

**สำรวจ**
```bash
ls -lah                # รายละเอียด + ขนาดอ่านง่าย + ไฟล์ซ่อน
cd /var/log && pwd     # เข้าโฟลเดอร์ / ดูว่าอยู่ไหน
tree -L 2 /root        # ดูโครงสร้าง (apt install tree)
```

**อ่านไฟล์**
```bash
less /var/log/syslog     # เลื่อนอ่าน (q ออก, / ค้นหา)
tail -n 50 file.log      # 50 บรรทัดท้าย
tail -f file.log         # ดูสด ๆ (Ctrl+C ออก)
head -n 20 file.log
grep -i error file.log
```

**หาไฟล์**
```bash
find / -name "*.log" -size +100M 2>/dev/null       # log ใหญ่เกิน 100MB
find /root -newermt "-1 day" -type f 2>/dev/null   # แก้ใน 24 ชม.
grep -rn "error" /var/log/ 2>/dev/null | tail -20
```

**แก้ไฟล์ (สำรองก่อนทุกครั้ง)**
```bash
cp /etc/hosts /etc/hosts.bak
nano /etc/hosts     # บันทึก Ctrl+O, ออก Ctrl+X
```

**ดาวน์โหลด/อัปโหลด จากเครื่องพี่**
```bash
scp root@162.35.23.55:/root/hermes_shared/x.txt .      # ดึงลงมา
scp ./x.txt root@162.35.23.55:/root/hermes_shared/     # อัปขึ้นไป
```

**⚠️ ข้อควรระวัง**
- `rm -rf` ไม่มีถังขยะ → ตรวจ path สองรอบก่อน Enter
- อย่าแก้ config ที่ระบบใช้อยู่โดยไม่ `cp` สำรอง
- คำสั่งที่เปลี่ยนระบบ ให้ลอง `--dry-run` ก่อนถ้ามี