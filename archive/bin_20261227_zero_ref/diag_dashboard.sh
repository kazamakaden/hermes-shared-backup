#!/usr/bin/env bash
# diag_dashboard.sh — วินิจฉัยว่า dsh vps-dashboard ขึ้นหรือไม่ และ /api ตอบอะไร
set -uo pipefail
echo "=== 1) พอร์ตที่ฟังอยู่ ==="
ss -ltnp 2>/dev/null | grep -E ":(3080|9000|35893)\b" || echo "(ไม่มี 3080)"
echo "=== 2) process dsh web ==="
ps -ef | grep -E "dsh (web|--version)" | grep -v grep | head -5 || echo "(ไม่มี dsh web)"
echo "=== 3) HTTP root ==="
curl -s -o /dev/null -w "GET / -> %{http_code}\n" --max-time 5 http://127.0.0.1:3080/ || echo "ต่อ 3080 ไม่ได้"
echo "=== 4) HTTP /api ==="
for p in /api /api/ /api/remote /api/health; do
  curl -s -o /dev/null -w "GET $p -> %{http_code}\n" --max-time 5 "http://127.0.0.1:3080$p"
done
echo "=== 5) plugin dir ==="
ls -la /root/dsh-plugins/vps-dashboard 2>&1 | head -12
echo "=== 6) profile web deps ==="
python3 - <<'PY'
import json, pathlib
p = pathlib.Path("/root/.dsh/profiles/web/package.json")
if p.is_file():
    d = json.loads(p.read_text())
    deps = d.get("dependencies", {})
    print("deps:", {k: v for k, v in deps.items() if "dashboard" in k or "dsh" in k})
else:
    print("ไม่พบ", p)
PY
echo "=== 7) โลจ dsh ล่าสุด ==="
ls -t /root/.dsh/logs/*.log 2>/dev/null | head -3
