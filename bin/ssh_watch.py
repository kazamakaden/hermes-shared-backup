#!/usr/bin/env python3
"""ssh_watch.py — เฝ้า SSH login ใหม่จาก journalctl (cron ทุก 1 นาที) -> Discord"""
import json, os, pathlib, re, subprocess, sys, time
sys.path[:] = [p for p in sys.path if os.path.realpath(p or ".") != os.path.dirname(os.path.abspath(__file__))]
from datetime import datetime

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
ST = SH / "growth" / "ssh_watch.json"
ENVF = pathlib.Path("/root/.hermes/.env")
CH = os.environ.get("WATCHDOG_ALERT_CHANNEL", "1571003475179868270")
R = re.compile(r"Accepted (\S+) for (\S+) from ([\d.:a-fA-F]+)")


def env(k, d=""):
    v = os.environ.get(k, "")
    try:
        for l in ENVF.read_text(errors="replace").splitlines():
            if l.startswith(k + "="): v = l.split("=", 1)[1].strip().strip('"').strip("'")
    except OSError: pass
    return v or d


def post(msg):
    try:
        import requests
        requests.post(f"https://discord.com/api/v10/channels/{CH}/messages",
                      headers={"Authorization": "Bot " + env("DISCORD_BOT_TOKEN")},
                      json={"content": msg[:1900], "allowed_mentions": {"parse": []}}, timeout=15)
    except Exception:
        pass


def main():
    if not ST.exists():
        ST.write_text(json.dumps({"since": int(time.time())}))
        print("init since now"); return 0
    st = json.loads(ST.read_text())
    since = st.get("since", int(time.time()))
    p = subprocess.run(["journalctl", "-u", "ssh", "--since", "@" + str(since), "--no-pager", "-o", "short-iso"],
                       capture_output=True, text=True, timeout=30)
    hits = []
    for l in p.stdout.splitlines():
        m = R.search(l)
        if m:
            ip = m.group(3)
            if ip.startswith(("172.17.", "127.", "10.", "192.168.")): continue  # internal (sandbox/gateway)
            ts = l.split()[0]
            hits.append((ts, m.group(1), m.group(2), ip))
    if hits:
        post("🔐 **SSH login**\n" + "\n".join(f"• {u} via {meth} from {ip} ({ts[11:19]})" for ts, meth, u, ip in hits[:5]))
    st["since"] = int(time.time()) - 5
    ST.write_text(json.dumps(st))
    print("new logins:", len(hits))
    return 0


if __name__ == "__main__":
    sys.exit(main())
