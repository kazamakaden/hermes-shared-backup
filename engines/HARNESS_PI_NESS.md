# HARNESS, PI, NESS — เครื่องมือ coding agent เพิ่ม (23 พ.ย. 2026)

**สถานะ:** ติดตั้งใน sandbox สำเร็จทั้งคู่ · ยังไม่ทดสอบด้วยคีย์จริง (sandbox ไม่มี .env) · **ไม่เพิ่มที่นั่งทีม** — ใช้เป็น engine ของ CODER/WORKER/PLANNER ตามกติกา 11 ที่นั่ง

| เครื่องมือ | เวอร์ชัน | ติดตั้ง | ต้องมี |
|---|---|---|---|
| DeepSeek Harness (`dsh`) | 0.2.2-rc.1 (มีบน host แล้ว) | host `/usr/bin/dsh` | host `.env` |
| Pi (`pi`) | 1.6.0 | `npm i -g @earendil-works/pi-coding-agent` | Node ≥22.19 (sandbox 26.11.1) |
| Ness (`ness`) | 0.2.4 | `pip3 install ness-agent` | Python ≥3.12 (sandbox 3.13.16) |

## บทที่ใช้ (ไม่ใช่ที่นั่งใหม่ — ยืมบท CODER/WORKER เดิม)
> **Kamin สั่ง 23 พ.ย.: Agent Ka = เลขา (สั่งงาน/ตรวจ/รายงาน) · งานวางแผน = dsh** — ดู `/shared/SECRETARY_MODE.md`
| เครื่องมือ | ใช้ในบท | งานที่ให้ทำ | ไม่ให้ทำ |
|---|---|---|---|
| dsh | PLANNER/ADVISOR (#01/#04) | วางแผนงาน, งานคิดยาก/รีวิว, งานทั้งโปรเจกต์ | งาน batch เบา (เปลือง) |
| Pi | CODER (#02) | แก้โค้ดใน repo จริง: อ่าน/แก้/รันเทส, `--print` เดี่ยว ๆ, `--mode json` เมื่อเลขาต้อง parse ผล | งานที่ต้องมี sub-agent/plan mode (Pi ไม่มีในตัว) |
| Ness | WORKER (#03) | งานหลายขั้นที่ต้อง plan→act, แยก git worktree ต่อ, งานซ้ำ batch | งานแตะระบบ/ไฟล์สำคัญด้วย `--yolo` |

## ใช้งาน
- ตรวจ/ติดตั้งบน host ครั้งเดียว: `bash /root/hermes_shared/bin/harness_setup.sh` (idempotent, ไม่แตะ dsh เดิม)
- เรียกงานโค้ดแบบ one-shot: `bin/pi.sh "งาน" [dir]` · `bin/ness.sh "งาน" [dir]`
- ค่าเริ่มต้นทั้งคู่ = provider `deepseek`, model `deepseek-flash` (id ใน catalog ของ Pi) — override ด้วย `PI_MODEL`, `NESS_MODEL`, `PI_PROVIDER`, `NESS_BASE_URL`

## ที่ตรวจแล้ว / ที่ยังไม่ตรวจ
- ตรวจแล้ว: ติดตั้งได้, `--version` ตอบ, ยิงถึง API จริงของ DeepSeek (401 จากคีย์ปลอม = สายต่อถูก), model id ตรง catalog
- ยังไม่ตรวจ: คำตอบจริง 1 งานด้วยคีย์จริง (ต้องรันบน host) — ให้ `harness_setup.sh` ส่วน smoke test เป็นตัวยืนยัน

## ข้อควรระวัง
- ทั้งสองตัวรันโค้ด/แก้ไฟล์ได้เอง: รันใน repo ที่เราคุม และไม่ใส่ `--yolo` ของ ness ในงานที่แตะระบบ
- Pi ไม่มี sub-agent/plan mode ในตัว; Ness เป็น 0.x API ยังเปลี่ยนได้
