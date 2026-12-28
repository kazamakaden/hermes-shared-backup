#!/usr/bin/env python3
"""udon_env_watch.py — เฝ้าอากาศ/ฝน/ความร้อน อุดรธานี (Open-Meteo ฟรี ไม่ต้องคีย์)
เงียบถ้าปกติ · แจ้ง Discord เฉพาะเมื่อ PM2.5 >= 37.5 · ฝน >= 50% · อุณหภูมิสูงสุด >= 37°C
usage: udon_env_watch.py [--dry] [--force]"""
import json, os, pathlib, sys
sys.path[:] = [p for p in sys.path if os.path.realpath(p or ".") != os.path.dirname(os.path.realpath(__file__))]
from datetime import datetime, timedelta, timezone

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
ST = SH / "growth" / "env_watch_state.json"
ENVF = pathlib.Path("/root/.hermes/.env")
CH = os.environ.get("ENV_WATCH_CHANNEL", "1470423368569327864")
LAT, LON = 17.4138, 102.7872
TZ = timezone(timedelta(hours=7))
DRY = "--dry" in sys.argv
FORCE = "--force" in sys.argv


def env(k):
    try:
        for l in ENVF.read_text(errors="replace").splitlines():
            if l.startswith(k + "="): return l.split("=", 1)[1].strip().strip('"').strip("'")
    except OSError: pass
    return ""


def fetch(url):
    import requests
    r = requests.get(url, timeout=20)
    r.raise_for_status()
    return r.json()


def main():
    today = datetime.now(TZ).date().isoformat()
    try:
        aq = fetch(f"https://air-quality-api.open-meteo.com/v1/air-quality?latitude={LAT}&longitude={LON}&current=pm2_5,us_aqi")
        pm = float((aq.get("current") or {}).get("pm2_5") or 0)
        aqi = (aq.get("current") or {}).get("us_aqi")
        wx = fetch(f"https://api.open-meteo.com/v1/forecast?latitude={LAT}&longitude={LON}"
                   "&daily=temperature_2m_max,precipitation_probability_max&timezone=Asia%2FBangkok&forecast_days=1")
        d = wx.get("daily") or {}
        tmax = float((d.get("temperature_2m_max") or [0])[0])
        rain = int((d.get("precipitation_probability_max") or [0])[0] or 0)
    except Exception as e:
        print("env_watch: ดึงข้อมูลไม่ได้:", type(e).__name__, str(e)[:120]); return 1
    alerts = []
    if pm >= 37.5:
        alerts.append(f"😷 PM2.5 {pm:.1f} µg/m³ (US AQI {aqi}) — ใส่หน้ากากได้เลย")
    if rain >= 50:
        alerts.append(f"☔ โอกาสฝน {rain}% — พกร่ม")
    if tmax >= 37:
        alerts.append(f"🌡️ อุณหภูมิสูงสุด {tmax:.1f}°C — ระวังฮีทสโตรก")
    if not alerts:
        print(f"silent: อากาศอุดรปกติ (PM2.5 {pm:.1f} · ฝน {rain}% · สูงสุด {tmax:.1f}°C)"); return 0
    try: prev = json.loads(ST.read_text())
    except Exception: prev = {}
    key = f"{today}:{'|'.join(a[:2] for a in alerts)}"
    if not FORCE and prev.get("key") == key:
        print("silent: แจ้งไปแล้ววันนี้"); return 0
    msg = "🌤️ **อากาศอุดรธานีวันนี้**\n" + "\n".join("• " + x for x in alerts)
    print(msg.replace("**", ""))
    if DRY: return 0
    try:
        import requests
        requests.post(f"https://discord.com/api/v10/channels/{CH}/messages",
                      headers={"Authorization": "Bot " + env("DISCORD_BOT_TOKEN")},
                      json={"content": msg, "allowed_mentions": {"parse": []}}, timeout=15)
        ST.write_text(json.dumps({"key": key, "date": today}))
    except Exception as e:
        print("post fail", e); return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
