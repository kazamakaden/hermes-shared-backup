#!/usr/bin/env bash
# install_watchdog_cron.sh — ติดตั้ง cron 2 ตัว (ไม่ซ้ำ) ตามเวลาที่อนุมัติ 17 พ.ย. 2026
#   1) watchdog_alert.py ทุก 6 ชม. (แจ้ง Discord เฉพาะเมื่อมีปัญหา)
#   2) quota_guard.py skipfile เวลา 00:05 ICT = 17:05 UTC (ให้ dead.txt ที่ลงวันที่หมดอายุจริงทุกวัน)
set -uo pipefail
cd /root/hermes_shared || exit 1
mkdir -p logs
ADD1="15 */6 * * * python3 /root/hermes_shared/bin/watchdog_alert.py >> /root/hermes_shared/logs/watchdog.log 2>&1"
ADD2="5 17 * * * python3 /root/hermes_shared/bin/quota_guard.py skipfile >> /root/hermes_shared/logs/quota_skip.log 2>&1"
CUR="$(crontab -l 2>/dev/null || true)"
NEW="$CUR"
case "$CUR" in *watchdog_alert.py*) echo "[skip] watchdog cron มีอยู่แล้ว" ;; *) NEW="$NEW
$ADD1"; echo "[add ] watchdog_alert ทุก 6 ชม." ;; esac
case "$CUR" in *"quota_guard.py skipfile"*) echo "[skip] quota skipfile cron มีอยู่แล้ว" ;; *) NEW="$NEW
$ADD2"; echo "[add ] quota skipfile 00:05 ICT (17:05 UTC)" ;; esac
printf '%s\n' "$NEW" | sed '/^$/d' | crontab -
echo "=== 3 บรรทัดท้ายของ crontab ==="
crontab -l | tail -3
