#!/usr/bin/env python3
"""_add_gem.py — เพิ่ม engine gem (Gemma 4 31B free ผ่าน OpenRouter) + เปิดให้ agentic test กรอง engine ได้"""
import pathlib, re

# 1) handoff.sh
h = pathlib.Path("/root/hermes_shared/bin/handoff.sh")
s = h.read_text(encoding="utf-8")
if "  gem)" not in s:
    branch = '''  gem)
    # Gemma 4 31B (free) ผ่าน OpenRouter
    [ -n "${OPENROUTER_API_KEY:-}" ] || { echo "OPENROUTER_API_KEY missing" >&2; exit 4; }
    cd "$WORKDIR" || exit 2
    timeout "${GEM_TIMEOUT:-180}" python3 /root/hermes_shared/bin/gem_engine.py "$ORDER" 2>&1 | tee "$LOG"
    ;;
'''
    s = s.replace("  cer)", branch + "  cer)", 1)
    h.write_text(s, encoding="utf-8")
print("handoff gem:", "  gem)" in h.read_text(encoding='utf-8'))

# 2) quota
q = pathlib.Path("/root/hermes_shared/bin/quota_guard.py")
qt = q.read_text(encoding="utf-8")
if '"gem"' not in qt:
    qt = qt.replace('"cer": int(os.environ.get("CEREBRAS_DAILY_LIMIT", "200")),',
                    '"cer": int(os.environ.get("CEREBRAS_DAILY_LIMIT", "200")),\n          "gem": int(os.environ.get("GEM_DAILY_LIMIT", "45")),')
    q.write_text(qt, encoding="utf-8")
print("quota gem:", '"gem"' in q.read_text(encoding='utf-8'))

# 3) route chain
r = pathlib.Path("/root/hermes_shared/bin/route.sh")
rt = r.read_text(encoding="utf-8")
rt = rt.replace('CHAIN="groq cer zai cf openrouter gemini"', 'CHAIN="groq cer zai gem cf openrouter gemini"')
if '  gem)' not in rt:
    rt = rt.replace('  cer)        CHAIN="cer groq zai cf openrouter" ;;', '  gem)        CHAIN="gem groq zai cer cf openrouter" ;;\n  cer)        CHAIN="cer groq zai cf openrouter" ;;')
r.write_text(rt, encoding="utf-8")
print("route gem:", "gem)" in r.read_text(encoding='utf-8'))

# 4) agentic_long: เพิ่ม gem ใน CFG + กรอง engine จาก argv
a = pathlib.Path("/root/hermes_shared/bin/agentic_long.py")
at = a.read_text(encoding="utf-8")
if '"gem":' not in at:
    at = at.replace(' "zai":  ("https://api.z.ai/api/paas/v4/chat/completions", env("ZAI_API_KEY"), env("ZAI_MODEL", "glm-4.5-flash")),',
                     ' "zai":  ("https://api.z.ai/api/paas/v4/chat/completions", env("ZAI_API_KEY"), env("ZAI_MODEL", "glm-4.5-flash")),\n "gem":  ("https://openrouter.ai/api/v1/chat/completions", env("OPENROUTER_API_KEY"), env("GEMMA_MODEL", "google/gemma-4-31b-it:free")),')
if "sys.argv[1:]" not in at:
    at = at.replace("rows = []\nt0 = time.time()\nfor engine, (url, key, model) in CFG.items():",
                    'import sys\nrows = []\nt0 = time.time()\n_pick = [a for a in sys.argv[1:] if a in CFG] or list(CFG)\nfor engine in _pick:\n    url, key, model = CFG[engine]')
    a.write_text(at, encoding="utf-8")
import ast; ast.parse(at)
print("agentic gem:", '"gem":' in at, "| filter:", "sys.argv[1:]" in at)
