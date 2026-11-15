# HOST OPS — 15 พ.ย. 2026 23:20 ICT · ทางเลือก 0 token สำหรับ cron สเปก (ไม่บังคับแล้ว)

## สถานะจริงตอนนี้
- cron `d2c402aa7ccf` (08:00 spec report) + `66eaa967b119` (08:10 spec review) **สลับไปรันสคริปต์แล้ว**
  prompt เหลือบรรทัดเดียว: `python3 /shared/bin/cron_spec_report.py` / `cron_spec_review.py`
  → ผลลัพธ์แน่นอน ไม่ต้องให้โมเดลเรียบเรียง ไม่ขึ้นกับโควตา gemini
- ยังเป็น agent-mode เพราะ `cronjob_manage` ตรวจไฟล์ใน `/root/.hermes/scripts` ของ **host**
  ซึ่ง agent เขียนไม่ได้ (bridge จำกัดที่ /root/hermes_shared · path traversal ถูกบล็อก)
- ค่าใช้จ่ายต่อรอบ: ~1 tool call (~$0.0002) แทนการสร้างรายงานเต็ม

## ถ้าต้องการ 0 token จริง (ไม่บังคับ)
รันบน host 2 บรรทัด แล้วบอก agent 1 คำ:
```bash
install -m 755 /root/hermes_shared/bin/cron_spec_report.py /root/.hermes/scripts/cron_spec_report.py
install -m 755 /root/hermes_shared/bin/cron_spec_review.py /root/.hermes/scripts/cron_spec_review.py
```
จากนั้น agent สลับ 2 job เป็น `no_agent` (script=cron_spec_report.py / cron_spec_review.py) ให้ใน 1 นาที

## ยังไม่แตะ
- `6d611727e7c4` (08:05 A/B 3 สูตร prompt) — ต้องมี harness เทียบ 3 สูตรที่ยังไม่มีจริง
