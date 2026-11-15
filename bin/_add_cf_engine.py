#!/usr/bin/env python3
"""_add_cf_engine.py — เพิ่ม engine cf (Cloudflare Workers AI) ใน handoff.sh + quota + route chain"""
import pathlib, re

# 1) handoff.sh: เพิ่มสาขา cf ก่อน dsh|dsh-pro
h = pathlib.Path("/root/hermes_shared/bin/handoff.sh")
s = h.read_text(encoding="utf-8")
if "  cf)" not in s:
    branch = '''  cf)
    # Cloudflare Workers AI — ฟรี 10,000 neurons/วัน (engine ที่ 6)
    [ -n "${CF_ACCOUNT_ID:-}" ] && [ -n "${CF_API_TOKEN:-}" ] || { echo "CF creds missing" >&2; exit 4; }
    cd "$WORKDIR" || exit 2
    timeout "${CF_TIMEOUT:-180}" python3 /root/hermes_shared/bin/cf_engine.py "$ORDER" 2>&1 | tee "$LOG"
    ;;
'''
    s = s.replace("  dsh|dsh-pro)", branch + "  dsh|dsh-pro)", 1)
    h.write_text(s, encoding="utf-8")
print("handoff has cf:", "  cf)" in h.read_text(encoding="utf-8"))

# 2) quota_guard: เพดาน cf (นับเป็นคำขอ/วัน)
q = pathlib.Path("/root/hermes_shared/bin/quota_guard.py")
t = q.read_text(encoding="utf-8")
if '"cf"' not in t:
    t = t.replace('"openrouter": int(os.environ.get("OPENROUTER_DAILY_LIMIT", "200")),',
                  '"openrouter": int(os.environ.get("OPENROUTER_DAILY_LIMIT", "200")),\n          "cf": int(os.environ.get("CF_DAILY_LIMIT", "200")),')
    q.write_text(t, encoding="utf-8")
print("quota has cf:", '"cf"' in q.read_text(encoding="utf-8"))

# 3) route.sh: ใส่ cf ในเชนฟรี
r = pathlib.Path("/root/hermes_shared/bin/route.sh")
s = r.read_text(encoding="utf-8")
s = s.replace('  gemini)     CHAIN="gemini groq openrouter" ;;', '  gemini)     CHAIN="gemini groq cf openrouter" ;;')
s = s.replace('  groq)       CHAIN="groq openrouter gemini" ;;', '  groq)       CHAIN="groq cf openrouter gemini" ;;')
s = s.replace('  openrouter) CHAIN="openrouter groq gemini" ;;', '  openrouter) CHAIN="openrouter groq cf gemini" ;;')
if '  cf)         CHAIN=' not in s:
    s = s.replace('  dsh)        CHAIN="dsh dsh-pro" ;;', '  cf)         CHAIN="cf groq openrouter gemini" ;;\n  dsh)        CHAIN="dsh dsh-pro" ;;')
r.write_text(s, encoding="utf-8")
print("route has cf:", "cf)" in r.read_text(encoding="utf-8"))
