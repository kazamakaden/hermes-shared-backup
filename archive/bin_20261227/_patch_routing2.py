#!/usr/bin/env python3
"""_patch_routing2.py — ย้ายบล็อก quota-aware ไปหลัง CHAIN ถูกตั้งค่า + retest hook"""
import pathlib

p = pathlib.Path("/root/hermes_shared/bin/route.sh")
t = p.read_text(encoding="utf-8")

block = (
    "# --- quota-aware: ถ้า gemini ใกล้/หมดโควตา ให้ใช้ groq ก่อน ---\n"
    "if ! python3 /root/hermes_shared/bin/quota_guard.py check gemini >/dev/null 2>&1; then\n"
    "  case \"$CHAIN\" in\n"
    "    gemini*) CHAIN=\"groq openrouter gemini\"; echo \"[route] gemini quota ไม่เหลือ -> ใช้ groq ก่อน\" ;;\n"
    "  esac\n"
    "fi\n\n"
)
# 1) ลบบล็อกเดิม (ที่วางผิดตำแหน่ง)
if block in t:
    t = t.replace(block, "", 1)
else:
    # เผื่อบรรทัดว่างต่างกัน: ตัดตั้งแต่ marker ถึง echo [route] order=
    i = t.find("# --- quota-aware")
    j = t.find('echo "[route] order=')
    if 0 <= i < j:
        t = t[:i] + t[j:]

# 2) ใส่ใหม่ก่อน loop
anchor = "for E in $CHAIN; do"
assert anchor in t, "anchor missing"
if "quota-aware" not in t:
    t = t.replace(anchor, block + anchor, 1)

p.write_text(t, encoding="utf-8")
print("quota block position ok:", t.index("# --- quota-aware") > t.index("CHAIN=\"$ENGINE\"") and t.index("# --- quota-aware") < t.index("for E in $CHAIN; do"))
print("lines:", len(t.splitlines()))
