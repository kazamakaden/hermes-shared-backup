#!/usr/bin/env python3
"""watchdog_alert.py — รัน guard_watchdog.py แล้วแจ้ง Discord เฉพาะเมื่อมีปัญหา
- ปกติ (stdout ว่าง) = เงียบ ไม่โพสต์อะไร
- มีปัญหา = โพสต์เข้า Discord + จำ signature ไว้ ไม่สแปมซ้ำ (แจ้งซ้ำเมื่อข้อความเปลี่ยน หรือผ่าน 24 ชม.)
usage: python3 bin/watchdog_alert.py [--dry] [--test]
  --dry   แค่บอกว่าจะแจ้งหรือเงียบ (ไม่โพสต์)
  --test  บังคับโพสต์เพื่อทดสอบช่องทาง
env: WATCHDOG_ALERT_CHANNEL (default = ช่อง ops เดิมของ agentka_check)
"""
import hashlib, json, os, pathlib, subprocess, sys, time

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
ENVF = pathlib.Path("/root/.hermes/.env")
STATE = SH / "growth" / "quota" / "watchdog_state.json"
CH = os.environ.get("WATCHDOG_ALERT_CHANNEL", "1571003475179868270")
DRY = "--dry" in sys.argv
TEST = "--test" in sys.argv


def env(k, d=""):
    if os.environ.get(k):
        return os.environ[k]
    try:
        found = d
        for line in ENVF.read_text(encoding="utf-8", errors="replace").splitlines():
            if line.startswith(k + "="):
                found = line.split("=", 1)[1].strip().strip('"').strip("'")
        return found
    except FileNotFoundError:
        return d


def post(msg):
    token = env("DISCORD_BOT_TOKEN")
    if not token:
        raise SystemExit("DISCORD_BOT_TOKEN missing")
    body = pathlib.Path("/tmp/wd_alert.json")
    body.write_text(json.dumps({"content": msg[:1900], "allowed_mentions": {"parse": []}}, ensure_ascii=False),
                    encoding="utf-8")
    r = subprocess.run(["curl", "-sS", "-X", "POST",
                        f"https://discord.com/api/v10/channels/{CH}/messages",
                        "-H", "Authorization: Bot " + token,
                        "-H", "Content-Type: application/json", "-d", "@" + str(body)],
                       capture_output=True, text=True)
    return (r.stdout or r.stderr).strip()[:200]


def main():
    p = subprocess.run([sys.executable, str(SH / "bin" / "guard_watchdog.py")],
                       capture_output=True, text=True)
    out = (p.stdout or "").strip()
    if TEST and not out:
        out = "TEST: watchdog ปกติ (ทดสอบช่องทางแจ้งเตือน)"
    sig = hashlib.sha256(out.encode()).hexdigest()[:12]
    prev = {}
    if STATE.is_file():
        try:
            prev = json.loads(STATE.read_text(encoding="utf-8"))
        except Exception:                                  # noqa: BLE001
            prev = {}
    should = bool(out) and (TEST or sig != prev.get("sig") or time.time() - float(prev.get("ts", 0)) > 86400)

    if not out:
        STATE.write_text(json.dumps({"sig": "clean", "ts": time.time()}), encoding="utf-8")
        print("silent: watchdog ปกติ")
        return 0
    if DRY:
        print("DRY:", "จะแจ้ง" if should else "ซ้ำ ไม่แจ้ง", "|", out[:160].replace("\n", " "))
        return 0
    if not should:
        print(f"silent: แจ้งไปแล้ว (sig={sig})")
        return 0
    msg = "⚠️ **integrity watchdog — พบปัญหา**\n" + out[:1500] + f"\n_จะไม่แจ้งซ้ำจนกว่าข้อความจะเปลี่ยน หรือ 24 ชม. (sig={sig})_"
    print("posted:", post(msg)[:160])
    STATE.write_text(json.dumps({"sig": sig, "ts": time.time()}), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
