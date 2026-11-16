#!/usr/bin/env bash
# handoff.sh — ส่ง order file ให้ Gemini CLI หรือ dsh แล้วเก็บ log
# usage: ./handoff.sh gemini orders/task.md [workdir]
#        ./handoff.sh dsh    orders/task.md [workdir]
set -uo pipefail
ENGINE="${1:?engine: gemini|dsh}"
# --- FIRE LIST 15 พ.ย. 2026: ปลด engine ที่วัดแล้วไม่คุ้ม (บังคับที่ตัว executor ด้วย) ---
BLOCKED_ENGINES="${BLOCKED_ENGINES:-openrouter zai gem}"
for b in $BLOCKED_ENGINES; do
  if [ "$ENGINE" = "$b" ]; then
    echo "[handoff] BLOCKED: $ENGINE ถูกปลดตาม FIRE LIST (15 พ.ย.) -> ใช้ groq แทน" >&2
    exit 8
  fi
done
# --- kill-switch: ห้ามใช้ engine ที่จ่ายเงิน (Kamin: free only) ---
if [ "${PAID_DISABLED:-0}" = "1" ]; then
  case "$ENGINE" in
    dsh|dsh-pro|deepseek*|samba)
      echo "[handoff] BLOCKED: $ENGINE เป็น engine จ่ายเงิน (PAID_DISABLED=1) -> ใช้ตัวฟรี" >&2
      exit 7 ;;
  esac
fi
ORDER="${2:?order file}"
WORKDIR="${3:-/workspace}"; STAMP="$(date +%Y%m%d-%H%M%S)"
SLUG="$(basename "$ORDER" .md)"
LOG="/root/hermes_shared/logs/${SLUG}.${ENGINE}.${STAMP}.log"
[ -f "$ORDER" ] || { echo "order not found: $ORDER" >&2; exit 2; }
ORDER="$(cd "$(dirname "$ORDER")" && pwd)/$(basename "$ORDER")"   # absolute: กันพังหลัง cd
mkdir -p "$(dirname "$LOG")"

# โหลดคีย์จาก .env ของ Hermes (dsh ต้องการ DEEPSEEK_API_KEY, gemini ต้องการ GEMINI_API_KEY ถ้าใช้คีย์)
ENVFILE="${HERMES_ENV:-/root/.hermes/.env}"
if [ -f "$ENVFILE" ]; then set -a; . "$ENVFILE"; set +a; fi

case "$ENGINE" in
  gemini)
    # ใช้ REST wrapper (curl) แทน gemini CLI: CLI streaming เจอ 503/ค้างบน VPS นี้
    [ -n "${GEMINI_API_KEY:-}" ] || { echo "GEMINI_API_KEY missing (ใส่ใน $ENVFILE)" >&2; exit 4; }
    cd "$WORKDIR" || exit 2
    timeout "${GEMINI_TIMEOUT:-300}" python3 /root/hermes_shared/bin/gemini.py text "$(cat "$ORDER")" 2>&1 | tee "$LOG"
    ;;
  groq)
    # Groq free tier (OpenAI-compatible). ต้องมี GROQ_API_KEY ใน .env
    [ -n "${GROQ_API_KEY:-}" ] || { echo "GROQ_API_KEY missing (ฟรีที่ console.groq.com)" >&2; exit 4; }
    cd "$WORKDIR" || exit 2
    MODEL="${GROQ_MODEL:-llama-3.3-70b-versatile}"
    BODY=$(python3 -c 'import json,sys; print(json.dumps({"model":sys.argv[1],"messages":[{"role":"user","content":sys.argv[2]}]}))' "$MODEL" "$(cat "$ORDER")")
    timeout "${GROQ_TIMEOUT:-180}" curl -sS --max-time 170 https://api.groq.com/openai/v1/chat/completions \
      -H "Authorization: Bearer $GROQ_API_KEY" -H "Content-Type: application/json" -d "$BODY" \
      | python3 -c 'import json,sys; d=json.load(sys.stdin); print(d["choices"][0]["message"]["content"] if "choices" in d else d)' | tee "$LOG"
    ;;
  openrouter)
    # OpenRouter: บังคับโมเดลระบุชัด + retry เมื่อ content ว่าง (reasoning กิน token)
    [ -n "${OPENROUTER_API_KEY:-}" ] || { echo "OPENROUTER_API_KEY missing" >&2; exit 4; }
    cd "$WORKDIR" || exit 2
    PRIMARY="${OPENROUTER_MODEL:-google/gemma-4-31b-it:free}"
    FALLBACK="${OPENROUTER_FALLBACK:-cohere/north-mini-code:free}"
    ASK="$(cat "$ORDER")"
    ASKLEN=${#ASK}
    MAXLEN="${OPENROUTER_MAX_CHARS:-1500}"
    if [ "$ASKLEN" -gt "$MAXLEN" ]; then
      echo "openrouter: prompt ${ASKLEN} > ${MAXLEN} ตัวอักษร -> ข้าม (free tier ไม่จบงานยาว)" >&2
      exit 6
    fi
    python3 - "$PRIMARY" "$FALLBACK" "$ASK" "$LOG" <<'PYOR'
import json, os, subprocess, sys
primary, fallback, ask, log = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
key = os.environ["OPENROUTER_API_KEY"]
def call(model, maxtok):
    body = {"model": model, "messages": [{"role": "user", "content": ask}],
            "max_tokens": maxtok, "temperature": 0,
            "reasoning": {"exclude": True}}   # กัน reasoning กินโควตา/ทำ content ว่าง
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
for model, maxtok in [(primary, 4000)] + [(m.strip(), 5000) for m in fallback.split(",") if m.strip()]:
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
  gem)
    # Gemma 4 31B (free) ผ่าน OpenRouter
    [ -n "${OPENROUTER_API_KEY:-}" ] || { echo "OPENROUTER_API_KEY missing" >&2; exit 4; }
    cd "$WORKDIR" || exit 2
    timeout "${GEM_TIMEOUT:-180}" python3 /root/hermes_shared/bin/gem_engine.py "$ORDER" 2>&1 | tee "$LOG"
    ;;
  cer)
    # Cerebras Inference (OpenAI-compatible)
    [ -n "${CEREBRAS_API_KEY:-}" ] || { echo "CEREBRAS_API_KEY missing" >&2; exit 4; }
    cd "$WORKDIR" || exit 2
    timeout "${CEREBRAS_TIMEOUT:-180}" python3 /root/hermes_shared/bin/cerebras_engine.py "$ORDER" 2>&1 | tee "$LOG"
    ;;
  zai)
    # Z.ai GLM-4.7-Flash — ฟรี ไม่ต้องบัตร (15 req/min)
    [ -n "${ZAI_API_KEY:-}" ] || { echo "ZAI_API_KEY missing" >&2; exit 4; }
    cd "$WORKDIR" || exit 2
    timeout "${ZAI_TIMEOUT:-180}" python3 /root/hermes_shared/bin/zai_engine.py "$ORDER" 2>&1 | tee "$LOG"
    ;;
  cf)
    # Cloudflare Workers AI — ฟรี 10,000 neurons/วัน (engine ที่ 6)
    [ -n "${CF_ACCOUNT_ID:-}" ] && [ -n "${CF_API_TOKEN:-}" ] || { echo "CF creds missing" >&2; exit 4; }
    cd "$WORKDIR" || exit 2
    timeout "${CF_TIMEOUT:-180}" python3 /root/hermes_shared/bin/cf_engine.py "$ORDER" 2>&1 | tee "$LOG"
    ;;
  samba)
    # SambaNova Cloud (จ่ายเงิน) — probe 16 พ.ย. 2026: matrix 22/22 · agent 3 ขั้น PASS · 0.7-1.9s/งาน
    if [ -z "${SAMBANOVA_API_KEY:-}" ] && [ ! -f "$(dirname "$0")/../kb/samba.key" ] && [ ! -f /root/hermes_shared/kb/samba.key ]; then
      echo "SAMBANOVA_API_KEY missing (วางที่ /root/hermes_shared/kb/samba.key)" >&2; exit 4
    fi
    cd "$WORKDIR" || exit 2
    timeout "${SAMBA_TIMEOUT:-240}" python3 "$(dirname "$0")/samba_engine.py" "$ORDER" 2>&1 | tee "$LOG"
    ;;
  dsh|dsh-pro)
    command -v dsh >/dev/null || { echo "dsh not found" >&2; exit 3; }
    [ -n "${DEEPSEEK_API_KEY:-}" ] || { echo "DEEPSEEK_API_KEY missing (ใส่ใน $ENVFILE)" >&2; exit 4; }
    cd "$WORKDIR" || exit 2
    PATCH_ARGS=()
    [ "$ENGINE" = "dsh-pro" ] && PATCH_ARGS=(--patch /root/hermes_shared/dsh-pro.yml)
    timeout "${DSH_TIMEOUT:-600}" dsh --profile headless "${PATCH_ARGS[@]}" "$(cat "$ORDER")" 2>&1 | tee "$LOG"
    ;;
  *) echo "unknown engine: $ENGINE" >&2; exit 2 ;;
esac
python3 /root/hermes_shared/bin/quota_guard.py add "$ENGINE" >/dev/null 2>&1 || true
rc=${PIPESTATUS[0]}
echo "--- exit=$rc log=$LOG"
[ "$rc" = "53" ] && echo "NOTE: exit 53 = ชนเพดาน turn -> แตก task ให้เล็กลง"
exit "$rc"
