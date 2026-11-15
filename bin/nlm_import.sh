#!/usr/bin/env bash
# nlm_import.sh — import cookies ของ NotebookLM อย่างปลอดภัย แล้วลบไฟล์ทิ้ง
# usage: nlm_import.sh /path/cookies.json
set -uo pipefail
F="${1:?usage: nlm_import.sh /path/cookies.json}"
[ -f "$F" ] || { echo "not found: $F" >&2; exit 2; }
NLM=/root/hermes_shared/bin/nlm.sh

echo "== 1) ตรวจรูปแบบไฟล์ =="
python3 - "$F" <<'PY'
import json, sys
p = sys.argv[1]
d = json.load(open(p, encoding="utf-8"))
c = d.get("cookies") if isinstance(d, dict) else d
if not isinstance(c, list) or not c:
    raise SystemExit("FAIL: ไม่ใช่ list ของ cookie หรือ list ว่าง")
doms = sorted({x.get("domain", "?") for x in c})
print(f"cookies: {len(c)}")
print("domains:", ", ".join(doms[:8]) + (" ..." if len(doms) > 8 else ""))
if not any("google" in x.get("domain", "") for x in c):
    raise SystemExit("FAIL: ไม่พบ cookie ของ google.com — export จากหน้า notebooklm.google.com")
print("รูปแบบ: OK")
PY
[ $? -ne 0 ] && { echo "หยุด: ไฟล์ไม่ถูกต้อง ไม่ได้ import" >&2; exit 1; }

echo "== 2) import =="
"$NLM" auth import-cookies "$F" || { echo "import ล้มเหลว" >&2; exit 1; }

echo "== 3) ตรวจสถานะ =="
"$NLM" auth check --test 2>&1 | head -20

echo "== 4) ลบไฟล์ cookie ออกจากเครื่อง =="
if command -v shred >/dev/null; then shred -u "$F" 2>/dev/null || rm -f "$F"; else rm -f "$F"; fi
echo "ลบแล้ว: $F"
echo "ถ้าต้องการยกเลิกสิทธิ์ทั้งหมด: /root/hermes_shared/bin/nlm.sh auth logout"
