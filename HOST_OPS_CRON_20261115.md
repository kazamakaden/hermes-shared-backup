# HOST OPS — 15 พ.ย. 2026 23:15 ICT · ติดตั้ง cron สคริปต์แบบ 0 token (ทำครั้งเดียว)

สคริปต์เขียนเสร็จและ **ทดสอบแล้ว** แต่ `cronjob_manage` ยอมรับเฉพาะไฟล์ใน `/root/.hermes/scripts/`
และ agent เขียนที่นั่นไม่ได้ (bridge จำกัดที่ `/root/hermes_shared`) → ต้องรันบน host 2 คำสั่ง:

```bash
# 1) คัดลอกสคริปต์เข้าโฟลเดอร์ cron
install -m 755 /root/hermes_shared/bin/cron_spec_report.py  /root/.hermes/scripts/cron_spec_report.py
install -m 755 /root/hermes_shared/bin/cron_spec_review.py  /root/.hermes/scripts/cron_spec_review.py

# 2) ทดสอบว่าเขียนผลได้จริง (ไม่เรียก LLM สำหรับตัวแรก)
python3 /root/.hermes/scripts/cron_spec_report.py
```

จากนั้นบอกผม 1 คำ — ผมจะสลับ 2 job:
- `d2c402aa7ccf` (08:00 spec report) → no_agent + `cron_spec_report.py`
- `66eaa967b119` (08:10 spec review) → no_agent + `cron_spec_review.py`

ผล: 2 job นี้เลิกเรียก LLM (~$0.001/วัน) ไม่ขึ้นกับโควตา gemini และไม่ต้องใช้ deepseek
หมายเหตุ: job `6d611727e7c4` (08:05 A/B 3 สูตร prompt) **ไม่แตะ** — มันต้องมี harness เทียบ 3 สูตรที่ยังไม่มี
จะแปลงเป็น 0 token ได้ก็ต่อเมื่อเขียน harness ก่อน
