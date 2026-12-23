#!/usr/bin/env python3
import subprocess
MARK = "# AK-RADAR-20261223"
LINE = "0 12 * * 0 cd /root/hermes_shared && flock -n /tmp/radar.lock python3 bin/radar.py run >/dev/null 2>&1"
cur = subprocess.run(["crontab", "-l"], capture_output=True, text=True).stdout
if MARK in cur:
    print("radar cron already installed")
else:
    new = cur.rstrip("\n") + "\n" + MARK + "\n" + LINE + "\n"
    r = subprocess.run(["crontab", "-"], input=new, capture_output=True, text=True)
    print("radar cron rc", r.returncode, r.stderr[:200])
print("cron lines:", subprocess.run(["crontab", "-l"], capture_output=True, text=True).stdout.count("\n"))
