#!/usr/bin/env python3
import subprocess
MARK = "# AK-DECISIONS-20261223"
LINE = "10 1 * * * cd /root/hermes_shared && flock -n /tmp/decisions.lock python3 bin/decision_ledger.py due >/dev/null 2>&1"
cur = subprocess.run(["crontab", "-l"], capture_output=True, text=True).stdout
if MARK not in cur:
    new = cur.rstrip("\n") + "\n" + MARK + "\n" + LINE + "\n"
    r = subprocess.run(["crontab", "-"], input=new, capture_output=True, text=True)
    print("decision cron rc", r.returncode, r.stderr[:150])
else: print("already")
print("cron lines:", subprocess.run(["crontab","-l"],capture_output=True,text=True).stdout.count("\n"))
