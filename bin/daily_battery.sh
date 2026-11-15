#!/usr/bin/env bash
# daily_battery.sh — รันชุดทดสอบทั้ง 5 ระดับด้วย Groq (ฟรี) แล้วต่อท้าย log
# ใช้กับ cron รายวัน: 0 19 * * * bash /root/hermes_shared/bin/daily_battery.sh >> /root/hermes_shared/bench/daily.log 2>&1
set -uo pipefail
export PATH=/root/.local/bin:$PATH
cd /root/hermes_shared || exit 2
mkdir -p bench/daily
DAY="$(date -u +%Y-%m-%d)"
OUT="bench/daily/${DAY}.jsonl"
{
  echo "=== $DAY $(date -u +%H:%M:%SZ) battery start ==="
  python3 bin/fight_test.py   groq 2>&1 | sed "s/^/t1 /"
  python3 bin/fight_test2.py  groq 2>&1 | sed "s/^/t2 /"
  python3 bin/fight_test3.py  groq 2>&1 | sed "s/^/t3 /"
  python3 bin/fight_test4.py  groq 2>&1 | sed "s/^/t4 /"
  python3 bin/fight_test5.py  groq 2>&1 | sed "s/^/t5 /"
  echo "=== $DAY battery end ==="
} >> "bench/daily.log" 2>&1
# เก็บผลดิบแบบ machine-readable: บรรทัดสุดท้ายของแต่ละผล
for f in fight fight2 fight3 fight4 fight5; do
  [ -f "bench/${f}/results.jsonl" ] && tail -1 "bench/${f}/results.jsonl" >> "$OUT"
done
echo "daily battery done -> $OUT"
# ตรวจ regression จาก time series (ไม่เรียก LLM, $0)
python3 bin/regression_check.py || echo "!! regression alert — ดู bench/regression.log && guides/regression-playbook.md"
