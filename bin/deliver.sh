#!/usr/bin/env bash
# deliver.sh — ทางเดียวที่จะ "ส่งงาน" ได้: ต้องผ่าน gate ก่อน แล้วบันทึก trace ให้อัตโนมัติ
# usage: bash bin/deliver.sh <artifact.md> [--nums-file allowed.txt] [--order orders/x.md]
set -uo pipefail
ART="${1:?artifact file}"; shift || true
NUMS=""; ORDER=""
while [ $# -gt 0 ]; do
  case "$1" in
    --nums-file) NUMS="$2"; shift 2 ;;
    --order) ORDER="$2"; shift 2 ;;
    *) shift ;;
  esac
done
[ -f "$ART" ] || { echo "FAIL: not found $ART" >&2; exit 2; }
BASE="${TEAM_BASE:-/shared}"
[ -d "$BASE/bin" ] || BASE=/root/hermes_shared

echo "[deliver] ตรวจ gate: $ART"
if [ -n "$NUMS" ]; then
  python3 "$BASE/bin/critic_run.py" "$ART" --nums-file "$NUMS" | grep -E '"verdict"|FAIL:'
  RC=${PIPESTATUS[0]}
else
  python3 "$BASE/bin/critic_run.py" "$ART" | grep -E '"verdict"|FAIL:'
  RC=${PIPESTATUS[0]}
fi

if [ "${RC:-1}" -ne 0 ]; then
  echo "[deliver] HOLD — ยังไม่ผ่าน gate ห้ามส่ง"
  python3 "$BASE/bin/trace.py" add --order "deliver-$(basename "$ART" .md)" --seat CRITIC --engine none \
    --tool deliver.sh --ms 0 --chars "$(wc -c < "$ART")" --gate FAIL --note "gate ปฏิเสธ" >/dev/null 2>&1
  exit 1
fi

# ORDER gate ถ้าระบุ
if [ -n "$ORDER" ]; then
  python3 "$BASE/bin/preflight.py" "$ORDER" >/dev/null 2>&1 || { echo "[deliver] HOLD — ORDER ไม่ผ่าน preflight"; exit 1; }
fi

python3 "$BASE/bin/trace.py" add --order "deliver-$(basename "$ART" .md)" --seat WRITER --engine none \
  --tool deliver.sh --ms 0 --chars "$(wc -c < "$ART")" --gate PASS --note "ส่งงานผ่าน gate" >/dev/null 2>&1
echo "[deliver] SEND OK — บันทึก trace แล้ว"
echo "$ART"
