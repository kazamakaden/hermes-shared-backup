#!/usr/bin/env bash
# gate.sh — ด่านตรวจก่อนส่งงาน: ตัวเลข/ภาษาเพี้ยน (check_output) + คำฟุ่มเฟือยไทย (check_style_th)
# ไม่แก้ check_output.py เพราะไฟล์นั้นถูก pin ใน host_exec manifest (แก้แล้ว bridge พังทันที)
# ทุกครั้งที่เรียกจะบันทึกลง growth/style_gate.jsonl เพื่อวัดภายหลังว่าด่านนี้มีประโยชน์จริงไหม
# usage: bin/gate.sh "ข้อความ" --nums 3 --nums 67
#        bin/gate.sh --file research/x.md --nums 12
set -uo pipefail
SH="$(cd "$(dirname "$0")/.." && pwd)"
FILE=""; TEXT=(); args=("$@"); i=0
while [ $i -lt ${#args[@]} ]; do
  case "${args[$i]}" in
    --nums) i=$((i + 2)) ;;
    --file) FILE="${args[$((i + 1))]:-}"; i=$((i + 2)) ;;
    *) TEXT+=("${args[$i]}"); i=$((i + 1)) ;;
  esac
done
RC=0
case "$FILE" in
  *.html|*.htm|*.css|*.js|*.ts|*.tsx|*.py|*.sh) : ;;      # ไฟล์โค้ด: ไม่ตรวจตัวเลข/คำพูด
  *) python3 "$SH/bin/check_output.py" "$@" || RC=1 ;;
esac
SRC="${FILE:-text}"; SRC="${SRC#"$SH"/}"
python3 "$SH/bin/check_style_th.py" ${FILE:+--file "$FILE"} ${TEXT[@]+"${TEXT[@]}"} > /tmp/_style.out 2>&1 || RC=1
cat /tmp/_style.out
[ -n "$FILE" ] && case "$FILE" in *.html|*.htm) python3 "$SH/bin/check_frontend.py" "$FILE" || RC=1 ;; esac
SFAIL=$(grep -c '^  บรรทัด' /tmp/_style.out || true)
printf '{"ts":"%s","rc":%d,"style":%d,"src":"%s"}\n' "$(date -Iseconds)" "$RC" "${SFAIL:-0}" "$SRC" \
  >> "$SH/growth/style_gate.jsonl"
if [ $RC -eq 0 ]; then echo "GATE: PASS"; else echo "GATE: FAIL"; fi
exit $RC
