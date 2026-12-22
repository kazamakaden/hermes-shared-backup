#!/usr/bin/env python3
"""ops_watch.py — เฝ้าเว็บ/SSL/GitHub repos (cron 15 นาที) → แจ้ง Discord เมื่อสถานะเปลี่ยน
targets: growth/ops_targets.json = [{"name":"...","url":"https://...","ssl":true}]
usage: ops_watch.py [--init]"""
import os, sys
sys.path[:] = [p for p in sys.path if os.path.realpath(p or ".") != os.path.dirname(os.path.realpath(__file__))]
import json, os, pathlib, socket, ssl, sys, time
from datetime import datetime, timezone

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
TF = SH / "growth" / "ops_targets.json"
ST = SH / "growth" / "ops_state.json"
ENVF = pathlib.Path("/root/.hermes/.env")
CH = os.environ.get("WATCHDOG_ALERT_CHANNEL", "1571003475179868270")
DEFAULT = [{"name": "VPS web (sslip)", "url": "https://162-35-23-55.sslip.io/hook/ping", "ssl": True}]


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


def ssl_days(host, port=443):
    try:
        ctx = ssl.create_default_context()
        with socket.create_connection((host, port), timeout=10) as s:
            with ctx.wrap_socket(s, server_hostname=host) as ss:
                exp = ss.getpeercert()["notAfter"]
        return (datetime.strptime(exp, "%b %d %H:%M:%S %Y %Z").replace(tzinfo=timezone.utc) - datetime.now(timezone.utc)).days
    except Exception:
        return None


def check_http(url):
    import requests
    t0 = time.time()
    try:
        r = requests.get(url, timeout=12, headers={"User-Agent": "ops_watch/1.0"})
        return r.status_code, int((time.time() - t0) * 1000)
    except Exception as e:
        return type(e).__name__, int((time.time() - t0) * 1000)


def main():
    if "--init" in sys.argv or not TF.exists():
        TF.parent.mkdir(parents=True, exist_ok=True)
        if not TF.exists(): TF.write_text(json.dumps(DEFAULT, ensure_ascii=False, indent=1))
        print("targets:", TF); return 0
    targets = json.loads(TF.read_text())
    state = json.loads(ST.read_text()) if ST.exists() else {}
    alerts = []
    for t in targets:
        name, url = t.get("name", t.get("url")), t.get("url")
        if not url: continue
        code, ms = check_http(url)
        ok = isinstance(code, int) and 200 <= code < 400
        prev = state.get(name, {}).get("ok")
        state.setdefault(name, {})
        state[name].update({"ok": ok, "code": code, "ms": ms, "ts": int(time.time())})
        if ok is False and prev is not False:
            alerts.append(f"🔴 {name} ล่ม — HTTP {code} ({ms} ms) {url}")
        elif ok and prev is False:
            alerts.append(f"🟢 {name} กลับมาปกติ (HTTP {code}, {ms} ms)")
        if t.get("ssl") and url.startswith("https://"):
            host = url.split("//")[1].split("/")[0]
            d = ssl_days(host)
            state[name]["ssl_days"] = d
            if d is not None:
                for lim, tag in ((3, "🚨"), (7, "⚠️"), (14, "ℹ️")):
                    if 0 <= d <= lim and state[name].get("ssl_warned", 99) > lim:
                        alerts.append(f"{tag} SSL {host} หมดใน {d} วัน")
                        state[name]["ssl_warned"] = lim
                        break
    ST.write_text(json.dumps(state, ensure_ascii=False))
    if alerts:
        post("🌐 **ops_watch**\n" + "\n".join(alerts))
    print(f"checked {len(targets)} targets · alerts {len(alerts)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
