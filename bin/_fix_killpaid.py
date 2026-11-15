#!/usr/bin/env python3
"""_fix_killpaid.py — remap engine ไปตัวฟรีเมื่อ PAID_DISABLED=1 (bulk/deep ที่เคยใช้ dsh)"""
import pathlib
r = pathlib.Path("/root/hermes_shared/bin/route.sh")
t = r.read_text(encoding="utf-8")
anchor = '[ "${NO_FALLBACK:-0}" = "1" ] && CHAIN="$ENGINE"'
remap = '''# --- ถ้าปิดตัวจ่ายเงิน ให้ remap engine ไปตัวฟรีก่อนตั้ง chain ---
if [ "${PAID_DISABLED:-0}" = "1" ]; then
  case "$ENGINE" in
    dsh|dsh-pro|deepseek*) ENGINE="groq"; echo "[route] PAID_DISABLED -> engine เปลี่ยนเป็น groq" ;;
  esac
fi
'''
if "PAID_DISABLED -> engine" not in t:
    t = t.replace(anchor, remap + anchor, 1)
    r.write_text(t, encoding="utf-8")
import ast  # noqa
print("remap added:", "PAID_DISABLED -> engine" in r.read_text(encoding='utf-8'))
