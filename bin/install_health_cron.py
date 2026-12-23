#!/usr/bin/env python3
import subprocess
MARK = "# AK-HEALTH-20261223"
LINES = [
    MARK,
    "15 1 * * * cd /root/hermes_shared && flock -n /tmp/health.lock python3 bin/health_log.py check >/dev/null 2>&1",
    "30 12 * * 0 cd /root/hermes_shared && flock -n /tmp/billwatch.lock python3 bin/bill_watch.py check >/dev/null 2>&1",
]
cur = subprocess.run(["crontab", "-l"], capture_output=True, text=True).stdout
if MARK not in cur:
    new = cur.rstrip("\n") + "\n" + "\n".join(LINES) + "\n"
    r = subprocess.run(["crontab", "-"], input=new, capture_output=True, text=True)
    print("health/bill cron rc", r.returncode, r.stderr[:150])
else:
    print("already")
print("cron lines:", subprocess.run(["crontab", "-l"], capture_output=True, text=True).stdout.count("\n"))
