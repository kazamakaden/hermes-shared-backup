#!/usr/bin/env bash
# gate.sh — ด่านตรวจก่อนส่งงาน: ตัวเลข/ภาษาเพี้ยน (check_output) + คำฟุ่มเฟือยไทย (check_style_th)
# ไม่แก้ check_output.py เพราะไฟล์นั้นถูก pin ใน host_exec manifest (แก้แล้ว bridge พังทันที)
# usage: bin/gate.sh "ข้อความ" --nums 3 --nums 67
#        bin/gate.sh --file research/x.md --nums 12
set -uo pipefail
SH="$(cd "$(dirname "$0")/.." && pwd)"
FILE=""; TEXT=()
args=("$@"); i=0
while [ $i -lt ${#args[@]} ]; do
  case "${args[$i]}" in
    --nums) i=$((i + 2)) ;;
    --file) FILE="${args[$((i + 1))]:-}"; i=$((i + 2)) ;;
    *) TEXT+=("${args[$i]}"); i=$((i + 1)) ;;
  esac
done
RC=0
python3 "$SH/bin/check_output.py" "$@" || RC=1
if [ -n "$FILE" ]; then
  python3 "$SH/bin/check_style_th.py" --file "$FILE" || RC=1
elif [ ${#TEXT[@]} -gt 0 ]; then
  python3 "$SH/bin/check_style_th.py" "${TEXT[@]}" || RC=1
fi
if [ $RC -eq 0 ]; then echo "GATE: PASS"; else echo "GATE: FAIL"; fi
exit $RC
