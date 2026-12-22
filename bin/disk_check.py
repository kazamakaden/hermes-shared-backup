#!/usr/bin/env python3
"""disk_check.py — เตือน Discord ถ้าดิสก์/RAM/swap ใกล้เต็ม · เงียบถ้าปกติ"""
import os, sys
sys.path[:] = [p for p in sys.path if os.path.realpath(p or ".") != os.path.dirname(os.path.realpath(__file__))]
import json, os, pathlib, shutil, sys

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
ENVF = pathlib.Path("/root/.hermes/.env")
CH = os.environ.get("WATCHDOG_ALERT_CHANNEL", "1571003475179868270")
FREE_MIN_GB = float(os.environ.get("DISK_FREE_MIN_GB", "3"))
USED_MAX = float(os.environ.get("DISK_USED_MAX", "0.85"))
SWAP_MAX = float(os.environ.get("SWAP_USED_MAX", "0.70"))


def env(k, d=""):
    v = os.environ.get(k, "")
    try:
        for l in ENVF.read_text(errors="replace").splitlines():
            if l.startswith(k + "="): v = l.split("=", 1)[1].strip().strip('"').strip("'")
    except OSError: pass
    return v or d


def meminfo():
    d = {}
    for l in pathlib.Path("/proc/meminfo").read_text().splitlines():
        k, v = l.split(":", 1)
        d[k] = int(v.strip().split()[0])
    return d


def main():
    u = shutil.disk_usage("/")
    free_gb = u.free / 1024 ** 3
    used_pct = u.used / u.total
    m = meminfo()
    swap_tot, swap_free = m.get("SwapTotal", 0), m.get("SwapFree", 0)
    swap_used = 1 - (swap_free / swap_tot) if swap_tot else 0.0
    probs = []
    if free_gb < FREE_MIN_GB: probs.append(f"ดิสก์เหลือ {free_gb:.1f} GB (< {FREE_MIN_GB:.0f} GB)")
    if used_pct > USED_MAX: probs.append(f"ดิสก์ใช้ {used_pct*100:.0f}% (> {USED_MAX*100:.0f}%)")
    if swap_used > SWAP_MAX: probs.append(f"swap ใช้ {swap_used*100:.0f}% (> {SWAP_MAX*100:.0f}%)")
    if not probs:
        print(f"silent: disk free {free_gb:.1f} GB · used {used_pct*100:.0f}% · swap {swap_used*100:.0f}% · avail {(m.get('MemAvailable',0)/1024):.0f} MB")
        return 0
    msg = "🪫 **disk_check**\n" + "\n".join("• " + p for p in probs)
    print(msg.replace("**", ""))
    if "--dry" in sys.argv: return 0
    import requests
    r = requests.post(f"https://discord.com/api/v10/channels/{CH}/messages",
                      headers={"Authorization": "Bot " + env("DISCORD_BOT_TOKEN")},
                      json={"content": msg[:1900], "allowed_mentions": {"parse": []}}, timeout=20)
    print("posted", r.status_code)
    return 0


if __name__ == "__main__":
    sys.exit(main())
