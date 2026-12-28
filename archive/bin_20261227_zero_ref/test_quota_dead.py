#!/usr/bin/env python3
"""test_quota_dead.py — เทสต์ว่า dead.txt หมดอายุเองเมื่อขึ้นวันใหม่ (บั๊ก 17 พ.ย.)
รัน: python3 bin/test_quota_dead.py   (exit 0 = ผ่าน)
"""
import pathlib
import subprocess
import sys

BASE = pathlib.Path("/shared/growth/quota")
GUARD = "/shared/bin/quota_guard.py"
DEAD = BASE / "dead.txt"
SKIP = BASE / "skip.txt"
fails = []


def run(*a):
    return subprocess.run([sys.executable, GUARD, *a], capture_output=True, text=True)


def case():
    backup = DEAD.read_text(encoding="utf-8") if DEAD.is_file() else ""
    try:
        # 1) dead ที่ลงวันที่เมื่อวาน ต้องหมดอายุ (ไม่ถูกตัด) · dead แบบ PERMANENT ต้องยังถูกตัด
        DEAD.write_text("gemini|2026-11-16 429 โควตาหมด\ndeepseek|PERMANENT พักตามสั่ง\n", encoding="utf-8")
        r = run("skipfile")
        skip = SKIP.read_text(encoding="utf-8").split()
        if "gemini" in skip:
            fails.append("gemini(เมื่อวาน) ยังถูกตัด — ต้องหมดอายุ")
        if "deepseek" not in skip:
            fails.append("deepseek(PERMANENT) หลุดจาก skip — ต้องยังถูกตัด")
        if "หมดอายุ" not in r.stdout:
            fails.append("ไม่มีข้อความแจ้งหมดอายุ")

        # 2) dead ที่ลงวันที่วันนี้ ต้องถูกตัดตามปกติ
        today = subprocess.run([sys.executable, "-c",
                                "import datetime;print((datetime.datetime.now(datetime.UTC)+datetime.timedelta(hours=7)).strftime('%Y-%m-%d'))"],
                               capture_output=True, text=True).stdout.strip()
        DEAD.write_text(f"groq|{today} 429 วันนี้\n", encoding="utf-8")
        run("skipfile")
        if "groq" not in SKIP.read_text(encoding="utf-8").split():
            fails.append("groq(วันนี้) ไม่ถูกตัด — ต้องถูกตัด")

        # 3) คำสั่ง dead --permanent เขียนได้และไม่ซ้ำ engine เดิม
        run("dead", "gemini", "ทดสอบ", "--permanent")
        lines = [l for l in DEAD.read_text(encoding="utf-8").splitlines() if l.strip()]
        if sum(1 for l in lines if l.startswith("gemini|")) != 1:
            fails.append("คำสั่ง dead เขียนซ้ำ engine เดิม")
        if not any("PERMANENT" in l for l in lines if l.startswith("gemini|")):
            fails.append("--permanent ไม่ถูกบันทึก")
    finally:
        DEAD.write_text(backup, encoding="utf-8")
        run("skipfile")


case()
if fails:
    print("FAIL")
    for f in fails:
        print(" -", f)
    sys.exit(1)
print("PASS 3/3 (dead หมดอายุรายวัน · วันนี้ยังตัด · dead --permanent)")
