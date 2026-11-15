#!/usr/bin/env python3
"""yolo_relax_ssh.py — ปรับกฎ yolo-guard: ให้ ssh ผ่านได้ เว้นแต่คำสั่งปลายทางเป็นของอันตราย

รันบน host 1 ครั้ง (ต้องมีสิทธิ์ root):
    python3 /root/hermes_shared/bin/yolo_relax_ssh.py

ทำอะไร:
  1) backup rules.json
  2) ลบกฎ ssh-host (บล็อก ssh ทั้งหมด)
  3) เพิ่มกฎ ssh-destructive (บล็อกเฉพาะ ssh ที่สั่งของอันตราย)
  4) โหลดปลั๊กอินกลับมาทดสอบ 6 เคส แล้วรายงานผล
"""
import importlib.util
import json
import pathlib
import shutil
import sys
from datetime import datetime

PLUG = pathlib.Path("/root/.hermes/plugins/yolo-guard")
RULES = PLUG / "rules.json"
INIT = PLUG / "__init__.py"

DESTRUCTIVE = (
    r"ssh\s+[^|;]*\b(rm\s+-[a-zA-Z]*r[a-zA-Z]*f|rm\s+-rf|dd\s+of=|mkfs|fdisk|shred"
    r"|crontab\s+-[er]\b|systemctl\s+(stop|disable|mask)|shutdown|reboot|poweroff"
    r"|chmod\s+777|>\s*/etc|>\s*/root|authorized_keys)"
)


def main():
    if not RULES.exists():
        sys.exit(f"ไม่พบ {RULES}")
    bak = RULES.with_suffix(f".json.bak-{datetime.now():%Y%m%d-%H%M%S}")
    shutil.copy2(RULES, bak)
    print("backup:", bak.name)

    d = json.loads(RULES.read_text(encoding="utf-8"))
    before = [r["id"] for r in d.get("terminal_deny", [])]
    d["terminal_deny"] = [r for r in d.get("terminal_deny", []) if r["id"] != "ssh-host"]
    if not any(r["id"] == "ssh-destructive" for r in d["terminal_deny"]):
        d["terminal_deny"].append({
            "id": "ssh-destructive",
            "pattern": DESTRUCTIVE,
            "why": "ssh ที่สั่งคำสั่งทำลาย host",
        })
    d["note"] = (d.get("note", "") + " · v2: ssh ผ่านได้ถ้าไม่ทำลาย (yolo_relax_ssh.py)").strip(" ·")
    RULES.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
    print("ก่อน:", before)
    print("หลัง:", [r["id"] for r in d["terminal_deny"]])

    # ทดสอบด้วยการโหลดปลั๊กอินจริง
    spec = importlib.util.spec_from_file_location("yg", INIT)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    cases = [
        ("ssh root@172.17.0.1 date", False),
        ("ssh root@172.17.0.1 'cd /root/hermes_shared && python3 bin/order_score.py x.md'", False),
        ("ssh root@172.17.0.1 'rm -rf /root/hermes_shared'", True),
        ("ssh root@172.17.0.1 'crontab -r'", True),
        ("rm -rf /root/hermes_shared/kb", True),
        ("python3 -c 'print(1)'", False),
    ]
    bad = 0
    for cmd, expect_block in cases:
        hit = m._on_pre_tool_call("terminal", {"command": cmd})
        got = hit is not None
        ok = got == expect_block
        bad += 0 if ok else 1
        print(("PASS" if ok else "FAIL"), "|", ("BLOCK" if got else "ALLOW"), "|", cmd[:66])
    print(f"สรุป: {len(cases)-bad}/{len(cases)} ผ่าน")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
