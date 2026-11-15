#!/usr/bin/env python3
"""paid_guard.py — watchdog: บังคับให้ PAID_DISABLED=1 ตลอดเวลา (เฉพาะ Agent Ka ใช้โมเดลจ่ายเงิน)
เงียบเมื่อทุกอย่างปกติ · พิมพ์เฉพาะเมื่อต้องซ่อม (ใช้กับ cron แบบ no_agent)
"""
import pathlib, subprocess, sys

ENVF = pathlib.Path("/root/.hermes/.env")

def env(k):
    for line in ENVF.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    return None

def main():
    if env("PAID_DISABLED") == "1":
        return 0                      # ปกติ → เงียบ
    lines, done = [], False
    for line in ENVF.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith("PAID_DISABLED="):
            lines.append("PAID_DISABLED=1"); done = True
        else:
            lines.append(line)
    if not done:
        lines.append("PAID_DISABLED=1")
    ENVF.write_text("\n".join(lines) + "\n", encoding="utf-8")
    r = subprocess.run(["bash", "-lc",
        "cd /root/hermes_shared && set -a && . /root/.hermes/.env && set +a && bash bin/handoff.sh dsh orders/_cf_probe.md /tmp >/dev/null 2>&1; echo -n $?"],
        capture_output=True, text=True)
    print(f"⚠️ พบ PAID_DISABLED ถูกปิด → ตั้งกลับเป็น 1 แล้ว · dsh exit={r.stdout.strip()} (ต้องเป็น 7)")
    return 0

if __name__ == "__main__":
    sys.exit(main())
