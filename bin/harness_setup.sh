#!/usr/bin/env bash
# harness_setup.sh — ติดตั้ง/ตรวจ dsh + Pi + Ness (idempotent, ฟรี ไม่มี subscription)
# ใช้: bash /root/hermes_shared/bin/harness_setup.sh
# คีย์: env → /root/.hermes/.env → /shared/kb/deepseek.key
set -uo pipefail
ENVF=${HARNESS_ENV:-/root/.hermes/.env}
SHARED=/root/hermes_shared
ok(){ printf '  [OK] %s\n' "$*"; }
no(){ printf '  [!!] %s\n' "$*"; }

echo "== 1. DeepSeek Harness (dsh) =="
if command -v dsh >/dev/null 2>&1; then ok "dsh $(dsh --version 2>/dev/null | head -1)"
else npm install -g @deepseek-ai/dsh >/dev/null 2>&1 && ok "dsh $(dsh --version 2>/dev/null | head -1) ติดตั้งใหม่" || no "ติดตั้ง dsh ไม่สำเร็จ"; fi

echo "== 2. Pi (npm) =="
if command -v pi >/dev/null 2>&1; then ok "pi $(pi --version 2>/dev/null | head -1)"
else npm install -g --ignore-scripts @earendil-works/pi-coding-agent >/dev/null 2>&1 \
  && ok "pi $(pi --version 2>/dev/null | head -1)" || no "ติดตั้ง pi ไม่สำเร็จ"; fi

echo "== 3. Ness (pip) =="
if command -v ness >/dev/null 2>&1; then ok "ness $(ness --version 2>/dev/null | head -1)"
else pip3 install --quiet ness-agent >/dev/null 2>&1 \
  && ok "ness $(ness --version 2>/dev/null | head -1)" || no "ติดตั้ง ness ไม่สำเร็จ"; fi

echo "== 4. คีย์ =="
if [ -f "$ENVF" ]; then set -a; . "$ENVF"; set +a; fi
KEY=${DEEPSEEK_API_KEY:-}
if [ -z "$KEY" ] && [ -f "$SHARED/kb/deepseek.key" ]; then
  KEY=$(grep -v '^[[:space:]]*$' "$SHARED/kb/deepseek.key" | tail -1); KEY=${KEY#*DEEPSEEK_API_KEY=}
fi
if [ -n "$KEY" ]; then ok "คีย์พร้อม (len=${#KEY})"; else no "ไม่พบคีย์ — เขียนที่ $SHARED/kb/deepseek.key"; exit 0; fi
export DEEPSEEK_API_KEY="$KEY"

echo "== 5. Smoke test (1 คำขอสั้นต่อตัว) =="
o=$(dsh headless "ตอบคำเดียว: ok" 2>&1 | tail -2); echo "$o" | grep -qi "ok" && ok "dsh ตอบแล้ว" || no "dsh: $o"
o=$(pi --provider deepseek --model deepseek-flash --print "ตอบคำเดียว: ok" 2>&1 | tail -2); echo "$o" | grep -qi "ok" && ok "pi ตอบแล้ว" || no "pi: $o"
o=$(ness --print --model deepseek-flash --base-url https://api.deepseek.com/v1 --api-key "$KEY" "ตอบคำเดียว: ok" 2>&1 | tail -2); echo "$o" | grep -qi "ok" && ok "ness ตอบแล้ว" || no "ness: $o"

echo "== เสร็จ — ใช้ bin/dsh.sh · bin/pi.sh · bin/ness.sh =="
