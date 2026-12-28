#!/usr/bin/env python3
"""cron_noagent.py — ตัวรันกลางสำหรับ Hermes cron แบบ no_agent (ไม่ใช้ LLM)
ติดตั้งเป็นชื่อหลาย ๆ ชื่อใน /root/.hermes/scripts/ แล้วเลือกงานตามชื่อไฟล์ (sys.argv[0])
เช่น cron_coder_digest.py → รัน bin/coder-digest.py แล้ว print stdout"""
import os, pathlib, subprocess, sys

SH = pathlib.Path("/root/hermes_shared")
PY = sys.executable
JOBS = {
    "cron_coder_digest.py": [["bin/coder-digest.py"]],
    "cron_disk_daily.py": [["bin/disk_guard.py", "--apply"], ["bin/clean_cache.py"]],
    "cron_weekly_health.py": [["bin/growth_check.py"], ["bin/m3_window.py", "--cut", "2026-11-15"],
                              ["bin/eval_from_trace.py"]],
    "cron_spec_report.py": [["bin/cron_spec_report.py"]],
    "cron_spec_review.py": [["bin/cron_spec_review.py"]],
    "cron_cost_prev.py": [["bin/cost_monthly.py", "--prev", "--file"]],
    "cron_cost_now.py": [["bin/cost_monthly.py", "--file"]],
}


def main():
    name = os.path.basename(sys.argv[0])
    cmds = JOBS.get(name)
    if not cmds:
        print(f"cron_noagent: ไม่รู้จักงาน '{name}'"); return 1
    out = []
    rc = 0
    for args in cmds:
        p = subprocess.run([PY, *args], cwd=str(SH), capture_output=True, text=True, timeout=300)
        txt = (p.stdout or "").strip()
        if p.returncode != 0:
            if not txt:
                rc = p.returncode
            txt += ("\nERR: " + (p.stderr or "").strip()[-300:])
        if txt:
            out.append(txt[:1500])
    if name == "cron_disk_daily.py":
        p = subprocess.run(["df", "-h", "/"], capture_output=True, text=True, timeout=30)
        out.append((p.stdout or "").strip().splitlines()[-1])
    print("\n".join(out)[:1900])
    return rc


if __name__ == "__main__":
    sys.exit(main())
