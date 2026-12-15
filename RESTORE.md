# RESTORE — กู้ทีม Agent Ka ถ้า VPS ถูกปิด (deadline 25 ธ.ค. 2026)

Repo: `git@github.com:kazamakaden/hermes-shared-backup.git` (private, deploy key บน host)
ถ้า key หาย: สร้าง key ใหม่บนเครื่อง جدید แล้ว Add deploy key (write) ใน GitHub

## 1) ฐานข้อมูล/ไฟล์ทีม (branch master)
```bash
git clone git@github.com:kazamakaden/hermes-shared-backup.git hermes_shared
# ใช้เป็น /shared (bind mount) หรือ /root/hermes_shared
```
มี: orders/ research/ out/ bench/ bin/ agents/ personas/ growth/ logs/

## 2) Hermes home (folder hermes/ ใน repo เดียวกัน)
```bash
cp -a hermes_shared/hermes/skills   ~/.hermes/skills
cp -a hermes_shared/hermes/sessions ~/.hermes/sessions
cp -a hermes_shared/hermes/config.yaml ~/.hermes/config.yaml
cp -a hermes_shared/hermes/cron     ~/.hermes/cron      # 9 cron jobs (definitions)
cp -a hermes_shared/hermes/memories ~/.hermes/memories
cp -a hermes_shared/hermes/dsh      ~/.dsh
```

## 3) ประวัติแชท (branch state-db)
```bash
git clone -b state-db git@github.com:kazamakaden/hermes-shared-backup.git state
gunzip -c state/state.db.gz > ~/.hermes/state.db
rm -rf state
```

## 4) สิ่งที่ไม่อยู่ใน git — ต้องมีไฟล์/ทำใหม่
| รายการ | วิธีได้คืน |
|---|---|
| `/root/.hermes/.env` (คีย์ ~39 ตัว) | Kamin เก็บสำเนาใน password manager (scp ออกไปก่อน 25 ธ.ค.) |
| `~/.dsh/bot/secrets.json` | Kamin เก็บสำเนา |
| NotebookLM auth | ต่อ noVNC + `nlm.sh auth import-cookies` (ดู /shared/bin/dump_cookies.py) |
| Google OAuth token | `bin/g.sh` login ใหม่ |
| SSH keys / authorized_keys | สร้างใหม่ + คีย์ deploy ใหม่ |
| Python venvs (/root/.local/venvs) | ลงใหม่ตาม requirements ของสคริปต์ |

## 5) ย้ายไปรันบน PC (ทางเลือกฟรี)
Hermes Agent มีตัวติดตั้ง Windows: `hermes` CLI + `HERMES_HOME` ชี้โฟลเดอร์ที่ restore
ตั้ง `terminal.backend` ตามเครื่อง และใช้ `/shared` เป็นโฟลเดอร์งาน

## 6) สิ่งที่ AI ทำเองไม่ได้ — ต้องให้เจ้าของ (Kamin) ทำ

**กฎสำหรับ AI ตัวใหม่:** เมื่อทำตามข้อ 1-5 แล้ว ถ้าเจอรายการด้านล่างนี้ **ห้ามพยายามเดารหัส/ตัดสินใจแทน** — บอก Kamin ชัด ๆ ว่าต้องทำอะไร พร้อมคำสั่ง/ลิงก์ที่กดได้ แล้วรอเขาทำเสร็จ

| ขั้น | ทำไม AI ทำเองไม่ได้ | สิ่งที่ Kamin ต้องทำ |
|---|---|---|
| เข้าถึง repo (private) | ต้องใช้บัญชี GitHub ของ Kamin | สร้าง/เพิ่ม deploy key (write) หรือรัน `gh auth login` แล้วกด code ในเบราว์เซอร์ |
| `.env` / `secrets.json` | ไฟล์ secret อยู่ที่เครื่อง Kamin ไม่ได้อยู่ใน repo | วางไฟล์ไว้ที่ path ที่ AI บอก (เช่น `C:\Users\Kamin\`) แล้วบอก "วางแล้ว" |
| Google OAuth (`bin/g.sh`, Gmail/Drive) | ต้องกด consent + รหัสผ่าน/2FA ในเบราว์เซอร์ | เปิดลิงก์ที่ AI พิมพ์ แล้วล็อกอินเอง |
| NotebookLM (`nlm.sh`) | ต้องล็อกอิน Google (รหัส+2FA) — ใช้ noVNC หรือ import cookies | ทำตามที่ AI ส่งลิงก์/ขั้นตอนให้ (ดูข้อ 4) |
| Discord bot (`DISCORD_BOT_TOKEN`) | สร้าง/rotate token ได้จาก Developer Portal ของ Kamin เท่านั้น | ถ้า token หมดอายุ: Developer Portal → Bot → Reset Token → วางใน `.env` |
| LINE channel token/secret | ต้องเข้า LINE Developers Console ของ Kamin | วางค่าใหม่ใน `.env` ถ้า rotate |
| การชำระเงิน (DeepSeek top-up, VPS $3, API ต่างๆ) | AI จ่ายเงินไม่ได้ | เติม/จ่ายเอง — แจ้ง AI ว่าเสร็จแล้ว |
| 2FA / รหัสผ่าน / passphrase | ห้าม AI ขอหรือถือรหัสผ่าน | พิมพ์เองในหน้าจอของตัวเองเท่านั้น |
| สิทธิ์ผู้ดูแลเครื่อง (install, firewall, antivirus, admin prompt) | ต้องกด Allow/UAC บนเครื่อง Kamin | กดยืนยันบนหน้าจอ |
| ยืนยันก่อนลบข้อมูลเก่า/เปลี่ยนทิศทาง | เป็นการตัดสินใจของเจ้าของ | อ่านข้อเสนอ AI แล้วตอบ "ยืนยัน" ก่อน |

**สิ่งที่ AI ทำเองได้ทันทีหลัง restore (ไม่ต้องถาม):** clone, copy ไฟล์, gunzip, ติดตั้ง venv/แพ็กเกจ, สร้าง SSH key ให้, เช็ค gate, รัน test, push ขึ้น repo เดิม (ถ้ามี deploy key แล้ว)
