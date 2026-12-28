#!/usr/bin/env python3
"""money_weekly.py — สรุปรายจ่ายสัปดาห์นี้เทียบเฉลี่ย 4 สัปดาห์ก่อน (แยกหมวดจาก note) + บิลใกล้ครบกำหนด → Discord"""
import os, pathlib, sqlite3, sys, time
sys.path[:] = [p for p in sys.path if os.path.realpath(p or ".") != os.path.dirname(os.path.realpath(__file__))]
from datetime import datetime, timedelta, timezone

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
DB = SH / "growth" / "money.db"
ENVF = pathlib.Path("/root/.hermes/.env")
TZ = timezone(timedelta(hours=7))
CH = os.environ.get("MONEY_CHANNEL", "1570362780207554590")
DRY = "--dry" in sys.argv
EXCLUDE = []
try:
    import json as _j
    EXCLUDE = _j.loads((SH / "growth" / "budget.json").read_text()).get("exclude_note") or []
except Exception:
    pass
CATS = [("-food", ["กาแฟ", "อเมซอน", "อาหาร", "ข้าว", "ร้าน", "ชา", "milk"]),
        ("-transfer", ["คามิน", "โอน"]),
        ("-bills", ["ค่าไฟ", "ค่าน้ำ", "เน็ต", "เช่า", "บิล", "bill"]),
        ("-transport", ["บัส", "taxi", "น้ำมัน", "เดินทาง", "รถ"])]


def env(k, d=""):
    v = os.environ.get(k, "")
    try:
        for l in ENVF.read_text(errors="replace").splitlines():
            if l.startswith(k + "="): v = l.split("=", 1)[1].strip().strip('"').strip("'")
    except OSError: pass
    return v or d


def cat(note):
    n = (note or "").lower()
    for name, kws in CATS:
        if any(k in n for k in kws): return name
    return "-other"


def main():
    c = sqlite3.connect(DB)
    now = datetime.now(TZ)
    t_end = int(now.timestamp())
    t_7 = t_end - 7 * 86400
    t_35 = t_end - 35 * 86400
    cur, prev = {}, {}
    for ts, amt, note in c.execute("SELECT ts,amount,note FROM txns WHERE direction='out' AND ts>=?", (t_7,)):
        if any(k in (note or "") for k in EXCLUDE): continue
        k = cat(note); cur[k] = cur.get(k, 0) + amt
    for ts, amt, note in c.execute("SELECT ts,amount,note FROM txns WHERE direction='out' AND ts>=? AND ts<?", (t_35, t_7)):
        if any(k in (note or "") for k in EXCLUDE): continue
        k = cat(note); prev[k] = prev.get(k, 0) + amt
    lines = [f"📅 **สรุปสัปดาห์** {now.strftime('%d/%m')} (7 วัน)"]
    total = sum(cur.values())
    lines.append(f"รวมจ่าย {total:,.2f} บาท")
    for k in sorted(set(cur) | set(prev)):
        v = cur.get(k, 0); avg = prev.get(k, 0) / 4
        flag = " ⚠️ สูงกว่าปกติ" if avg > 0 and v > avg * 1.5 else ""
        lines.append(f"  {k}: {v:,.2f} (เฉลี่ย 4 วิ: {avg:,.2f}){flag}")
    # bills due in 3 days
    try:
        import calendar
        today = now.date()
        for name, amt, due_day in c.execute("SELECT name,amount,due_day FROM bills"):
            for add in (0, 1):
                m = today.month + add
                y = today.year + (m - 1) // 12
                mm = (m - 1) % 12 + 1
                d = min(due_day, calendar.monthrange(y, mm)[1])
                due = today.replace(year=y, month=mm, day=d)
                if due < today: continue
                if (due - today).days <= 3:
                    lines.append(f"  🔔 บิล: {name} {amt:,.2f} ครบ {due.isoformat()} (อีก {(due - today).days} วัน)")
                break
    except Exception:
        pass
    msg = "\n".join(lines)
    print(msg.replace("**", ""))
    if DRY: return 0
    try:
        import requests
        requests.post(f"https://discord.com/api/v10/channels/{CH}/messages",
                      headers={"Authorization": "Bot " + env("DISCORD_BOT_TOKEN")},
                      json={"content": msg[:1900], "allowed_mentions": {"parse": []}}, timeout=15)
        print("posted")
    except Exception as e:
        print("post fail", e)
    return 0


if __name__ == "__main__":
    sys.exit(main())
