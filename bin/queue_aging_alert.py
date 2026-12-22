#!/usr/bin/env python3
"""queue_aging_alert.py — cron wrapper: พิมพ์แจ้งเตือนเฉพาะเมื่องาน doing/blocked ค้างเกิน 24 ชม.
ไม่มีงานค้าง → ไม่พิมพ์อะไร (cron no_agent จะไม่ส่งข้อความ)"""
import subprocess
import sys

BASE = "/root/hermes_shared"


def main():
    r = subprocess.run(
        [sys.executable, BASE + "/bin/queue.py", "aging", "--hours", "24"],
        capture_output=True, text=True, cwd=BASE,
    )
    out = r.stdout.strip()
    if r.returncode == 1 and out:
        print("⚠ **Aging alert** — งานค้างเกิน 24 ชม.")
        print(out)
    # rc 0 = ไม่มีงานค้าง / rc อื่น = error เงียบ


if __name__ == "__main__":
    main()
