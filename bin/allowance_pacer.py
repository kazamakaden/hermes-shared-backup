#!/usr/bin/env python3
"""allowance_pacer.py — เพดานเงินรายเดือนเทียบกับ growth/money.db + เตือน 70/90/100% เข้า Discord
usage: allowance_pacer.py status | set <บาท> | cron   (ค่าตั้งเก็บใน growth/budget.json)"""
import json, os, pathlib, sqlite3, sys
sys.path[:] = [p for p in sys.path if os.path.realpath(p or ".") != os.path.dirname(os.path.realpath(__file__))]
from datetime import datetime, timedelta, timezone

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
DB = SH / "growth" / "money.db"
CFG = SH / "growth" / "budget.json"
ST = SH / "growth" / "allowance_state.json"
ENVF = pathlib.Path("/root/.hermes/.env")
CH = "1570362780207554590"
TZ = timezone(timedelta(hours=7))
DEFAULT = {"monthly_cap": 0, "exclude_note": ["คามิน ดวงมาลา"]}


def cfg():
    try:
        d = dict(DEFAULT); d.update(json.loads(CFG.read_text()))
        return d
    except Exception:
        return dict(DEFAULT)


def env(k):
    try:
        for l in ENVF.read_text(errors="replace").splitlines():
            if l.startswith(k + "="): return l.split("=", 1)[1].strip().strip('"').strip("'")
    except OSError: pass
    return ""


def month_stats(c):
    now = datetime.now(TZ)
    start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0).timestamp()
    ex = cfg()["exclude_note"] or []
    spent = 0.0
    for ts, amt, note in c.execute("SELECT ts,amount,note FROM txns WHERE direction='out' AND ts>=?", (start,)):
        if any(k in (note or "") for k in ex): continue
        spent += amt or 0
    days_in = (now.replace(day=28) + timedelta(days=4)).replace(day=1) - timedelta(days=1)
    left = max(1, days_in.day - now.day + 1)
    return now, spent, left


def main():
    a = sys.argv[1:]
    c = sqlite3.connect(DB) if DB.exists() else None
    if not a or a[0] == "status":
        cf = cfg(); cap = float(cf.get("monthly_cap") or 0)
        if not cap:
            print("allowance: ยังไม่ตั้งเพดาน — ตั้งด้วย: python3 bin/allowance_pacer.py set <บาท/เดือน>")
            return 0
        if c is None:
            print("allowance: ไม่พบ money.db"); return 1
        now, spent, left = month_stats(c)
        remain = cap - spent
        print(f"💰 งบเดือน {now.strftime('%m/%Y')}: ใช้ไป {spent:,.0f}/{cap:,.0f} ({spent / cap * 100:.0f}%) · เหลือ {remain:,.0f} · "
              f"ใช้ได้อีก {max(remain, 0) / left:,.0f}/วัน · เหลือ {left} วัน")
        return 0
    if a[0] == "set":
        if len(a) < 2:
            print("usage: allowance_pacer.py set <บาท/เดือน>"); return 1
        cf = cfg(); cf["monthly_cap"] = float(a[1].replace(",", ""))
        CFG.write_text(json.dumps(cf, ensure_ascii=False, indent=1))
        print("ตั้งเพดาน:", cf["monthly_cap"], "บาท/เดือน")
        return 0
    if a[0] == "cron":
        cf = cfg(); cap = float(cf.get("monthly_cap") or 0)
        if not cap or c is None: return 0
        now, spent, left = month_stats(c)
        pct = spent / cap * 100
        lvl = 100 if pct >= 100 else 90 if pct >= 90 else 70 if pct >= 70 else 0
        if not lvl: return 0
        try: prev = json.loads(ST.read_text())
        except Exception: prev = {}
        key = now.strftime("%Y-%m")
        if prev.get("month") == key and int(prev.get("level", 0)) >= lvl: return 0
        ST.write_text(json.dumps({"month": key, "level": lvl}))
        msg = (f"⚠️ งบเดือนนี้ใช้ไป {pct:.0f}% ({spent:,.0f}/{cap:,.0f}) เหลือ {left} วัน · ใช้ได้อีก {max(cap - spent, 0) / left:,.0f}/วัน"
               + (" — งบหมดแล้ว" if lvl >= 100 else ""))
        import requests
        requests.post(f"https://discord.com/api/v10/channels/{CH}/messages",
                      headers={"Authorization": "Bot " + env("DISCORD_BOT_TOKEN")},
                      json={"content": msg, "allowed_mentions": {"parse": []}}, timeout=15)
        print(msg)
        return 0
    print(__doc__); return 0


if __name__ == "__main__":
    sys.exit(main())
