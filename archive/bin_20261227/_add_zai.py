#!/usr/bin/env python3
"""_add_zai.py — ใส่คีย์ Z.ai (ไม่พิมพ์ค่า) + เพิ่ม engine zai ใน handoff/quota/route"""
import pathlib, re, os

ENVF = pathlib.Path("/root/.hermes/.env")
KEY = os.environ.get("ZAI_NEW_KEY", "").strip()

# 1) .env: append-if-missing (ไม่ rewrite)
t = ENVF.read_text(encoding="utf-8")
if "ZAI_API_KEY=" not in t and KEY:
    ENVF.write_text(t.rstrip() + f"\nZAI_API_KEY={KEY}\nZAI_MODEL=glm-4.7-flash\n", encoding="utf-8")
cur = [l.split("=")[0] for l in ENVF.read_text(encoding="utf-8").splitlines() if l.startswith("ZAI_")]
print("env keys:", cur, "| value hidden:", "***")

# 2) handoff.sh: สาขา zai
h = pathlib.Path("/root/hermes_shared/bin/handoff.sh")
s = h.read_text(encoding="utf-8")
if "  zai)" not in s:
    branch = '''  zai)
    # Z.ai GLM-4.7-Flash — ฟรี ไม่ต้องบัตร (15 req/min)
    [ -n "${ZAI_API_KEY:-}" ] || { echo "ZAI_API_KEY missing" >&2; exit 4; }
    cd "$WORKDIR" || exit 2
    timeout "${ZAI_TIMEOUT:-180}" python3 /root/hermes_shared/bin/zai_engine.py "$ORDER" 2>&1 | tee "$LOG"
    ;;
'''
    s = s.replace("  cf)", branch + "  cf)", 1)
    h.write_text(s, encoding="utf-8")
print("handoff zai:", "  zai)" in h.read_text(encoding="utf-8"))

# 3) quota_guard: เพดาน zai (15 req/min → ตั้ง 300/วัน)
q = pathlib.Path("/root/hermes_shared/bin/quota_guard.py")
qt = q.read_text(encoding="utf-8")
if '"zai"' not in qt:
    qt = qt.replace('"cf": int(os.environ.get("CF_DAILY_LIMIT", "200")),',
                    '"cf": int(os.environ.get("CF_DAILY_LIMIT", "200")),\n          "zai": int(os.environ.get("ZAI_DAILY_LIMIT", "300")),')
    q.write_text(qt, encoding="utf-8")
print("quota zai:", '"zai"' in q.read_text(encoding="utf-8"))

# 4) route.sh: ใส่ zai ในเชนฟรี
r = pathlib.Path("/root/hermes_shared/bin/route.sh")
rt = r.read_text(encoding="utf-8")
rt = rt.replace('CHAIN="gemini groq cf openrouter"', 'CHAIN="gemini groq zai cf openrouter"')
rt = rt.replace('CHAIN="groq cf openrouter gemini"', 'CHAIN="groq zai cf openrouter gemini"')
if '  zai)' not in rt:
    rt = rt.replace('  cf)         CHAIN="cf groq openrouter gemini" ;;', '  zai)        CHAIN="zai groq cf openrouter" ;;\n  cf)         CHAIN="cf groq openrouter gemini" ;;')
r.write_text(rt, encoding="utf-8")
print("route zai:", "zai)" in r.read_text(encoding="utf-8"))
