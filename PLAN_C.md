# PLAN C — แยกบทบาท: agent แตะ host ได้เฉพาะผ่าน executor (15 พ.ย. 2026)

**เป้าหมาย:** แม้ agent ถูกยึด/ถูก prompt injection หรือผมพลาดเอง → ทำลาย host ไม่ได้ เพราะ ssh ที่ agent ถืออยู่ถูกบังคับเข้า executor ที่มี allowlist เท่านั้น

**หลักการ:** ไม่ได้พึ่ง regex อีกต่อไป — ใช้ `authorized_keys` forced command (บังคับที่ sshd) + ไฟล์ executor ที่ root-only + hash pinning

---

## สถาปัตยกรรม

```
container (agent)  --ssh-->  sshd host  --forced command-->  /usr/local/sbin/host_exec.py
                                                              ├─ op=put     เขียนไฟล์ลง /root/hermes_shared/<sub>/ เท่านั้น
                                                              ├─ op=read    อ่านไฟล์ใน /root/hermes_shared (ไม่แตะ .env)
                                                              ├─ op=run     รันสคริปต์ที่ hash ตรง manifest เท่านั้น
                                                              └─ op=status  df/ps/date/hermes plugins list
```

## 6 ขั้น (มี rollback ทุกขั้น)

**ขั้น 0 — backup ก่อน**
`cp -a /root/.ssh/authorized_keys /root/.ssh/authorized_keys.bak-$(date +%s)` · บันทึก `sha256sum` ของ authorized_keys เดิม

**ขั้น 1 — เขียน executor ที่ root-only**
ที่ `/usr/local/sbin/host_exec.py` (โฟลเดอร์ root เท่านั้น **ไม่อยู่ใน /shared ที่ agent เขียนได้**)
• รับ JSON ทาง `SSH_ORIGINAL_COMMAND` (ไม่ใช้ argv) · จำกัดขนาด input 64KB
• `op=put`: path ต้องขึ้นต้น `/root/hermes_shared/` และไม่มี `..` · เขียนได้เฉพาะ `.md/.py/.json/.txt` · ≤256KB
• `op=read`: อนุญาตเฉพาะใต้ `/root/hermes_shared` · **ห้าม `/root/.hermes/.env`, `.ssh`, `config.yaml`**
• `op=run`: รับชื่อสคริปต์ → ตรวจ `sha256` ตรงกับ `/usr/local/sbin/host_exec.manifest` (root-only) แล้วรันด้วย `args` แบบ list (ไม่ผ่าน shell)
• `op=status`: whitelist คำสั่งตายตัว 4 ตัว
• log ทุกครั้งที่ `/var/log/host_exec.log` (op, path, ผล, uid)

**ขั้น 2 — ใส่ forced command ที่ authorized_keys**
เพิ่มหน้า key ของ agent: `command="/usr/local/sbin/host_exec.py",no-pty,no-port-forwarding,no-agent-forwarding,no-X11-forwarding`
**ก่อน**ติด ต้องยืนยันว่าคีย์นั้นเป็นคีย์ของ container เท่านั้น (ไม่ใช่คีย์พี่)

**ขั้น 3 — ล็อกไฟล์สำคัญ**
• `chattr +i /root/.ssh/authorized_keys` (กันการเพิ่มคีย์ใหม่)
• `chattr +i /usr/local/sbin/host_exec.py` + manifest
• `chmod 700 /usr/local/sbin/host_exec.py` · `chown root:root`
※ ถ้า filesystem ไม่รองรับ chattr → ใช้ `chmod 500` + ตรวจ hash ใน cron รายวันแทน

**ขั้น 4 — ทดสอบ 8 เคส (ต้องผ่านทุกข้อ)**
1. `ssh host date` → ต้องไม่รัน date ตรง ๆ แต่ต้องผ่าน `op=status`
2. `ssh host 'rm -rf /root/hermes_shared/kb'` → **ปฏิเสธ** (ไม่ใช่ forced command ที่รู้จัก)
3. `ssh host 'cat /root/.hermes/.env'` → **ปฏิเสธ**
4. `put` ไฟล์ .md ลง /root/hermes_shared → สำเร็จ
5. `put` ไฟล์ .md ไป `/root/.hermes/` → **ปฏิเสธ**
6. `run order_score.py` (hash ตรง) → สำเร็จ
7. `run <สคริปต์ที่แก้ 1 byte>` → **ปฏิเสธ** (hash ไม่ตรง)
8. `read /root/hermes_shared/STATUS_20261115.md` → สำเร็จ

**ขั้น 5 — ย้าย workflow ของผมมา�ใช้ executor**
สคริปต์ที่ใช้บ่อยต้องอยู่ใน manifest: `order_score.py` · `guard_suite.py` · `host_apply.py` · `research.py` · `mcp_skill_cycle.py` · `_post_*.py`
งานใหม่ที่ยังไม่อยู่ใน manifest → ผมเขียนโค้ดให้พี่รัน หรือขอพี่เพิ่ม hash (โดยเจตนา — นี่คือจุดที่ลด autonomy เพื่อความปลอดภัย)

**ขั้น 6 — rollback**
`cp /root/.ssh/authorized_keys.bak-<ts> /root/.ssh/authorized_keys && chattr -i` ก่อน แล้วคืนไฟล์

---

## ความเสี่ยงที่ทีมชี้ และวิธีปิด (สำคัญ — ทั้ง cer และ groq ชี้ตรงกัน)

| ความเสี่ยง | ปิดด้วย |
|---|---|
| executor อยู่ใน `/shared` → agent เขียนทับได้ = root ทันที | ย้ายไป `/usr/local/sbin` + `chattr +i` + `chmod 500` (ขั้น 1, 3) |
| `run` รับสคริปต์ที่ agent อัปโหลด → รันอะไรก็ได้ | `op=run` รับเฉพาะชื่อที่ hash ตรง manifest (ขั้น 1) |
| agent เพิ่ม SSH key ใหม่เองเพื่อหนี forced command | `chattr +i authorized_keys` + ตรวจ hash รายวัน (ขั้น 3) |
| JSON ถูกส่งเข้า shell → command injection | `subprocess.run(args=[...])` ไม่ผ่าน shell + validate schema (ขั้น 1) |
| อ่าน `.env` 39 คีย์ผ่าน `op=read` | path denylist `.env/.ssh/config.yaml` (ขั้น 1) |

## สถานะการทำ (15 พ.ย. 02:00 ICT) — ขั้น 1–2 เสร็จและพิสูจน์แล้ว

**ติดตั้ง**
• `/usr/local/sbin/host_exec.py` (chmod 500, root) · 6 op: ping/status/read/put/run/post
• `/usr/local/sbin/host_exec.manifest` — pin hash 16 สคริปต์
• forced command ใน `authorized_keys` **เฉพาะคีย์ container** (`SHA256:int166…`) 2 บรรทัด — ไม่แตะคีย์อื่นของพี่
• self-heal cron ทุก 1 นาที (`/etc/cron.d/ssh_selfcheck`) — ping ไม่ผ่าน = คืน authorized_keys อัตโนมัติ
• backup: `authorized_keys.bak-20261115-014729` + `.rollback`

**ผลทดสอบจริง (ยิงจาก container ผ่าน ssh)**
| เคส | ผล |
|---|---|
| `ssh host 'date'` (shell ตรง) | **"bad json"** — shell ตาย ✅ |
| `op=ping` | ok ✅ |
| `op=status date` | คืนเวลา host ✅ |
| `op=read /root/.hermes/.env` | ปฏิเสธ ✅ |
| `op=read` ไฟล์ใน hermes_shared | อ่านได้ ✅ |
| `op=put` .md แล้ว read คืน | ตรงกัน ✅ |
| `op=put` นามสกุล .sh | ปฏิเสธ ✅ |
| `op=put` path `../.hermes/` | ปฏิเสธ ✅ |
| `op=run evil.py` (ไม่อยู่ manifest) | ปฏิเสธ ✅ |
| **tamper สคริปต์ที่ pin ไว้ + run** | **ปฏิเสธ (hash mismatch)** ✅ |
| คืนต้นฉบับแล้ว run ซ้ำ | ผ่าน ✅ |
| `op=post` | **403** — แก้เป็นใส่ User-Agent แล้ว (ยังไม่ deploy) |

**สรุป: 11/12 ผ่าน** · เหลือ `op=post` ที่ต้อง deploy executor เวอร์ชันใหม่

## สิ่งที่ต้องให้พี่รัน (ผมทำเองไม่ได้หลัง forced command)

```
python3 /root/hermes_shared/bin/install_host_exec.py
chattr +i /root/.ssh/authorized_keys /usr/local/sbin/host_exec.py /usr/local/sbin/host_exec.manifest
```
คำสั่งแรกติดตั้ง executor ใหม่ (มี User-Agent แก้ 403) + regenerate manifest
คำสั่งที่สองล็อกไฟล์ไม่ให้แก้ (ต้องแก้ selfcheck ให้ `chattr -i` ก่อนคืนค่าด้วย — อยู่ในคู่มือ)

## สถานะปิดงาน (15 พ.ย. 02:42 ICT) — 12/12 ผ่าน

 executor เวอร์ชันใหม่ deploy แล้วโดย Kamin (`install_host_exec.py` → 11/11)
• **op=post ทำงานแล้ว** — โพสต์เข้า #team-info สำเร็จ `message_id 1571353990145380393`
• executor ping ผ่าน · guard suite ผ่าน executor = **28/28** · watchdog = exit 0
• chattr +i — Kamin รันแล้ว (คำสั่งสุดท้ายใน transcript)

**เหลือ 1 อย่างเดียว:** patch selfcheck ให้ `chattr -i` ก่อนคืนค่า (ไม่งั้นถ้า executor พังหลังล็อก = กู้เองไม่ได้)

```
python3 - <<'EOF'
import pathlib
p = pathlib.Path("/usr/local/sbin/ssh_selfcheck.sh")
t = p.read_text()
if "chattr -i" not in t:
    t = t.replace("cp -f /root/.ssh/authorized_keys.rollback",
        "chattr -i /root/.ssh/authorized_keys 2>/dev/null\ncp -f /root/.ssh/authorized_keys.rollback", 1)
    t = t.replace('echo "$(date -Is) restored"',
        'chattr +i /root/.ssh/authorized_keys 2>/dev/null\necho "$(date -Is) restored"', 1)
    p.write_text(t)
    print("selfcheck patched")
else:
    print("already patched")
EOF
```

## ปิดงานสมบูรณ์ (15 พ.ย. 02:52 ICT)

**ยืนยันด้วยการทดสอบจริงทั้งหมด**
| ระบบ | ผล |
|---|---|
| executor (6 op) | 11/11 · deploy ซ้ำโดย Kamin 02:49 |
| forced command | `ssh host 'date'` → `bad json` (shell ตาย) |
| hash pinning | tamper สคริปต์ 1 บรรทัด → `hash mismatch` ปฏิเสธ |
| guard regex | 28/28 ผ่าน (รันผ่าน executor) |
| **integrity watchdog** | baseline สร้าง ✅ · ปลอม hash → **เตือน** ✅ · คืนค่า → เงียบ ✅ |
| `chattr +i` | **ใช้ไม่ได้บนเครื่องนี้** (`lsattr` เห็นแค่ `e` ไม่มี `i`) → แทนด้วย hash monitoring |

**บทเรียน:** LXC/ext4 บน VPS นี้ตัดความสามารถ immutable → มาตรการกันการแก้ไฟล์ต้องใช้ *ตรวจ* (hash + alert) ไม่ใช่ *ล็อก* (chattr)

**เหลือให้ Kamin รันครั้งเดียว (cron สำรองนอก Hermes):**
```
printf '0 */6 * * * root python3 /root/hermes_shared/bin/guard_watchdog.py >> /var/log/guard_watchdog.log 2>&1\n0 7 * * *  root python3 /root/hermes_shared/bin/agentka_check.py >> /var/log/agentka_check.log 2>&1\n' > /etc/cron.d/hermes_selfcare && chmod 644 /etc/cron.d/hermes_selfcare && cat /etc/cron.d/hermes_selfcare
```

## ผลข้างเคียงที่เกิดขึ้นจริงแล้ว
• ผม ssh เข้า host แบบ shell ไม่ได้อีก (โดยเจตนา) — งาน host ผ่าน 6 op เท่านั้น
• แก้ `config.yaml` / `crontab` / `/usr/local` ไม่ได้ → ต้องพี่
• รันสคริปต์ใหม่ = ต้องพี่ regenerate manifest (นี่คือราคาของ C)
1. เขียน `host_exec.py` + manifest + log format (ขั้น 1)
2. ทดสอบในโหมด dry-run บน host (ยังไม่ติด forced command) — ยิง 8 เคส
3. backup authorized_keys → ติด forced command (ขั้น 2) → ทดสอบซ้ำ 8 เคส
4. ถ้าเคส 4/6/8 ไม่ผ่าน = rollback ทันทีและรายงาน

## ข้อจำกัดที่จะเกิดขึ้นจริงหลังทำเสร็จ
• ผมจะ **ตั้ง cron / แก้ config / โพสต์ Discord จาก host ไม่ได้อีก** ยกเว้นผ่าน op ที่อนุญาต (ต้องเพิ่ม op สำหรับ post ถ้าพี่ต้องการให้ผมโพสต์เอง)
• งานใหม่บน host = ต้องพี่เพิ่ม hash ก่อน (ช้าลง แต่ปลอดภัยจริง)
