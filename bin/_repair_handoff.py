#!/usr/bin/env python3
"""_repair_handoff.py — ซ่อม handoff.sh ที่พังจาก guard + ย้าย remap ใน route.sh ให้ทำงานก่อน echo"""
import pathlib, re, ast

# 1) ซ่อม handoff.sh
h = pathlib.Path("/root/hermes_shared/bin/handoff.sh")
lines = h.read_text(encoding="utf-8").splitlines()
fixed = []
for ln in lines:
    if ln.startswith("; ORDER="):
        ln = ln[2:]
    fixed.append(ln)
h.write_text("\n".join(fixed) + "\n", encoding="utf-8")

# ตรวจ syntax ด้วย bash -n
import subprocess
chk = subprocess.run(["bash", "-n", str(h)], capture_output=True, text=True)
print("handoff syntax:", "OK" if chk.returncode == 0 else chk.stderr.strip()[:200])
print("guard present:", "PAID_DISABLED" in h.read_text(encoding='utf-8'))

# 2) route.sh: remap ต้องมาก่อน echo (ย้ายจากหลัง NO_FALLBACK ไปก่อน HANDOFF=)
r = pathlib.Path("/root/hermes_shared/bin/route.sh")
t = r.read_text(encoding="utf-8")
old_remap = '''# --- ถ้าปิดตัวจ่ายเงิน ให้ remap engine ไปตัวฟรีก่อนตั้ง chain ---
if [ "${PAID_DISABLED:-0}" = "1" ]; then
  case "$ENGINE" in
    dsh|dsh-pro|deepseek*) ENGINE="groq"; echo "[route] PAID_DISABLED -> engine เปลี่ยนเป็น groq" ;;
  esac
fi
'''
t = t.replace(old_remap, "")
if "PAID_DISABLED -> engine" not in t:
    t = t.replace('HANDOFF="$(dirname "$0")/handoff.sh"', old_remap + 'HANDOFF="$(dirname "$0")/handoff.sh"', 1)
r.write_text(t, encoding="utf-8")
chk2 = subprocess.run(["bash", "-n", str(r)], capture_output=True, text=True)
print("route syntax:", "OK" if chk2.returncode == 0 else chk2.stderr.strip()[:200])
