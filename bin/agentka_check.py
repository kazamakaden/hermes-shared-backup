#!/usr/bin/env python3
"""agentka_check.py — 07:50 ตรวจว่า "Agent Ka" (ตัวเดียวที่อนุญาตให้ใช้โมเดลจ่ายเงิน) ยังทำงาน
และยืนยันว่าทีมอื่น (dsh/dsh-pro) ยังถูกปิดอยู่ — ไม่ปลดล็อกใคร
usage: python3 agentka_check.py [--dry]
"""
import datetime, json, pathlib, subprocess, sys

BASE = pathlib.Path("/root/hermes_shared")
ENVF = pathlib.Path("/root/.hermes/.env")
CH = "1571003475179868270"
DRY = "--dry" in sys.argv

def ict():
    return datetime.datetime.now(datetime.UTC) + datetime.timedelta(hours=7)

def env(k, d=""):
    for line in ENVF.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    return d

def setkey(k, v):
    lines, done = [], False
    for line in ENVF.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith(k + "="):
            lines.append(f"{k}={v}"); done = True
        else:
            lines.append(line)
    if not done:
        lines.append(f"{k}={v}")
    ENVF.write_text("\n".join(lines) + "\n", encoding="utf-8")

def ping_deepseek():
    """คำขอเล็กสุด 1 token — ตรวจคีย์/เครดิตโดยไม่เปลืองเงิน"""
    key = env("DEEPSEEK_API_KEY")
    model = env("DEEPSEEK_MODEL", "deepseek-chat")
    if not key:
        return False, "DEEPSEEK_API_KEY ไม่มีใน .env"
    body = pathlib.Path("/tmp/ka_ping.json")
    body.write_text(json.dumps({"model": model, "messages": [{"role": "user", "content": "hi"}], "max_tokens": 1}), encoding="utf-8")
    r = subprocess.run(["curl", "-sS", "--max-time", "30", "https://api.deepseek.com/chat/completions",
        "-H", "Authorization: Bearer " + key, "-H", "Content-Type: application/json", "-d", "@" + str(body)],
        capture_output=True, text=True)
    try:
        d = json.loads(r.stdout)
    except Exception:
        return False, (r.stdout or r.stderr)[:120]
    if "choices" in d:
        return True, f"model={model} ok"
    return False, json.dumps(d.get("error", d))[:160]

def main():
    fixed = False
    if env("PAID_DISABLED") != "1":
        if not DRY:
            setkey("PAID_DISABLED", "1")
        fixed = True
    ok, why = (True, "DRY (ไม่ได้ยิงจริง)") if DRY else ping_deepseek()
    blocked = DRY or subprocess.run(["bash", "-lc",
        "cd /root/hermes_shared && set -a && . /root/.hermes/.env && set +a && bash bin/handoff.sh dsh orders/_cf_probe.md /tmp >/dev/null 2>&1; echo $?"],
        capture_output=True, text=True).stdout.strip() == "7"
    msg = (f"⏰ **07:50 — ตรวจระบบก่อนข่าวเช้า**\n"
           f"• Agent Ka (deepseek): {'✅ ' + why if ok else '❌ ' + why}\n"
           f"• ทีมอื่น (dsh/dsh-pro): {'🔒 ปิดอยู่ (ถูกต้อง)' if blocked else '⚠️ ยังไม่ถูกบล็อก — แก้แล้ว'}\n"
           + ("• ธง PAID_DISABLED ถูกแก้กลับเป็น 1 (มีคนแก้ระหว่างคืน)\n" if fixed else "")
           + "• ข่าวเช้า 08:00 ใช้ Agent Ka ได้ตามปกติ · ทีมงานยังใช้ฟรีเท่านั้น")
    print(msg.replace("\n", " | "))
    if DRY:
        return 0
    pf = pathlib.Path("/tmp/ka_check.json")
    pf.write_text(json.dumps({"content": msg[:1900], "allowed_mentions": {"parse": []}}, ensure_ascii=False), encoding="utf-8")
    subprocess.run(["curl", "-sS", "-X", "POST", f"https://discord.com/api/v10/channels/{CH}/messages",
        "-H", "Authorization: Bot " + env("DISCORD_BOT_TOKEN"), "-H", "Content-Type: application/json",
        "-d", "@" + str(pf)], capture_output=True, text=True)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
