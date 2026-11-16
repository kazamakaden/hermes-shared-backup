#!/usr/bin/env bash
# team_parallel.sh — รันงานวิจัยหลายหัวข้อแบบจำกัดคิว (กัน gemini/groq ชน rate limit)
# usage: bin/team_parallel.sh <topics.txt> [max=2]
# topics.txt: บรรทัดละ "slug|คำถาม" (บรรทัดว่าง/ขึ้นต้น # ถูกข้าม)
# หลักฐาน 17 พ.ย.: รัน 5 งานพร้อมกันแบบไม่จำกัดคิว -> 3/5 ล้ม (groq TPM + gemini ถูก skip)
set -uo pipefail
TOPICS="${1:?usage: team_parallel.sh <topics.txt> [max=2]}"
MAX="${2:-2}"
DIR="$(cd "$(dirname "$0")/.." && pwd)"
mkdir -p "$DIR/logs"
TMPQ=$(mktemp)
grep -v '^\s*#' "$TOPICS" | grep '|' > "$TMPQ"
N=$(wc -l < "$TMPQ")
echo "[team_parallel] งาน $N ชิ้น · คิวสูงสุด $MAX พร้อมกัน"
start=$(date +%s)
# xargs -P = จำนวน worker พร้อมกัน · แต่ละงานแยก slug/log ของตัวเอง
xargs -a "$TMPQ" -d '\n' -P "$MAX" -I{} bash -c '
  slug="${1%%|*}"; q="${1#*|}"
  echo "[start] $slug"
  cd "'"$DIR"'"
  timeout 600 python3 bin/deep_team.py --q "$q" --provider both --slug "$slug" \
    > "logs/$slug.log" 2>&1
  rc=$?
  verdict=$(grep -o "critic=[A-Z]*" "logs/$slug.log" | tail -1)
  echo "[done ] $slug rc=$rc ${verdict:-no-critic}"
' _ {}
dur=$(( $(date +%s) - start ))
echo "[team_parallel] เสร็จใน ${dur}s"
# สรุปเฉพาะงานของรอบนี้ (เดิม grep ทั้ง logs/ ทำให้หยิบ FAIL ของรอบเก่ามาสรุปผิด)
echo "[team_parallel] สรุป:"
while IFS='|' read -r slug _q; do
  [ -z "$slug" ] && continue
  eng=$(grep -o "engine=[A-Za-z0-9_-]*" "$DIR/logs/$slug.log" 2>/dev/null | tail -1)
  verdict=$(grep -o "critic=[A-Z]*" "$DIR/logs/$slug.log" 2>/dev/null | tail -1)
  gaps=$(grep -c "ไม่ผ่าน" "$DIR/logs/$slug.log" 2>/dev/null)
  echo "  $slug  ${eng:-engine=?}  ${verdict:-critic=?}  รอบเขียนใหม่=${gaps:-0}"
done < "$TMPQ"
rm -f "$TMPQ"
