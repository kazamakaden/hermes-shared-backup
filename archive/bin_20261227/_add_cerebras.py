#!/usr/bin/env python3
"""_add_cerebras.py — ใส่คีย์ Cerebras + engine cer ใน handoff/quota/route"""
import pathlib, os

ENVF = pathlib.Path("/root/.hermes/.env")
KEY = os.environ.get("CEREBRAS_NEW_KEY", "").strip()

t = ENVF.read_text(encoding="utf-8")
if "CEREBRAS_API_KEY=" not in t and KEY:
    ENVF.write_text(t.rstrip() + f"\nCEREBRAS_API_KEY={KEY}\nCEREBRAS_MODEL=gpt-oss-120b\n", encoding="utf-8")
print("env:", [l.split("=")[0] for l in ENVF.read_text(encoding='utf-8').splitlines() if l.startswith("CEREBRAS")], "| value hidden")

h = pathlib.Path("/root/hermes_shared/bin/handoff.sh")
s = h.read_text(encoding="utf-8")
if "  cer)" not in s:
    branch = '''  cer)
    # Cerebras Inference (OpenAI-compatible)
    [ -n "${CEREBRAS_API_KEY:-}" ] || { echo "CEREBRAS_API_KEY missing" >&2; exit 4; }
    cd "$WORKDIR" || exit 2
    timeout "${CEREBRAS_TIMEOUT:-180}" python3 /root/hermes_shared/bin/cerebras_engine.py "$ORDER" 2>&1 | tee "$LOG"
    ;;
'''
    s = s.replace("  zai)", branch + "  zai)", 1)
    h.write_text(s, encoding="utf-8")
print("handoff cer:", "  cer)" in h.read_text(encoding="utf-8"))

q = pathlib.Path("/root/hermes_shared/bin/quota_guard.py")
qt = q.read_text(encoding="utf-8")
if '"cer"' not in qt:
    qt = qt.replace('"zai": int(os.environ.get("ZAI_DAILY_LIMIT", "300")),',
                    '"zai": int(os.environ.get("ZAI_DAILY_LIMIT", "300")),\n          "cer": int(os.environ.get("CEREBRAS_DAILY_LIMIT", "200")),')
    q.write_text(qt, encoding="utf-8")
print("quota cer:", '"cer"' in q.read_text(encoding='utf-8'))

r = pathlib.Path("/root/hermes_shared/bin/route.sh")
rt = r.read_text(encoding="utf-8")
rt = rt.replace('CHAIN="groq zai cf openrouter gemini"', 'CHAIN="groq cer zai cf openrouter gemini"')
if '  cer)' not in rt:
    rt = rt.replace('  zai)        CHAIN="zai groq cf openrouter" ;;', '  cer)        CHAIN="cer groq zai cf openrouter" ;;\n  zai)        CHAIN="zai groq cf openrouter" ;;')
r.write_text(rt, encoding="utf-8")
print("route cer:", "cer)" in r.read_text(encoding='utf-8'))
