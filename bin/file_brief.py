#!/usr/bin/env python3
"""file_brief.py — File/Task Briefing รายวัน: Drive แก้ล่าสุด + Calendar วันนี้ + Gmail unread → Discord (1 ครั้ง/วัน)
usage: file_brief.py [--dry] [--days N]"""
import os, sys
sys.path[:] = [p for p in sys.path if os.path.realpath(p or ".") != os.path.dirname(os.path.realpath(__file__))]
import json, os, pathlib, subprocess, sys
from datetime import datetime, timedelta, timezone

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
G = str(SH / "bin" / "g.sh")
ENVF = pathlib.Path("/root/.hermes/.env")
DRY = "--dry" in sys.argv
ACC = sys.argv[sys.argv.index("--account") + 1] if "--account" in sys.argv else "default"
DAYS = int(sys.argv[sys.argv.index("--days") + 1]) if "--days" in sys.argv else 1


def env(k, d=""):
    v = os.environ.get(k, "")
    try:
        for l in ENVF.read_text(errors="replace").splitlines():
            if l.startswith(k + "="): v = l.split("=", 1)[1].strip().strip('"').strip("'")
    except OSError: pass
    return v or d


def g(*args):
    try:
        p = subprocess.run(["bash", G] + (["-a", ACC] if ACC != "default" else []) + list(args), capture_output=True, text=True, timeout=90)
        return json.loads(p.stdout)
    except Exception as e:                                          # noqa: BLE001
        return [{"_err": str(e)[:120]}]


def main():
    now = datetime.now(timezone(timedelta(hours=7)))
    since = (now - timedelta(days=DAYS)).strftime("%Y-%m-%dT%H:%M:%S")
    day0 = now.strftime("%Y-%m-%dT00:00:00+07:00")
    day1 = (now + timedelta(days=1)).strftime("%Y-%m-%dT00:00:00+07:00")
    files = g("drive", "search", "--raw-query", f'modifiedTime > "{since}"', "--max", "8")
    evs = g("calendar", "list", "--start", day0, "--end", day1, "--max", "8")
    mail = g("gmail", "search", "is:unread -category:promotions -category:social", "--max", "5")
    # กัน brief ว่าง '? — ': ถ้า g() คืน _err แปลว่า token/เน็ตมีปัญหา → ไม่โพสต์ brief เปล่า ให้ exit 1 แทน
    errs = [f"{nm}: {str(lst[0]['_err'])[:100]}" for nm, lst in (("drive", files), ("calendar", evs), ("gmail", mail))
            if isinstance(lst, list) and lst and isinstance(lst[0], dict) and "_err" in lst[0]]
    if errs:
        print("BRIEF ERROR — Google ไม่ตอบ:", " | ".join(errs))
        return 1
    L = [f"📌 **File/Task Briefing** [{ACC}] {now.strftime('%d/%m %H:%M')}"]
    L.append(f"📁 Drive แก้ล่าสุด {DAYS} วัน ({len(files)}):")
    L += [f"   • {f.get('name', '?')} — {str(f.get('modifiedTime', ''))[5:16].replace('T', ' ')}" for f in files[:8]]
    L.append(f"🗓️ Calendar วันนี้ ({len(evs)}):")
    L += [f"   • {str(e.get('start', ''))[11:16]} {e.get('summary', '?')}" for e in evs[:8]]
    L.append(f"✉️ Gmail unread (ไม่รวม promo/social): {len(mail)}")
    items = []
    for i, m in enumerate(mail[:5], 1):
        text = f"{m.get('from', '?').split('<')[0].strip()[:28]} — {m.get('subject', '')[:50]}"
        items.append({"id": i, "kind": "mail", "text": text, "ref": m.get("id", ""), "status": "pending"})
        L.append(f"   {i}. {text}")
    L.append("ตอบ: `<id> draft` · `<id> snooze 3h` · `<id> done`")
    msg = "\n".join(L)
    print(msg if DRY else msg.replace("**", ""))
    if DRY: return 0
    try:
        (SH / "growth" / "brief_items.json").write_text(json.dumps({"date": now.isoformat(), "items": items}, ensure_ascii=False))
    except Exception:
        pass
    import requests
    ch = env("BRIEF_CHANNEL", env("DISCORD_HOME_CHANNEL", "1470423368569327864"))
    r = requests.post(f"https://discord.com/api/v10/channels/{ch}/messages",
                      headers={"Authorization": "Bot " + env("DISCORD_BOT_TOKEN")},
                      json={"content": msg[:1900], "allowed_mentions": {"parse": []}}, timeout=20)
    print("posted", r.status_code)
    return 0


if __name__ == "__main__":
    sys.exit(main())
