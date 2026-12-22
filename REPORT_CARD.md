# REPORT CARD — การ์ดรายงาน 1 บรรทัดของ Agent Ka (21 ธ.ค. 2026)

ทุกครั้งที่รายงานงานเข้า Kamin (ท้ายข้อความ) ต้องมี 1 บรรทัดนี้เสมอ:

`🎯 งานนี้: <งานปัจจุบัน> · ⏳ ค้าง: <งาน blocked/เกินกำหนด หรือ "ไม่มี"> · ➡️ ต่อไป: <ขั้นถัดไป>`

## ระบบเวลา/คิวของ Agent Ka (ของจริง 21 ธ.ค. 2026)
- `bin/queue.py` — QUEUE กลาง (state/queue.json) · WIP=1 (start งานที่ 2 จะ exit 2)
  - `add "title" [--est 30] [--due ISO] [--owner agentka] [--order path]`
  - `start <id>` · `done <id> [--min N]` · `block <id> --note ...` · `list` · `report` · `aging --hours 24`
- `bin/daily_standup.py` — สรุป ≤10 บรรทัด (queue + quota) · cron host 01:00 UTC (=08:00 ICT)
- `bin/queue_aging_alert.py` — เตือนเฉพาะเมื่องาน doing/blocked ค้าง >24 ชม. (เงียบถ้าไม่มี)
- Hermes cron: `agentka-daily-standup` (ทุกวัน 08:00 ICT → แชทนี้) · `agentka-aging-alert` (ทุก 6 ชม.)
- หลักการ: 1 ORDER = 1 รายการใน QUEUE · ใส่ `--est` ทุกครั้ง เพื่อเก็บ estimate vs actual
