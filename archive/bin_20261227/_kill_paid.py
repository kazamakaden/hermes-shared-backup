#!/usr/bin/env python3
"""_kill_paid.py — ปิดการใช้ DeepSeek (จ่ายเงิน) ทั้งระบบ ให้เหลือแต่โมเดลฟรี
- เพิ่ม PAID_DISABLED=1 ใน .env
- handoff.sh: ถ้า PAID_DISABLED=1 และ engine เป็น dsh/dsh-pro → ปฏิเสธทันที (exit 7)
- route.sh: ตัด dsh/dsh-pro ออกจาก chain อัตโนมัติเมื่อ PAID_DISABLED=1
"""
import pathlib, re, os

ENVF = pathlib.Path("/root/.hermes/.env")
t = ENVF.read_text(encoding="utf-8")
if "PAID_DISABLED" not in t:
    t = t.rstrip() + "\nPAID_DISABLED=1\nPAID_ENGINES=dsh,dsh-pro\n"
    ENVF.write_text(t, encoding="utf-8")
print("env:", [l for l in ENVF.read_text(encoding='utf-8').splitlines() if l.startswith("PAID")])

h = pathlib.Path("/root/hermes_shared/bin/handoff.sh")
s = h.read_text(encoding="utf-8")
guard = '''# --- kill-switch: ห้ามใช้ engine ที่จ่ายเงิน (Kamin: free only) ---
if [ "${PAID_DISABLED:-0}" = "1" ]; then
  case "$ENGINE" in
    dsh|dsh-pro|deepseek*)
      echo "[handoff] BLOCKED: $ENGINE เป็น engine จ่ายเงิน (PAID_DISABLED=1) -> ใช้ตัวฟรี" >&2
      exit 7 ;;
  esac
fi
'''
if "PAID_DISABLED" not in s:
    s = s.replace('ENGINE="${1:?engine: gemini|dsh}"', 'ENGINE="${1:?engine: gemini|dsh}"\n' + guard, 1)
    h.write_text(s, encoding="utf-8")
print("handoff guard:", "PAID_DISABLED" in h.read_text(encoding='utf-8'))

r = pathlib.Path("/root/hermes_shared/bin/route.sh")
rt = r.read_text(encoding="utf-8")
if "PAID_DISABLED" not in rt:
    rt = rt.replace('[ "${NO_FALLBACK:-0}" = "1" ] && CHAIN="$ENGINE"',
                    '[ "${NO_FALLBACK:-0}" = "1" ] && CHAIN="$ENGINE"\nif [ "${PAID_DISABLED:-0}" = "1" ]; then CHAIN="$(echo "$CHAIN" | tr \' \' \'\\n\' | grep -vE \'^(dsh|dsh-pro)$\' | tr \'\\n\' \' \')"; fi')
    r.write_text(rt, encoding="utf-8")
print("route guard:", "PAID_DISABLED" in r.read_text(encoding='utf-8'))
