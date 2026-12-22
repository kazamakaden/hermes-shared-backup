# ORDER 20261221-agentka-time-system
ORDER: 20261221-agentka-time-system
TYPE: code
TO: CODER (Pi)
ROLE: CODER
WHY: Kamin สั่ง 21 ธ.ค. "go do all it" — Agent Ka ต้องมี QUEUE + estimate/actual + daily standup + aging alert
JOB: เขียน 3 สคริปต์ + QUEUE เริ่มต้น ใน /root/hermes_shared (ไม่แตะ order_log.py เดิม)
INPUT: /root/hermes_shared/bin/ (มี order_log.py, quota_guard.py, check_output.py อยู่แล้ว)
FACTS: Python 3.12 stdlib เท่านั้น · ห้ามเพิ่ม dependency · ไฟล์ใหม่ทั้งหมด
DONE: รัน 4 คำสั่งทดสอบด้านล่างผ่านทุกข้อ + พิมพ์ผลออกมา
FORMAT: ไฟล์ใหม่ 3 ไฟล์ + state/queue.json
CAP: งานเดียว ≤120 บรรทัด/ไฟล์
REPORT: 4 บรรทัด (ทำอะไร/ได้อะไร/ติดอะไร/ต่อ)

## ไฟล์ที่ต้องสร้าง (ทุกไฟล์อยู่ใต้ /root/hermes_shared)

### 1) state/queue.json — เริ่มต้น
```json
{"items": []}
```
แต่ละ item มี field: id (str), title (str), owner (str), status ("backlog"|"doing"|"blocked"|"done"),
created (ISO UTC), started (ISO|null), finished (ISO|null), due (ISO|null), est_min (int|null),
actual_min (int|null), order_file (str|null), note (str)
id สร้างอัตโนมัติรูปแบบ YYYYMMDD-HHMM-NN (NN = ลำดับในวันนั้น เริ่ม 01)

### 2) bin/queue.py — CLI (stdlib: argparse, json, datetime, pathlib, sys)
subcommands:
- `add "title" [--owner X] [--est 30] [--due 2026-12-23T10:00] [--order path]` → เพิ่ม status=backlog, created=now UTC, พิมพ์ id
- `start <id|id-prefix>` → status=doing, started=now; ถ้ามี doing อยู่แล้วและไม่ได้ระบุ --allow-multi ให้ exit 2 พร้อมข้อความ "WIP=1: ปิด <id> ก่อน"
- `done <id|id-prefix> [--min N]` → status=done, finished=now, actual_min=N (ถ้าไม่ใส่ ใช้เวลาจริงจาก started)
- `block <id|id-prefix> --note "..."` → status=blocked
- `list [--status S]` → ตาราง text: id | status | owner | est | actual | created(dd/mm) | title
- `report [--quiet]` → ข้อความ ≤8 บรรทัดสำหรับส่งแชท:
  `QUEUE 21/12 08:00 ICT: doing 1 · backlog 2 · blocked 0 · done วันนี้ 1`
  `▶ doing: 20261221-0800-01 ทำ QUEUE (est 30m, ค้าง 2h)`
  `⚠ เกินกำหนด: ...` (นับ due < now และ status != done && != backlog? ให้รวม backlog ด้วย)
  `⏱ ค้างเกิน 24h: <id> <title>` (doing/blocked ที่ started หรือ created เกิน 24h)
  ถ้าไม่มีอะไรให้ขึ้น "ว่าง"
- `aging [--hours 24]` → พิมพ์เฉพาะงาน doing/blocked ที่ค้างเกิน hours; exit 0 ถ้าไม่มี, exit 1 ถ้ามี (เพื่อให้ cron ใช้ต่อ)
- `--file` override path (default /root/hermes_shared/state/queue.json)
ข้อกำหนด: ข้อความすべて UTF-8, ใช้ภาษาไทยตามตัวอย่าง, id prefix match แบบ startswith (ต้องไม่กำกวม ไม่งั้น exit 3)
เขียน Thai comments สั้น ๆ และ error message ภาษาไทย-อังกฤษปนได้

### 3) bin/daily_standup.py — สรุปส่งแชท (stdlib)
ทำ: อ่าน state/queue.json → เรียก `python3 bin/queue.py report` (หรือ import) + ต่อบรรทัดโควตาจาก
`python3 bin/quota_guard.py status` (เอา 2 บรรทัดแรกของ output, ถ้า error ให้ข้าม)
พิมพ์ markdown ≤10 บรรทัด: หัวข้อ `**Standup 21/12 08:00 ICT**` + ผล report + บรรทัดโควตา
รองรับ `--json` ที่พิมพ์ JSON {"text": "..."} (สำหรับ sender อื่น)
exit 0 เสมอ (แม้ไฟล์ว่าง)

### 4) (ไม่ต้องเขียน) REPORT_CARD — เลขาจัดการเอง

## คำสั่งทดสอบ (ต้องรันจริงแล้วผ่าน)
```
cd /root/hermes_shared
python3 bin/queue.py add "ทดสอบest" --est 30 --owner agentka
python3 bin/queue.py list
python3 bin/queue.py start <id>            # ต้องสำเร็จ
python3 bin/queue.py add "งานสอง" ; python3 bin/queue.py start <id2>   # ต้อง exit 2 WIP=1
python3 bin/queue.py done <id> --min 45
python3 bin/queue.py report
python3 bin/queue.py aging --hours 24; echo "aging exit=$?"
python3 bin/daily_standup.py
python3 bin/daily_standup.py --json
```
หลังเทส: ล้าง state/queue.json กลับเป็น {"items": []} (เก็บของทดสอบออก) แล้ว `python3 bin/queue.py add` งานจริง 1 รายการ:
title "QUEUE + estimate/actual + standup", owner "agentka", est 30, status เริ่มเป็น backlog — เก็บ id ไว้รายงาน
