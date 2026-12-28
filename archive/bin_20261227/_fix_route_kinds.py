#!/usr/bin/env python3
"""_fix_route_kinds.py — แก้ mapping kind -> engine ให้ตรงกับหลักฐานที่วัดได้"""
import pathlib, subprocess

r = pathlib.Path("/root/hermes_shared/bin/route.sh")
t = r.read_text(encoding="utf-8")
old = '''case "$KIND" in
    bulk|batch|repeat|data) ENGINE=dsh ;;
    deep|design|review|arch) ENGINE=dsh-pro ;;
    free|backup|cheap|short) ENGINE=groq ;;
    *) ENGINE=gemini ;;
  esac'''
new = '''case "$KIND" in
    json|schema|extract|data) ENGINE=groq ;;      # JSON 5/5 + เร็ว 0.8-2s (cf ได้ 0/5)
    code|impl|function|short|free|backup|cheap) ENGINE=groq ;;
    rules|rulemix|constraints) ENGINE=groq ;;     # groq 89.7% -> ถ้าตกไป dsh
    research|report|long|writing) ENGINE=gemini ;;
    deep|design|review|arch|audit) ENGINE=dsh-pro ;;
    bulk|batch|repeat) ENGINE=dsh ;;
    *) ENGINE=groq ;;
  esac'''
if old in t:
    t = t.replace(old, new)
else:
    raise SystemExit("ไม่พบบล็อก KIND ที่คาดไว้")
r.write_text(t, encoding="utf-8")
print("route kinds patched:", "json|schema|extract" in r.read_text(encoding='utf-8'))
print("syntax:", subprocess.run(["bash", "-n", str(r)], capture_output=True, text=True).returncode == 0)
