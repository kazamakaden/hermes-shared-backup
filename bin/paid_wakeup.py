#!/usr/bin/env python3
"""paid_wakeup.py — 07:50 ICT ปลดล็อก DeepSeek (PAID_DISABLED=0) แล้วทดสอบว่าทำงาน
- ระหว่างนอน (22:00–07:50) DeepSeek ปิด · ตี 07:50 เปิดให้ cron ข่าวเช้า 08:00 ใช้ได้
usage: python3 paid_wakeup.py [--dry]
"""
import datetime, json, pathlib, subprocess, sys

BASE = pathlib.Path("/root/hermes_shared")
ENVF = pathlib.Path("/root/.hermes/.env")
CH = "1571003475179868270"
DRY = "--dry" in sys.argv

def ict():
    return datetime.datetime.now(datetime.UTC) + datetime.timedelta(hours=7)

def read_env():
    return ENVF.read_text(encoding="utf-8", errors="replace")

def get(k, txt=None):
    txt = txt if txt is not None else read_env()
    for line in txt.splitlines():
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    return ""

def setkey(k, v):
    txt = read_env()
    lines, done = [], False
    for line in txt.splitlines():
        if line.startswith(k + "="):
            lines.append(f"{k}={v}"); done = True
        else:
            lines.append(line)
    if not done:
        lines.append(f"{k}={v}")
    ENVF.write_text("\n".join(lines) + "\n", encoding="utf-8")

def main():
    before = get("PAID_DISABLED") or "0"
    print(f"[{ict():%Y-%m-%d %H:%M} ICT] PAID_DISABLED={before}")
    if DRY:
        print("DRY: จะตั้ง PAID_DISABLED=0 แล้วทดสอบ dsh (ไม่แก้อะไรจริง)")
        return 0
    setkey("PAID_DISABLED", "0")
    after = get("PAID_DISABLED")
    # ทดสอบจริงว่า dsh ถูกปลดล็อกและตอบได้
    r = subprocess.run(["bash", "-lc",
        "cd /root/hermes_shared && set -a && . /root/.hermes/.env && set +a && "
        "timeout 120 bash bin/handoff.sh dsh orders/_cf_probe.md /tmp"],
        capture_output=True, text=True)
    ok = r.returncode == 0
    msg = (f"⏰ **07:50 — ปลดล็อก DeepSeek แล้ว**\n"
           f"• PAID_DISABLED: {before} → {after}\n"
           f"• ทดสอบ dsh: {'✅ ตอบได้ (exit 0)' if ok else '❌ exit ' + str(r.returncode)}\n"
           f"• ข่าวเช้า 08:00 / research follow-up 08:40 / coder digest 09:00 พร้อมใช้\n")
    if not ok:
        msg += "• log ท้ายสุด: " + (r.stderr or r.stdout)[-300:]
    pf = pathlib.Path("/tmp/wake_payload.json")
    pf.write_text(json.dumps({"content": msg[:1900], "allowed_mentions": {"parse": []}}, ensure_ascii=False), encoding="utf-8")
    p = subprocess.run(["curl", "-sS", "-X", "POST", f"https://discord.com/api/v10/channels/{CH}/messages",
        "-H", "Authorization: Bot " + get("DISCORD_BOT_TOKEN"), "-H", "Content-Type: application/json",
        "-d", "@" + str(pf)], capture_output=True, text=True)
    print(f"wake: PAID_DISABLED={after} dsh={'OK' if ok else 'FAIL'} post={'ok' if '\"id\"' in (p.stdout or '') else 'fail'}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
