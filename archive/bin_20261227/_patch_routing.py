#!/usr/bin/env python3
"""_patch_routing.py — patch route.sh (kind short -> groq, quota-aware) + handoff.sh (นับโควตา)"""
import pathlib

base = pathlib.Path("/root/hermes_shared/bin")

# --- route.sh ---
p = base / "route.sh"
t = p.read_text(encoding="utf-8")
orig = t
t = t.replace("    free|backup|cheap)      ENGINE=groq ;;",
              "    free|backup|cheap|short) ENGINE=groq ;;")
block = (
    "# --- quota-aware: ถ้า gemini ใกล้/หมดโควตา ให้ใช้ groq ก่อน ---\n"
    "if ! python3 /root/hermes_shared/bin/quota_guard.py check gemini >/dev/null 2>&1; then\n"
    "  case \"$CHAIN\" in\n"
    "    gemini*) CHAIN=\"groq openrouter gemini\"; echo \"[route] gemini quota ไม่เหลือ -> ใช้ groq ก่อน\" ;;\n"
    "  esac\n"
    "fi\n\n"
)
if "quota-aware" not in t:
    t = t.replace('echo "[route] order=', block + 'echo "[route] order=', 1)
p.write_text(t, encoding="utf-8")
print("route.sh  changed:", t != orig, "| short:", "cheap|short)" in t, "| quota:", "quota-aware" in t)

# --- handoff.sh ---
h = base / "handoff.sh"
s = h.read_text(encoding="utf-8")
mark = "rc=${PIPESTATUS[0]}"
add = 'python3 /root/hermes_shared/bin/quota_guard.py add \"$ENGINE\" >/dev/null 2>&1 || true\n'
if "quota_guard.py add" not in s:
    s = s.replace(mark, add + mark, 1)
    h.write_text(s, encoding="utf-8")
print("handoff.sh changed:", "quota_guard.py add" in s)
