# TEAM RENEW — 23 พ.ย. 2026 (Kamin สั่ง)
**สรุป:** Agent Ka = เลขา (สั่ง/ตรวจ/รายงาน) · วางแผน = dsh · โค้ด = Pi · งานหลายขั้น = Ness · คง 11 ที่นั่ง ไม่เพิ่มคน

## 1) บทใหม่ (สายงานเดียว)
- **เลขา (Agent Ka)** — รับคำสั่งคุณ → เขียน ORDER (HEADER+PROGRAM) → ส่ง agent → ตรวจ diff/รันเทส/GATE → รายงาน 4 บรรทัด · **ไม่เขียนแผนเอง ไม่ทำ bulk เอง**
- **วางแผน (PLANNER)** — dsh / DeepSeek Harness 0.2.2 บน host · คิดโครง แบ่งงาน ตรวจสถาปัตยกรรม
- **ลงโค้ด (CODER)** — Pi 1.6.0 · แก้ repo จริง อ่าน/แก้/รันเทส, `--print` เดี่ยว, `--mode json` ให้เลขา parse
- **งานหลายขั้น/batch (WORKER)** — Ness 0.2.4 · plan→act, แยก worktree ต่อ, งานซ้ำ · ห้าม `--yolo` กับไฟล์ระบบ
- **คงเดิม:** GROQ (เร็ว/สำรอง), IMAGE (pollinations/CF), GOOGLE (gws), BRAVE (search), SANDBOX (docker), RESEARCHER (research.py gemini→groq), WRITER (groq→gemini), ADVISOR (dsh-pro)

## 2) ลำดับงานจริง (ทุกงานเดินเส้นเดียวกัน)
1. คุณสั่ง → 2. เลขาออก ORDER + `handoff.sh dsh` (แผน) → 3. Pi/Ness ลงมือ → 4. เลขาตรวจ diff + `check_output.py` GATE → 5. รายงานคุณ 4 บรรทัด

## 3) ช่วยให้ดีขึ้นจริงไหม — ตอบตรง ๆ
- **ดีขึ้นถ้า:** งานที่ต้องแก้โค้ดจริงหลายไฟล์ (Pi วนใน repo ได้เอง), งานที่ต้องแยกสาขาทำพร้อมกัน (Ness worktree), งานที่ต้องคิดโครงก่อนลงมือ (dsh)
- **ไม่ดีขึ้นถ้า:** งานสั้น/ตอบคำถาม (เพิ่มชั้น = ช้าลง เปลืองขึ้น) — งานพวกนี้เลขาทำเอง
- **ยังไม่มีหลักฐานว่า "ดีกว่าเดิม"** — ต้องวัด: ทำ 3 งานเทียบ (รับงานผ่านรอบแรก / เวลาที่ใช้ / ค่าใช้จ่าย) แล้วค่อยสรุป

## 4) ของจริงที่มีตอนนี้
- ติดตั้งแล้ว: Pi 1.6.0, Ness 0.2.4 (ทดสอบยิงถึง API DeepSeek จริงแล้วด้วยคีย์ปลอม = สายต่อถูก)
- ต้องรันบน host 1 ครั้ง: `bash /root/hermes_shared/bin/harness_setup.sh` (มี smoke test ด้วยคีย์จริง)
- Wrapper: `bin/pi.sh "งาน" [dir]` · `bin/ness.sh "งาน" [dir]` · ORDER ตัวอย่าง: `orders/harness_plan_01.md` (ผ่าน check_order_std)
- เอกสาร: `SECRETARY_MODE.md` · `engines/HARNESS_PI_NESS.md`
