#!/usr/bin/env python3
"""net_report.py — รายงาน data เข้า/ออก VPS รายวันจาก vnstat -> Discord · usage: net_report.py [--dry]"""
import os, sys
sys.path[:] = [p for p in sys.path if os.path.realpath(p or ".") != os.path.dirname(os.path.realpath(__file__))]
import json, os, pathlib, subprocess, sys
from datetime import datetime, timezone, timedelta

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
ENVF = pathlib.Path("/root/.hermes/.env")
CH = os.environ.get("NET_REPORT_CHANNEL", "1571003475179868270")
DRY = "--dry" in sys.argv
LIMIT_GB = float(os.environ.get("NET_ALERT_GB", "20"))


def env(k, d=""):
    v = os.environ.get(k, "")
    try:
        for l in ENVF.read_text(errors="replace").splitlines():
            if l.startswith(k + "="): v = l.split("=", 1)[1].strip().strip('"').strip("'")
    except OSError: pass
    return v or d


def human(b):
    for u in ("B", "KB", "MB", "GB", "TB"):
        if b < 1024 or u == "TB": return f"{b:.1f} {u}"
        b /= 1024.0


def main():
    p = subprocess.run(["vnstat", "--json"], capture_output=True, text=True, timeout=30)
    d = json.loads(p.stdout)
    itfs = d.get("interfaces", [])
    itf = next((i for i in itfs if i.get("name") == "eth0"), itfs[0] if itfs else {})
    tr = itf.get("traffic", {})
    today = datetime.now(timezone(timedelta(hours=7))).strftime("%Y-%m-%d")
    days = tr.get("day", [])
    t0 = next((x for x in reversed(days) if f"{x['date']['year']}-{x['date']['month']:02d}-{x['date']['day']:02d}" == today), None)
    yday = days[-2] if len(days) > 1 else None
    mon = tr.get("month", [{}])[-1] if tr.get("month") else {}
    tot = tr.get("total", {})
    rx, tx = (t0["rx"] if t0 else 0), (t0["tx"] if t0 else 0)
    msg = (f"🌐 **VPS traffic** ({itf.get('name', 'eth0')}) {today}\n"
           f"วันนี้ — เข้า {human(rx)} · ออก {human(tx)}\n"
           f"เมื่อวาน — เข้า {human(yday['rx']) if yday else '-'} · ออก {human(yday['tx']) if yday else '-'}\n"
           f"เดือนนี้ — เข้า {human(mon.get('rx', 0))} · ออก {human(mon.get('tx', 0))}\n"
           f"ทั้งหมด — เข้า {human(tot.get('rx', 0))} · ออก {human(tot.get('tx', 0))}")
    if (rx + tx) > LIMIT_GB * 1024 ** 3:
        msg = f"⚠️ traffic วันนี้เกิน {LIMIT_GB:.0f} GB\n" + msg
    print(msg.replace("**", "") if DRY else msg)
    if DRY: return 0
    import requests
    r = requests.post(f"https://discord.com/api/v10/channels/{CH}/messages",
                      headers={"Authorization": "Bot " + env("DISCORD_BOT_TOKEN")},
                      json={"content": msg[:1900], "allowed_mentions": {"parse": []}}, timeout=20)
    print("posted", r.status_code)
    return 0


if __name__ == "__main__":
    sys.exit(main())
