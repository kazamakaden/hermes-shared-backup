#!/usr/bin/env python3
"""deadline_watch.py — สแกน Gmail บัญชี udontech (วิทยาลัย) หางาน/สอบ/กำหนดส่ง แล้วโพสต์ Discord
usage: deadline_watch.py [--dry] [--days 14]   (เงียบถ้าไม่พบอะไรใน N วันข้างหน้า)"""
import json, os, pathlib, re, subprocess, sys
sys.path[:] = [p for p in sys.path if os.path.realpath(p or ".") != os.path.dirname(os.path.realpath(__file__))]
from datetime import datetime, timedelta, timezone

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
ENVF = pathlib.Path("/root/.hermes/.env")
CH = "1571003475179868270"
TZ = timezone(timedelta(hours=7))
DRY = "--dry" in sys.argv
DAYS = int(sys.argv[sys.argv.index("--days") + 1]) if "--days" in sys.argv else 14
KW = re.compile(r"กำหนดส่ง|ส่งงาน|การบ้าน|สอบ|deadline|due|นัด|ประชุม|กิจกรรม|อบรม")
THAI_M = {"ม.ค": 1, "ก.พ": 2, "มี.ค": 3, "เม.ย": 4, "พ.ค": 5, "มิ.ย": 6, "ก.ค": 7, "ส.ค": 8, "ก.ย": 9, "ต.ค": 10, "พ.ย": 11, "ธ.ค": 12}


def env(k):
    try:
        for l in ENVF.read_text(errors="replace").splitlines():
            if l.startswith(k + "="): return l.split("=", 1)[1].strip().strip('"').strip("'")
    except OSError: pass
    return ""


def gmail_dates(text, today):
    out = []
    for d, mo in re.findall(r"(\d{1,2})\s*(ม\.ค\.?|ก\.พ\.?|มี\.ค\.?|เม\.ย\.?|พ\.ค\.?|มิ\.ย\.?|ก\.ค\.?|ส\.ค\.?|ก\.ย\.?|ต\.ค\.?|พ\.ย\.?|ธ\.ค\.?)", text):
        m = THAI_M.get(mo[:3]) or THAI_M.get(mo)
        if m:
            for y in (today.year, today.year + 1):
                try:
                    cand = datetime(y, m, int(d), tzinfo=TZ).date()
                except ValueError:
                    continue
                if cand >= today - timedelta(days=1):
                    out.append(cand); break
    for d, mo in re.findall(r"(\d{1,2})\.(\d{1,2})\.", text):
        try: out.append(datetime(today.year, int(mo), int(d), tzinfo=TZ).date())
        except ValueError: pass
    for d, mo, yy in re.findall(r"(\d{1,2})/(\d{1,2})/(\d{2,4})", text):
        y = int(yy) + (2000 if len(yy) == 2 else 0)
        if y > 2400: y -= 543
        try: out.append(datetime(y, int(mo), int(d), tzinfo=TZ).date())
        except ValueError: pass
    return out


def main():
    q = f'(กำหนดส่ง OR ส่งงาน OR การบ้าน OR สอบ OR deadline OR กิจกรรม) newer_than:{DAYS}d -category:promotions -category:social'
    p = subprocess.run(["bash", str(SH / "bin" / "g.sh"), "-a", "udontech", "gmail", "search", q, "--max", "15"],
                       capture_output=True, text=True, timeout=120)
    try:
        msgs = json.loads(p.stdout)
    except Exception:
        print("deadline_watch: gmail error", (p.stdout or p.stderr)[:200]); return 1
    today = datetime.now(TZ).date()
    hits = []
    for m in msgs if isinstance(msgs, list) else []:
        txt = (m.get("subject", "") + " " + m.get("snippet", ""))
        if not KW.search(txt):
            continue
        ds = [d for d in gmail_dates(txt, today) if 0 <= (d - today).days <= DAYS]
        if not ds:
            continue
        d = min(ds)
        hits.append((d, (d - today).days, m.get("subject", "")[:70], m.get("from", "")[:30]))
    if not hits:
        print("deadline_watch: ไม่พบ deadline ใน", DAYS, "วัน"); return 0
    hits.sort()
    L = [f"📅 **กำหนดการ/เดดไลน์ (udontech) {DAYS} วันข้างหน้า**"]
    for d, left, subj, frm in hits[:10]:
        L.append(f"• อีก {left} วัน ({d.strftime('%d/%m')}): {subj} — {frm}")
    msg = "\n".join(L)
    print(msg)
    if DRY: return 0
    import requests
    requests.post(f"https://discord.com/api/v10/channels/{CH}/messages",
                  headers={"Authorization": "Bot " + env("DISCORD_BOT_TOKEN")},
                  json={"content": msg[:1900], "allowed_mentions": {"parse": []}}, timeout=15)
    return 0


if __name__ == "__main__":
    sys.exit(main())
