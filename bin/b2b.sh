#!/usr/bin/env bash
# b2b.sh — L7 bot-to-bot (CODER <-> ADVISOR) พร้อมเพดานโทเคน/เงิน/เวลา
# usage: b2b.sh <order.md> [workdir]
# env: MAX_ROUNDS=2 MAX_CHARS=4000 WALL=300 COST_CAP=0.02 GEMINI_TIMEOUT=180 DSH_TIMEOUT=240
set -uo pipefail
ORDER="${1:?order file}"; WORKDIR="${2:-/tmp}"
[ -f "$ORDER" ] || { echo "order not found: $ORDER" >&2; exit 2; }
ORDER="$(cd "$(dirname "$ORDER")" && pwd)/$(basename "$ORDER")"
SLUG="$(basename "$ORDER" .md)"
MAX_ROUNDS="${MAX_ROUNDS:-2}"; MAX_CHARS="${MAX_CHARS:-4000}"
WALL="${WALL:-300}"; COST_CAP="${COST_CAP:-0.02}"
WORK="$(mktemp -d /tmp/b2b_${SLUG}.XXXXXX)"
LOG="/root/hermes_shared/logs/b2b_${SLUG}.$(date +%Y%m%d-%H%M%S).md"
mkdir -p "$(dirname "$LOG")"

ENVFILE=/root/.hermes/.env
[ -f "$ENVFILE" ] && { set -a; . "$ENVFILE"; set +a; }

START=$(date +%s)
COST=0; ROUND=0; STOP="max_rounds"; TOTAL_IN=0; TOTAL_OUT=0
# ราคาต่อ 1M token (peak): gemini 1.50/7.50 | deepseek-pro 1.32/3.96 | groq 0
cost_of() { # engine in out -> USD พิมพ์ออกมา
  awk -v e="$1" -v i="$2" -v o="$3" 'BEGIN{
    if (e=="gemini") printf "%.6f", (i*1.50+o*7.50)/1000000;
    else if (e=="dsh-pro") printf "%.6f", (i*1.32+o*3.96)/1000000;
    else printf "0";
  }'
}
cut_chars() { python3 -c 'import sys;d=sys.stdin.read();print(d[:int(sys.argv[1])])' "$MAX_CHARS"; }

{
echo "# L7 bot-to-bot transcript — $SLUG"
echo "- started: $(date -Iseconds) | order: $ORDER"
echo "- caps: rounds<=$MAX_ROUNDS, chars<=$MAX_CHARS, wall<=${WALL}s, cost<=\$$COST_CAP"
echo
} > "$LOG"

coder_call() { # $1=prompt file -> stdout + USAGE on stderr
  local pf="$1"
  GEMINI_USAGE=1 timeout "${GEMINI_TIMEOUT:-180}" python3 /root/hermes_shared/bin/gemini.py text "$(cat "$pf")" 2>&1
}
advisor_call() { # $1=prompt file
  local pf="$1"
  (
    set -a; . "$ENVFILE"; set +a
    timeout "${DSH_TIMEOUT:-240}" dsh --profile headless --patch /root/hermes_shared/dsh-pro.yml "$(cat "$pf")" 2>&1
  )
}

while [ "$ROUND" -lt "$MAX_ROUNDS" ]; do
  ROUND=$((ROUND+1))
  NOW=$(date +%s); [ $((NOW-START)) -gt "$WALL" ] && { STOP="wall_timeout"; break; }

  # --- CODER ---
  { echo "=== ORDER ==="; cat "$ORDER"; } > "$WORK/coder_prompt.md"
  if [ -f "$WORK/advisor_prev.md" ]; then
    { echo; echo "=== ADVISOR REVIEW (ข้อความดิบจาก ADVISOR รอบก่อน) ==="; cat "$WORK/advisor_prev.md";
      echo; echo "แก้เฉพาะจุดที่ ADVISOR ชี้ แล้วส่ง 'ผลงานฉบับเต็มตาม ORDER เดิม' อีกครั้ง"; } >> "$WORK/coder_prompt.md"
  fi
  CODER_RAW="$(coder_call "$WORK/coder_prompt.md")"
  CODER_ENGINE=gemini
  if printf '%s' "$CODER_RAW" | grep -qiE 'gemini error|Traceback \(most recent|USAGE in=0 out=0'; then
    # CODER ล่ม (Gemini 503/rate limit) -> failover ไป Groq แทนการส่ง traceback ให้ ADVISOR ตรวจ
    echo "" >> "$LOG"; echo "_(CODER fallback -> groq: gemini unavailable)_" >> "$LOG"
    CODER_RAW="$(timeout "${GROQ_TIMEOUT:-180}" bash /root/hermes_shared/bin/handoff.sh groq "$WORK/coder_prompt.md" /tmp 2>&1 | grep -v '^--- exit=')"
    CODER_ENGINE=groq-fallback
  fi
  CODER_MSG="$(printf '%s' "$CODER_RAW" | cut_chars)"
  printf '%s' "$CODER_MSG" > "$WORK/coder_$ROUND.md"
  IN=$(printf '%s' "$CODER_RAW" | grep -o 'USAGE in=[0-9]*' | head -1 | grep -o '[0-9]*'); IN=${IN:-0}
  OUT=$(printf '%s' "$CODER_RAW" | grep -o 'out=[0-9]*' | head -1 | grep -o '[0-9]*'); OUT=${OUT:-0}
  if [ "$IN" = "0" ]; then IN=$(python3 -c "print(int(len(open('$WORK/coder_prompt.md',encoding='utf-8').read())/3.5))"); fi
  if [ "$OUT" = "0" ]; then OUT=$(python3 -c "print(int(len(open('$WORK/coder_$ROUND.md',encoding='utf-8').read())/3.5))"); fi
  TOTAL_IN=$((TOTAL_IN+IN)); TOTAL_OUT=$((TOTAL_OUT+OUT))
  COST=$(python3 -c "print(round($COST + float('$(cost_of gemini $IN $OUT)'),6))")
  {
    echo "## ROUND $ROUND — CODER (${CODER_ENGINE:-gemini}) — tokens in=$IN out=$OUT, cost=\$$(cost_of gemini $IN $OUT)"
    echo '```'; printf '%s\n' "$CODER_MSG"; echo '```'; echo
  } >> "$LOG"
  if python3 -c "import sys;print('1' if $COST > $COST_CAP else '0')" | grep -q 1; then STOP="cost_cap"; break; fi

  # --- ADVISOR ---
  { echo "=== ORDER ==="; cat "$ORDER"; echo; echo "=== CODER OUTPUT (ข้อความดิบจาก CODER) ==="; cat "$WORK/coder_$ROUND.md";
    echo; echo "ตรวจงานข้างบน ตอบสั้น ๆ ตามรูปแบบ: บรรทัดแรก 'VERDICT: OK' ถ้าผ่าน หรือ 'VERDICT: CHANGES' ถ้าต้องแก้";
    echo "แล้วตามด้วย BLOCKING: / MAJOR: / MINOR: (bullet สั้น ๆ ไม่เกิน 10 บรรทัด) ห้ามอธิบายยาว"; } > "$WORK/advisor_prompt.md"
  ADV_RAW="$(advisor_call "$WORK/advisor_prompt.md")"
  ADV_MSG="$(printf '%s' "$ADV_RAW" | python3 -c 'import sys,re;t=sys.stdin.read();m=re.search(r"(?m)^\**\s*VERDICT:",t);print(t[m.start():] if m else t)' | cut_chars)"
  printf '%s' "$ADV_MSG" > "$WORK/advisor_$ROUND.md"; printf '%s' "$ADV_MSG" > "$WORK/advisor_prev.md"
  AIN=$(python3 -c "print(int(len(open('$WORK/advisor_prompt.md',encoding='utf-8').read())/3.5))")
  AOUT=$(python3 -c "print(int(len(open('$WORK/advisor_$ROUND.md',encoding='utf-8').read())/3.5))")
  TOTAL_IN=$((TOTAL_IN+AIN)); TOTAL_OUT=$((TOTAL_OUT+AOUT))
  COST=$(python3 -c "print(round($COST + float('$(cost_of dsh-pro $AIN $AOUT)'),6))")
  {
    echo "## ROUND $ROUND — ADVISOR (DeepSeek V4 Pro) — tokens in≈$AIN out≈$AOUT, cost=\$$(cost_of dsh-pro $AIN $AOUT)"
    echo '```'; printf '%s\n' "$ADV_MSG"; echo '```'; echo
  } >> "$LOG"
  if printf '%s' "$ADV_MSG" | python3 -c 'import sys,re;m=re.findall(r"(?m)^\**\s*VERDICT:\s*\**\s*(OK|CHANGES)",sys.stdin.read());sys.exit(0 if (m and m[-1]=="OK") else 1)'; then STOP="approved"; break; fi
  if python3 -c "print('1' if $COST > $COST_CAP else '0')" | grep -q 1; then STOP="cost_cap"; break; fi
done

{
echo "## สรุป"
echo "- rounds: $ROUND / $MAX_ROUNDS"
echo "- tokens: in=$TOTAL_IN out=$TOTAL_OUT"
echo "- cost ประมาณ: \$$COST (เพดาน \$$COST_CAP)"
echo "- เวลา: $(( $(date +%s) - START ))s (เพดาน ${WALL}s)"
echo "- หยุดเพราะ: $STOP"
echo "- ไฟล์ข้อความดิบ: $WORK"
} >> "$LOG"
echo "[b2b] rounds=$ROUND tokens_in=$TOTAL_IN tokens_out=$TOTAL_OUT cost≈\$$COST stop=$STOP"
echo "[b2b] transcript: $LOG"
[ "$STOP" = "approved" ] && exit 0 || exit 1
