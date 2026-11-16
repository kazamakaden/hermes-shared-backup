#!/usr/bin/env bash
# reset_integrity.sh — ตั้ง baseline ความสมบูรณ์ใหม่หลังอนุมัติจาก Kamin (17 พ.ย. 2026)
# ใช้เมื่อ: manifest/host_exec/authorized_keys เปลี่ยนโดยเจตนา แล้ว watchdog เตือน
set -uo pipefail
cd /root/hermes_shared || exit 1
python3 - <<'PY'
import pathlib
p = pathlib.Path("/root/hermes_shared/.integrity_baseline.json")
if p.is_file():
    p.unlink()
    print("[reset] ลบ baseline เก่าแล้ว")
else:
    print("[reset] ไม่มี baseline เก่า")
PY
echo "[run1] สร้าง baseline ใหม่"
python3 bin/guard_watchdog.py
echo "rc1=$?"
echo "[run2] ตรวจซ้ำ (ต้องเงียบ)"
out=$(python3 bin/guard_watchdog.py)
rc2=$?
echo "rc2=$rc2"
if [ -n "$out" ]; then echo "ยังเตือน: $out"; else echo "[ok] เงียบ = ผ่าน"; fi
python3 - <<'PY'
import json, pathlib
p = pathlib.Path("/root/hermes_shared/.integrity_baseline.json")
d = json.loads(p.read_text()) if p.is_file() else {}
print("[baseline]", {k: v[:12] for k, v in d.items()})
PY
