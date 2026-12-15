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
