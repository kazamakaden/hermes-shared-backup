**💾 เช็ค storage บน Ubuntu**

```bash
df -h                 # พื้นที่ทุก mount (size/used/avail/%) ← ตัวหลัก
df -i                 # inode: ไฟล์เต็มแต่พื้นที่ไม่เต็ม ให้ดูอันนี้
```

**หาว่าอะไรกินที่**
```bash
du -sh /var/* 2>/dev/null | sort -h | tail -10
du -sh /var/log/* | sort -h | tail -10
du -sh /root/* 2>/dev/null | sort -h | tail -10
ncdu /                # ดูแบบ interactive (ติดตั้ง: apt install ncdu)
```

**ของ Docker (ตัวกินที่อันดับต้น ๆ)**
```bash
docker system df        # image/container/volume/cache รวมเท่าไร
docker system df -v     # แยกรายการ
docker image prune      # ลบ image ที่ไม่มี container ใช้
docker builder prune    # ลบ build cache
```

**log ของระบบ**
```bash
journalctl --disk-usage            # journal กินเท่าไร
journalctl --vacuum-size=200M      # เก็บแค่ 200MB ล่าสุด
logrotate -d /etc/logrotate.conf   # dry-run ดูแผนหมุน log
```

**สถานะเครื่องนี้ ณ วันนี้:** `/` = 38G ใช้ 19G (52%) เหลือ 18G · glances venv 47MB · docker image: portainer 201MB, portainer-helper 89.7MB, hermes-sandbox 4.4GB (ตัวใหญ่สุด)