#!/usr/bin/env python3
"""approve.py — gate ขออนุมัติก่อน action เสี่ยง (ส่งอีเมล / ลบไฟล์ / push main / ใช้จ่ายเกิน cap)
usage: approve.py request "ส่งอีเมลถึง X เรื่อง Y"   → ได้ 4-digit code + โพสต์ Discord
       approve.py verify 1234                       → ผ่าน/ไม่ผ่าน
       approve.py list"""
import os, sys
sys.path[:] = [p for p in sys.path if os.path.realpath(p or ".") != os.path.dirname(os.path.abspath(__file__))]
import json, os, pathlib, random, sys, time

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
ST = SH / "growth" / "approvals.json"
ENVF = pathlib.Path("/root/.hermes/.env")
CH = os.environ.get("WATCHDOG_ALERT_CHANNEL", "1571003475179868270")
TTL = 600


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
    a = sys.argv[1:]
    if not a: print(__doc__); return 1
    st = json.loads(ST.read_text()) if ST.exists() else {}
    cmd = a[0]
    if cmd == "request":
        action = " ".join(a[1:]).strip()
        if not action: print("ต้องระบุ action"); return 1
        code = f"{random.randint(0, 9999):04d}"
        st[code] = {"action": action, "ts": int(time.time()), "expires": int(time.time()) + TTL, "status": "pending"}
        ST.write_text(json.dumps(st, ensure_ascii=False))
        post(f"🔐 **ขออนุมัติ**: {action}\nตอบ `YES {code}` ภายใน 10 นาที")
        print("code:", code); return 0
    if cmd == "verify":
        code = (a[1] if len(a) > 1 else "").strip()
        rec = st.get(code)
        if not rec: print("FAIL: code ไม่ถูก"); return 1
        if rec.get("status") == "approved": print("FAIL: code ถูกใช้แล้ว"); return 1
        if rec["expires"] < time.time(): print("FAIL: หมดเวลา"); return 1
        rec["status"] = "approved"; rec["approved_at"] = int(time.time())
        ST.write_text(json.dumps(st, ensure_ascii=False))
        print("APPROVED:", rec["action"]); return 0
    if cmd == "list":
        for k, v in st.items():
            left = max(0, v["expires"] - int(time.time()))
            print(k, v["status"], f"left {left}s", v["action"][:60])
        return 0
    print("unknown cmd"); return 1


if __name__ == "__main__":
    sys.exit(main())
