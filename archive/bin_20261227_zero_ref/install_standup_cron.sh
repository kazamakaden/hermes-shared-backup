#!/usr/bin/env bash
# install_standup_cron.sh — ติดตั้ง cron standup 08:00 ICT (01:00 UTC) + aging alert ทุก 6 ชม.
set -euo pipefail
TMP=$(mktemp)
crontab -l 2>/dev/null | grep -v "daily_standup.py" | grep -v "queue.py aging" > "$TMP" || true
echo "0 1 * * * python3 /root/hermes_shared/bin/daily_standup.py >> /root/hermes_shared/logs/standup.log 2>&1" >> "$TMP"
echo "0 */6 * * * python3 /root/hermes_shared/bin/queue.py aging --hours 24 >> /root/hermes_shared/logs/aging.log 2>&1 || true" >> "$TMP"
crontab "$TMP"
rm -f "$TMP"
crontab -l | tail -4
