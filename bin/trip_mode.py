#!/usr/bin/env python3
"""trip_mode.py — ถ้า Calendar มีทริป upcoming (≤48 ชม.) → สร้าง /root/sync/document/CurrentTrip/ + สรุปการจอง
usage: trip_mode.py [--dry]"""
import json, os, pathlib, re, subprocess, sys, time
from datetime import datetime, timedelta, timezone

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
G = str(SH / "bin" / "g.sh")
ST = SH / "growth" / "trip_state.json"
TRIPDIR = pathlib.Path("/root/sync/document/CurrentTrip")
TZ = timezone(timedelta(hours=7))
KW = ("ทริป", "เที่ยว", "เดินทาง", "โรงแรม", "hotel", "trip", "flight", "บิน", "ต่างจังหวัด", "vacation")
DRY = "--dry" in sys.argv


def g(*args):
    try:
        p = subprocess.run(["bash", G] + list(args), capture_output=True, text=True, timeout=90)
        return json.loads(p.stdout)
    except Exception:
        return []


def main():
    now = datetime.now(TZ)
    start = now.strftime("%Y-%m-%dT%H:%M:%S+07:00")
    end = (now + timedelta(days=3)).strftime("%Y-%m-%dT%H:%M:%S+07:00")
    evs = g("calendar", "list", "--start", start, "--end", end, "--max", "30")
    trips = [e for e in (evs if isinstance(evs, list) else []) if any(k in (e.get("summary", "") + " " + e.get("location", "")).lower() for k in KW)]
    st = json.loads(ST.read_text()) if ST.exists() else {}
    if not trips:
        if st.get("active"): print("trip ended ->", st); ST.write_text("{}")
        else: print("silent: no trip in 48h")
        return 0
    if DRY:
        print("DRY trip events:", [e.get("summary") for e in trips]); return 0
    TRIPDIR.mkdir(parents=True, exist_ok=True)
    mails = g("gmail", "search", "hotel OR flight OR booking OR โรงแรม OR ตั๋ว newer_than:10d", "--max", "8")
    lines = [f"# ทริป {now.strftime('%d/%m/%Y %H:%M')}", "", "## นัดหมาย"]
    for e in trips:
        stt = str(e.get("start", ""))[5:16].replace("T", " ")
        lines.append(f"- {stt} — {e.get('summary', '-')} {e.get('location', '')}")
    lines.append("")
    lines.append("## อีเมลจองที่เกี่ยวข้อง (ล่าสุด)")
    for m in (mails if isinstance(mails, list) else [])[:8]:
        lines.append(f"- {m.get('from', '?').split('<')[0].strip()[:24]} — {m.get('subject', '')[:60]} ({str(m.get('date', ''))[5:16]})")
    (TRIPDIR / "trip_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    ST.write_text(json.dumps({"active": True, "since": now.isoformat(), "events": [e.get("summary") for e in trips]}, ensure_ascii=False))
    print("trip folder updated:", TRIPDIR / "trip_summary.md", "| events", len(trips), "| mails", len(mails or []))
    return 0


if __name__ == "__main__":
    sys.exit(main())
