#!/usr/bin/env python3
"""_fix_openrouter.py — แก้เหตุ "openrouter ตอบว่าง" ใน handoff.sh + hard_test.py
สาเหตุจริง (วัดแล้ว): openrouter/free สุ่มไปลง reasoning model → token ถูกใช้กับการคิดจน content ว่าง
แก้: 1) ใช้โมเดลระบุชัดที่ไม่ใช่ reasoning  2) เพิ่ม max_tokens  3) ถ้า content ว่าง → retry โมเดลสำรอง
"""
import pathlib, re

# ---------- 1) .env: ตั้งโมเดลระบุชัด + fallback ----------
envf = pathlib.Path("/root/.hermes/.env")
t = envf.read_text(encoding="utf-8")
if "OPENROUTER_MODEL=google/gemma-4-31b-it:free" not in t:
    t = t.rstrip() + "\nOPENROUTER_MODEL=google/gemma-4-31b-it:free\nOPENROUTER_FALLBACK=cohere/north-mini-code:free,nvidia/nemotron-3.5-lightning:free\n"
    envf.write_text(t, encoding="utf-8")
print("env ok:", "OPENROUTER_FALLBACK" in envf.read_text(encoding="utf-8"))

# ---------- 2) handoff.sh: openrouter branch ใหม่ ----------
h = pathlib.Path("/root/hermes_shared/bin/handoff.sh")
s = h.read_text(encoding="utf-8")
start = s.index("  openrouter)")
end = s.index("  dsh|dsh-pro)")
new = '''  openrouter)
    # OpenRouter: บังคับโมเดลระบุชัด + retry เมื่อ content ว่าง (reasoning กิน token)
    [ -n "${OPENROUTER_API_KEY:-}" ] || { echo "OPENROUTER_API_KEY missing" >&2; exit 4; }
    cd "$WORKDIR" || exit 2
    PRIMARY="${OPENROUTER_MODEL:-google/gemma-4-31b-it:free}"
    FALLBACK="${OPENROUTER_FALLBACK:-cohere/north-mini-code:free}"
    ASK="$(cat "$ORDER")"
    python3 - "$PRIMARY" "$FALLBACK" "$ASK" "$LOG" <<'PYOR'
import json, os, subprocess, sys
primary, fallback, ask, log = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
key = os.environ["OPENROUTER_API_KEY"]
def call(model, maxtok):
    body = {"model": model, "messages": [{"role": "user", "content": ask}], "max_tokens": maxtok, "temperature": 0}
    open("/tmp/or_body.json", "w").write(json.dumps(body))
    r = subprocess.run(["curl", "-sS", "--max-time", "150",
        "https://openrouter.ai/api/v1/chat/completions",
        "-H", "Authorization: Bearer " + key, "-H", "Content-Type: application/json",
        "-d", "@/tmp/or_body.json"], capture_output=True, text=True)
    try:
        d = json.loads(r.stdout)
    except Exception:
        return "", "bad-json"
    if "choices" not in d:
        return "", d.get("error", {}).get("message", "no-choices")[:120]
    ch = d["choices"][0]
    return (ch.get("message", {}).get("content") or ""), ch.get("finish_reason", "?")
for model, maxtok in [(primary, 3000)] + [(m.strip(), 4000) for m in fallback.split(",") if m.strip()]:
    txt, why = call(model, maxtok)
    if txt.strip():
        open(log, "w").write(txt)
        print(txt)
        print(f"--- model={model} finish={why}", file=sys.stderr)
        sys.exit(0)
    print(f"openrouter empty from {model} ({why}) -> next", file=sys.stderr)
print("openrouter: ทุกโมเดลคืนข้อความว่าง", file=sys.stderr)
sys.exit(5)
PYOR
    ;;
'''
s = s[:start] + new + s[end:]
h.write_text(s, encoding="utf-8")
print("handoff.sh openrouter branch replaced:", "OPENROUTER_FALLBACK" in s)

# ---------- 3) hard_test.py: openrouter ใช้ 5000 token ----------
p = pathlib.Path("/root/hermes_shared/bin/hard_test.py")
t = p.read_text(encoding="utf-8")
t = t.replace('env("OPENROUTER_MODEL", "openrouter/free"), prompt)',
              'env("OPENROUTER_MODEL", "google/gemma-4-31b-it:free"), prompt, maxtok=5000)')
p.write_text(t, encoding="utf-8")
print("hard_test patched:", "maxtok=5000" in t)
