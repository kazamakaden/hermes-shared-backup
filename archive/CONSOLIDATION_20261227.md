# Consolidation 2026-12-27 (ตาม verdict ของ Antigravity)

- archive สคริปต์ zero-reference 116 ไฟล์ → `archive/bin_20261227_zero_ref/` (MANIFEST อยู่ในโฟลเดอร์)
- archive `_*.py` + `.bak` 80 ไฟล์ → `archive/bin_20261227/` (MANIFEST อยู่ในโฟลเดอร์)
- `bin/` เหลือ 156 ไฟล์ (จาก 272)
- ปิด cron ซ้ำ/ว่าง 7 บรรทัด (เติม `#PAUSED-20261227`): daily_standup.py, queue.py aging, disk_check.py, cisco_coach.py, tick_5m.py, study_coach.py, deadman.py
- ลบ Hermes cron ที่ completed แล้ว 5 ตัว: mcp-skill-summary-0600, mcp-skill-research-night, growth-review-0615, deepseek-wakeup-0750, check5-build-1710
- crontab สำรองก่อนแก้: `archive/crontab_20261227.bak`
- นโยบาย: freeze ฟีเจอร์ใหม่ 2–4 สัปดาห์; สร้างใหม่เมื่อมีงานจริงซ้ำ ≥2 ครั้ง
