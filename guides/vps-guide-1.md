**🔐 เข้า VPS ด้วย SSH (Ubuntu / macOS / Linux)**

```bash
ssh root@162.35.23.55
```

- ใช้ไฟล์คีย์: `ssh -i ~/.ssh/id_ed25519 root@162.35.23.55`
- ระบุพอร์ต: `ssh -p 22 root@162.35.23.55`
- **Windows**: เปิด PowerShell ใช้คำสั่งเดียวกัน (หรือ PuTTY ใส่ Host + Port 22)
- ครั้งแรกจะถาม fingerprint → พิมพ์ `yes`
- ⚠️ รันบน**เครื่องตัวเอง** ไม่ใช่ในเครื่อง VPS (ใน VPS จะขึ้น Could not resolve hostname / Permission denied)

**เปิดหน้าที่ผูก loopback ไว้ (glances / portainer)**
```bash
ssh -N -L 61208:127.0.0.1:61208 root@162.35.23.55   # → http://127.0.0.1:61208
ssh -N -L 9000:127.0.0.1:9000   root@162.35.23.55   # → http://127.0.0.1:9000
```
หน้าต่าง ssh ต้องค้างไว้ — ปิดเมื่อไรท่อขาด

**คำสั่งแรกที่ควรเช็คทุกครั้งที่เข้า**
```bash
whoami; uname -a; uptime   # ใคร / เครื่องอะไร / โหลดหนักไหม
free -h                    # RAM
df -h                      # พื้นที่ดิสก์
```

**อ่านค่า load:** เครื่องนี้มี 1 vCPU → load เกิน 1.0 ค้างนาน = ตึงจริง