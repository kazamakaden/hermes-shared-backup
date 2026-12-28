#!/usr/bin/env bash
# reset_integrity.sh — ตั้ง baseline ความสมบูรณ์ใหม่หลัง "มนุษย์อนุมัติ" เท่านั้น
# usage: bash bin/reset_integrity.sh "<ชื่อผู้อนุมัติ> <หลักฐาน>"
#   เช่น: bash bin/reset_integrity.sh "Kamin Discord 17Nov 'อนุมัติ'"
# ไม่ใส่ชื่อผู้อนุมัติ = ปฏิเสธ (Agent Ka ห้ามอนุมัติตัวเอง)
# บันทึกร่องรอยลง logs/integrity_approvals.log : เวลา · ผู้อนุมัติ · hash เก่า → ใหม่
set -uo pipefail
cd /root/hermes_shared || exit 1
APPROVER="${1:-}"
if [ -z "$APPROVER" ]; then
  echo "REFUSED: ต้องระบุผู้อนุมัติ (มนุษย์) — ตัวอย่าง: bash bin/reset_integrity.sh \"Kamin Discord 17Nov\""
  exit 2
fi
BEFORE=$(python3 -c "import json,pathlib;p=pathlib.Path('.integrity_baseline.json');print(json.dumps(json.loads(p.read_text())) if p.is_file() else '{}')")
python3 - <<'PY'
import pathlib
p = pathlib.Path("/root/hermes_shared/.integrity_baseline.json")
if p.is_file():
    p.unlink()
    print("[reset] ลบ baseline เก่าแล้ว")
else:
    print("[reset] ไม่มี baseline เก่า")
PY
python3 bin/guard_watchdog.py >/dev/null 2>&1; rc1=$?
out=$(python3 bin/guard_watchdog.py 2>&1); rc2=$?
AFTER=$(python3 -c "import json,pathlib;p=pathlib.Path('.integrity_baseline.json');print(json.dumps(json.loads(p.read_text())) if p.is_file() else '{}')")
mkdir -p logs
printf '%s\t%s\trc=%s/%s\t%s -> %s\n' "$(TZ=Asia/Bangkok date '+%Y-%m-%d %H:%M ICT')" "$APPROVER" "$rc1" "$rc2" "$BEFORE" "$AFTER" >> logs/integrity_approvals.log
echo "[run1] rc=$rc1 [run2] rc=$rc2"
if [ -n "$out" ]; then echo "[ยังเตือน] $out"; exit 1; fi
echo "[ok] เงียบ = ผ่าน · บันทึกการอนุมัติแล้ว:"
tail -1 logs/integrity_approvals.log
