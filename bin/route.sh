#!/usr/bin/env bash
# route.sh — เลือก engine + failover อัตโนมัติ
# usage: route.sh <order.md> [workdir]
#   header: engine: auto|gemini|dsh|dsh-pro|groq|openrouter    kind: code|bulk|deep|free
#   env: DRY_RUN=1, NO_FALLBACK=1
set -uo pipefail
ORDER="${1:?order file}"; WORKDIR="${2:-/workspace}"
[ -f "$ORDER" ] || { echo "order not found: $ORDER" >&2; exit 2; }
ORDER="$(cd "$(dirname "$ORDER")" && pwd)/$(basename "$ORDER")"
header() { grep -m1 -iE "^$1:" "$ORDER" | sed 's/^[^:]*:[[:space:]]*//' | tr -d '\r'; }
# --- FIRE LIST 15 พ.ย. 2026: engine ที่วัดแล้วไม่คุ้ม (rework ทั้งงาน/ว่าง/429/ช้ากว่า ~12 เท่า) ---
BLOCKED_ENGINES="${BLOCKED_ENGINES:-openrouter zai gem}"
is_blocked() { for b in $BLOCKED_ENGINES; do [ "$1" = "$b" ] && return 0; done; return 1; }
# --- dead list (bin/mark_dead.py): engine ที่วันนี้ 429/คีย์เสีย -> ข้ามทันที ---
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DEADF="$ROOT/growth/quota/dead.txt"; [ -f "$DEADF" ] || DEADF="/root/hermes_shared/growth/quota/dead.txt"
DEAD_ENGINES=""
[ -f "$DEADF" ] && DEAD_ENGINES="$(awk -F'|' 'NF{print $1}' "$DEADF" | tr '\n' ' ')"
is_dead() { for d in $DEAD_ENGINES; do [ "$1" = "$d" ] && return 0; done; return 1; }
ENGINE="$(header engine)"; KIND="$(header kind)"
ENGINE="$(echo "${ENGINE:-auto}" | tr 'A-Z' 'a-z')"; KIND="$(echo "${KIND:-code}" | tr 'A-Z' 'a-z')"

if [ "$ENGINE" = "auto" ] || [ -z "$ENGINE" ]; then
  case "$KIND" in
    json|schema|extract|data) ENGINE=groq ;;      # JSON 5/5 + เร็ว 0.8-2s (cf ได้ 0/5)
    # --- BORING (rename/format/summarize/boilerplate) -> ของฟรี ---
    code|impl|function|short|free|backup|cheap|rename|format|summarize|classify) ENGINE=groq ;;
    # --- HARD/BIG CODE (Kamin 16 พ.ย.): SQL / Rust / TS / งานโค้ดยาก -> samba (HEAD CODING) ---
    sql|postgres|mysql|rust|typescript|ts|golang|go|cpp|csharp|java|kotlin|swift|hardcode|bigcode|refactor|migrate)
                ENGINE=samba ;;
    # --- FRONTEND (Kamin 16 พ.ย.): gemini-4-hydrogen · ถ้า gemini ตาย/ไม่ตอบ -> deepseek-v4-pro อัตโนมัติ ---
    frontend|ui|css|html|react|vue|tailwind|landing|webui) ENGINE=gemini; FE=1 ;;
    # --- งานเขียน/ภาษาไทย (Kamin 16 พ.ย.): ไม่ใช้ samba -> ของฟรีร่าง + Agent Ka ตรวจ/เขียนทับ ---
    thai|copy|ad|writing-th|write-th|summary-th|post|content) ENGINE=groq ;;
    rules|rulemix|constraints) ENGINE=groq ;;     # groq 89.7% -> ถ้าตกไป dsh
    research|report|long|writing) ENGINE=gemini ;;
    deepresearch|deep-research) ENGINE=both ;;  # exa+parallel ฟรี: 18 แหล่ง vs 10 (วัด 16 พ.ย.) -> เนื้อหากว่าเท่าตัว
    deep|design|review|arch|audit) ENGINE=dsh-pro ;;
    bulk|batch|repeat) ENGINE=groq ;;   # dsh ปลดจาก worker หลัก 15 พ.ย. (ช้ากว่า ~12 เท่า)
    agent|tooluse|tool-use) ENGINE=samba ;;  # samba: agent 3 ขั้นผ่าน · แต่ loop ยาวไม่เสถียร (วัด 16 พ.ย.) -> งานเกิน 3 ขั้นให้ผมคุม loop เอง
    *) ENGINE=groq ;;
  esac
fi

# --- SCOPE GUARD (Kamin 16 พ.ย.): samba = โค้ดเท่านั้น ห้ามใช้กับงานเขียน/วิจัย/ค้นหา ---
if [ "$ENGINE" = "samba" ]; then
  case "$KIND" in
    thai|copy|ad|writing-th|write-th|summary-th|post|content|research|report|finding|search|writing)
      echo "[route] SCOPE: kind=$KIND ไม่ใช่โค้ด -> samba ใช้เฉพาะโค้ด เปลี่ยนเป็น groq"
      ENGINE="groq" ;;
  esac
fi
# --- ถ้าปิดตัวจ่ายเงิน ให้ remap engine ไปตัวฟรีก่อนตั้ง chain ---
if [ "${PAID_DISABLED:-0}" = "1" ]; then
  case "$ENGINE" in
    dsh|dsh-pro|deepseek*|samba) ENGINE="groq"; echo "[route] PAID_DISABLED -> engine เปลี่ยนเป็น groq" ;;
  esac
fi
# engine ที่ถูกปลด -> remap ไป groq ก่อนสร้าง chain
if is_blocked "$ENGINE"; then
  echo "[route] engine $ENGINE ถูกปลด (FIRE LIST) -> ใช้ groq"
  ENGINE="groq"
fi
# frontend: ถ้า gemini ติด dead list -> สลับไป deepseek-v4-pro ทันที (ไม่ใช้ groq)
if [ "${FE:-0}" = "1" ] && is_dead "gemini"; then
  echo "[route] FRONTEND: gemini ไม่ตอบ/ติด dead list -> ใช้ deepseek-v4-pro"
  ENGINE=dsh-pro
fi
# engine ที่ติด dead list วันนี้ (429/โควตาหมด/ปิดตามสั่ง) -> ใช้ groq แทน
if is_dead "$ENGINE"; then
  echo "[route] engine $ENGINE ติด dead list ($(grep -m1 "^$ENGINE|" "$DEADF" | cut -d'|' -f2-)) -> ใช้ groq"
  ENGINE="groq"
fi
# --- งานวิจัยเชิงลึก (16 พ.ย.: บท DEEP-RESEARCH ปลดแล้ว; ใช้ searcher MCP ในนาม RESEARCHER) ---
if [ "$KIND" = "deepresearch" ] || [ "$KIND" = "deep-research" ]; then
  DR="$(dirname "$0")/deep_research.py"; Q="$(header JOB)"; P1="${ENGINE:-both}"; [ "$P1" = "both" ] && P1="both"
  echo "[route] research+searcher provider=$P1 query=$Q"
  [ "${DRY_RUN:-0}" = "1" ] && { echo "[route] DRY_RUN -> deep_research.py --provider $P1"; exit 0; }
  if python3 "$DR" --provider "$P1" --query "$Q"; then echo "[route] success=$P1"; exit 0; fi
  echo "[route] $P1 failed -> exa_mcp" >&2
  python3 "$DR" --provider exa_mcp --query "$Q" && { echo "[route] success=exa_mcp"; exit 0; }
  python3 "$DR" --provider exa --query "$Q" && { echo "[route] success=exa"; exit 0; }
  echo "[route] deepresearch failed" >&2; exit 1
fi
# --- CODER<->SEARCHER (16 พ.ย.): kind codesearch -> coder_searcher.py (samba ถาม MCP เอง 3 รอบ) ---
if [ "$KIND" = "codesearch" ] || [ "$KIND" = "code+search" ] || [ "$KIND" = "cs" ]; then
  CS="$(dirname "$0")/coder_searcher.py"; echo "[route] codesearch -> coder_searcher.py (samba + exa/parallel MCP)"
  [ "${DRY_RUN:-0}" = "1" ] && { echo "[route] DRY_RUN -> coder_searcher.py --task-file $ORDER"; exit 0; }
  python3 "$CS" --task-file "$ORDER" --slug "$(basename "$ORDER" .md)" && exit 0
  echo "[route] codesearch failed -> handoff" >&2
fi

# --- ORDER STANDARD (Kamin 16 พ.ย.): ต้องมี HEADER + PROGRAM ---
if [ -f "$(dirname "$0")/check_order_std.py" ]; then
  if ! python3 "$(dirname "$0")/check_order_std.py" "$ORDER" >/tmp/order_std.$$ 2>&1; then
    echo "[route] WARN: ORDER ไม่ผ่านมาตรฐาน (HEADER+PROGRAM) — ดู /tmp/order_std.$$" >&2
    [ "${STRICT_ORDER:-0}" = "1" ] && { cat /tmp/order_std.$$ >&2; rm -f /tmp/order_std.$$; exit 9; }
  fi
  rm -f /tmp/order_std.$$
fi
HANDOFF="$(dirname "$0")/handoff.sh"
echo "[route] order=$(basename "$ORDER") kind=$KIND engine=$ENGINE workdir=$WORKDIR"
if [ "${DRY_RUN:-0}" = "1" ]; then echo "[route] DRY_RUN -> handoff.sh $ENGINE $ORDER $WORKDIR"; exit 0; fi

run() { echo "[route] -> $1"; "$HANDOFF" "$1" "$ORDER" "$WORKDIR"; }

# 1st choice + failover chain (ฟรีทั้งสามตัว: gemini, groq, openrouter)
case "$ENGINE" in
  gemini)     if [ "${FE:-0}" = "1" ]; then CHAIN="gemini dsh-pro"; else CHAIN="gemini groq zai cf openrouter"; fi ;;
  dsh-pro)    if [ "${FE:-0}" = "1" ]; then CHAIN="dsh-pro gemini"; else CHAIN="dsh-pro dsh"; fi ;;
  groq)       CHAIN="groq samba cer zai gem cf openrouter gemini" ;;
  samba)      CHAIN="samba groq cer cf gemini" ;;
  openrouter) CHAIN="openrouter groq cf gemini" ;;
  gem)        CHAIN="gem groq zai cer cf openrouter" ;;
  cer)        CHAIN="cer groq zai cf openrouter" ;;
  zai)        CHAIN="zai groq cf openrouter" ;;
  cf)         CHAIN="cf groq openrouter gemini" ;;
  dsh)        CHAIN="dsh dsh-pro" ;;
  dsh-pro)    CHAIN="dsh-pro dsh" ;;
  *)          CHAIN="$ENGINE" ;;
esac
# ตัด engine ที่ถูกปลดออกจาก chain ทุกกรณี
NEWCHAIN=""
for E in $CHAIN; do is_blocked "$E" || is_dead "$E" || NEWCHAIN="$NEWCHAIN $E"; done
CHAIN="${NEWCHAIN# }"
[ -z "$CHAIN" ] && CHAIN="$ENGINE"   # ถ้าตัดจนว่าง ให้ยิง primary ตรง ๆ
# samba = โค้ดเท่านั้น (Kamin 16 พ.ย.): ตัด samba ออกจาก chain ของงานที่ไม่ใช่โค้ด แม้จะเป็นตัวสำรอง
case "$KIND" in
  thai|copy|ad|writing-th|write-th|summary-th|post|content|research|report|finding|search|writing)
    CHAIN="$(echo "$CHAIN" | tr ' ' '\n' | grep -vx samba | tr '\n' ' ')"; CHAIN="${CHAIN% }" ;;
esac
[ "${NO_FALLBACK:-0}" = "1" ] && CHAIN="$ENGINE"
if [ "${PAID_DISABLED:-0}" = "1" ]; then CHAIN="$(echo "$CHAIN" | tr ' ' '\n' | grep -vE '^(dsh|dsh-pro|samba)$' | tr '\n' ' ')"; CHAIN="${CHAIN% }"; fi
# SHOW_CHAIN ต้องอยู่หลังตัวกรองทุกตัว ไม่งั้น dry-run รายงาน chain เก่าและซ่อนการเปลี่ยนแปลง
if [ "${SHOW_CHAIN:-0}" = "1" ]; then echo "[route] chain=${CHAIN:-$ENGINE}"; exit 0; fi

# --- quota-aware: ถ้า gemini ใกล้/หมดโควตา ให้ใช้ groq ก่อน ---
if ! python3 /root/hermes_shared/bin/quota_guard.py check gemini >/dev/null 2>&1; then
  case "$CHAIN" in
    gemini*) CHAIN="groq openrouter gemini"; echo "[route] gemini quota ไม่เหลือ -> ใช้ groq ก่อน" ;;
  esac
fi

for E in $CHAIN; do
  if run "$E"; then echo "[route] success=$E"; exit 0; fi
  echo "[route] $E failed -> next" >&2
done
echo "[route] all engines failed" >&2; exit 1
