#!/usr/bin/env python3
"""money_inbox.py — สแกน Gmail ธนาคาร (Krungthai) -> txns ใน growth/money.db + โพสต์ Discord
usage: money_inbox.py [--limit N] [--no-post]"""
import json, os, pathlib, re, sqlite3, subprocess, sys
sys.path[:] = [p for p in sys.path if os.path.realpath(p or ".") != os.path.dirname(os.path.realpath(__file__))]
from datetime import datetime, timedelta, timezone
import requests

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
G = str(SH / "bin" / "g.sh")
DB = SH / "growth" / "money.db"
ENVF = pathlib.Path("/root/.hermes/.env")
TZ = timezone(timedelta(hours=7))
CH_OUT, CH_IN, CH_SUM = "1570363223134183505", "1570363192813821992", "1570362780207554590"


def env(k, d=""):
    v = os.environ.get(k, "")
    try:
        for l in ENVF.read_text(errors="replace").splitlines():
            if l.startswith(k + "="): v = l.split("=", 1)[1].strip().strip('"').strip("'")
    except OSError: pass
    return v or d


def g(*a):
    p = subprocess.run(["bash", G] + list(a), capture_output=True, text=True, timeout=90)
    try: return json.loads(p.stdout)
    except Exception: return None


def conn():
    DB.parent.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(DB)
    c.execute("CREATE TABLE IF NOT EXISTS txns(id INTEGER PRIMARY KEY, msg_id TEXT UNIQUE, ts INTEGER, amount REAL, direction TEXT, ref TEXT, note TEXT)")
    return c


def parse(m):
    txt = re.sub(r"<[^>]+>", " ", m.get("body", "") or "").replace("&nbsp;", " ")
    subj = m.get("subject", "")
    if any(k in subj for k in ("รับเงิน", "เงินเข้า", "เข้าบัญชี")): d = "in"
    elif "โอนเงิน" in subj or "จ่ายบิล" in subj: d = "out"
    else: return None
    amt = re.search(r"จำนวนเงิน\s*:\s*([\d,]+(?:\.\d+)?)", txt)
    dt = re.search(r"วันที่ทำรายการ\s*:\s*(\d{2}/\d{2}/\d{4})\s+(\d{2}:\d{2}:\d{2})", txt)
    ref = re.search(r"หมายเลขอ้างอิง\s*:\s*(\S+)", txt)
    dst = re.search(r"ไปยังบัญชี\s*:\s*([^\r\n]+)", txt) or re.search(r"จากบัญชี\s*:\s*([^\r\n]+)", txt)
    if not (amt and dt): return None
    dd, t = dt.groups()
    y = int(dd[-4:]) - 543
    ts = int(datetime.strptime(dd[:2] + "/" + dd[3:5] + "/" + str(y) + " " + t, "%d/%m/%Y %H:%M:%S").replace(tzinfo=TZ).timestamp())
    return (ts, float(amt.group(1).replace(",", "")), d, ref.group(1) if ref else "",
            dst.group(1).strip()[:60] if dst else "")


def post(ch, msg):
    r = requests.post(f"https://discord.com/api/v10/channels/{ch}/messages",
                      headers={"Authorization": "Bot " + env("DISCORD_BOT_TOKEN")},
                      json={"content": msg[:1900], "allowed_mentions": {"parse": []}}, timeout=15)
    return r.status_code


def main():
    c = conn()
    lim = sys.argv[sys.argv.index("--limit") + 1] if "--limit" in sys.argv else 30
    nopost = "--no-post" in sys.argv
    daily = "--daily" in sys.argv
    msgs = g("gmail", "search", "from:krungthai.com newer_than:30d", "--max", str(lim)) or []
    new = []
    for s in msgs:
        mid = s.get("id")
        if c.execute("SELECT 1 FROM txns WHERE msg_id=?", (mid,)).fetchone(): continue
        p = parse(g("gmail", "get", mid) or {})
        if not p: continue
        if c.execute("SELECT 1 FROM txns WHERE msg_id LIKE 'ntf:%' AND direction=? AND abs(amount-?)<0.01 AND abs(ts-?)<=300", (p[2], p[1], p[0])).fetchone():
            continue  # แจ้งเตือนมือถือลงไปแล้วกันซ้ำ
        c.execute("INSERT OR IGNORE INTO txns(msg_id,ts,amount,direction,ref,note) VALUES(?,?,?,?,?,?)", (mid,) + p)
        new.append(p)
    c.commit()
    now = datetime.now(TZ)
    day0 = int(now.replace(hour=0, minute=0, second=0, microsecond=0).timestamp())
    mon0 = int(now.replace(day=1, hour=0, minute=0, second=0, microsecond=0).timestamp())
    try:
        import json as _j
        _ex = _j.loads((SH / "growth" / "budget.json").read_text()).get("exclude_note") or []
    except Exception:
        _ex = []

    def q(a, b):
        o = 0.0
        for amt, note in c.execute("SELECT amount,note FROM txns WHERE ts>=? AND ts<? AND direction='out'", (a, b)):
            if any(k in (note or "") for k in _ex): continue
            o += amt
        i = c.execute("SELECT coalesce(sum(amount),0) FROM txns WHERE ts>=? AND ts<? AND direction=?", (a, b, "in")).fetchone()[0]
        return o, i
    dout, din = q(day0, day0 + 86400)
    mout, min_ = q(mon0, mon0 + 32 * 86400)
    tot = c.execute("SELECT count(*), coalesce(sum(amount),0) FROM txns").fetchone()
    print(f"new={len(new)} | วันนี้: ออก {dout:.2f} เข้า {din:.2f} | เดือนนี้: ออก {mout:.2f} เข้า {min_:.2f} | ทั้งหมด: {tot[0]} รายการ {tot[1]:.2f} บาท")
    if nopost or (not new and not daily): return 0
    for ts, amt, d, ref, note in (new if not daily else new[:20]):
        when = datetime.fromtimestamp(ts, TZ).strftime("%d/%m %H:%M")
        if d == "out":
            post(CH_OUT, f"💸 **โอนออก** {amt:,.2f} บาท\n→ {note or '-'}\n🕒 {when} · ref {ref}")
        else:
            post(CH_IN, f"💰 **เงินเข้า** {amt:,.2f} บาท\n← {note or '-'}\n🕒 {when} · ref {ref}")
    footer = ""
    try:
        import subprocess as sp
        footer = "\n" + sp.run(["python3", str(SH / "bin" / "cost_log.py"), "today"], capture_output=True, text=True, timeout=15).stdout.strip()
        fr = sp.run(["python3", str(SH / "bin" / "friction.py"), "today"], capture_output=True, text=True, timeout=15).stdout.strip()
        if fr: footer += "\n" + fr
        mi = {}
        for l in pathlib.Path("/proc/meminfo").read_text().splitlines():
            k, v = l.split(":", 1); mi[k] = int(v.strip().split()[0])
        swap_u = 100 * (1 - mi.get("SwapFree", 0) / max(1, mi.get("SwapTotal", 1)))
        footer += f"\nRAM avail {mi.get('MemAvailable', 0) // 1024} MB · swap used {swap_u:.0f}%"
    except Exception:
        pass
    post(CH_SUM, f"📊 **สรุปเงินเข้า-ออก** {now.strftime('%d/%m %H:%M')}\n"
                  f"วันนี้ — ออก {dout:,.2f} · เข้า {din:,.2f}\nเดือนนี้ — ออก {mout:,.2f} · เข้า {min_:,.2f}\n"
                  f"ใหม่ {len(new)} รายการ: " + ", ".join(f"{'ออก' if p[2]=='out' else 'เข้า'} {p[1]:,.0f}" for p in new) + footer)
    print("posted:", len(new), "+1 summary")
    return 0


if __name__ == "__main__":
    sys.exit(main())
