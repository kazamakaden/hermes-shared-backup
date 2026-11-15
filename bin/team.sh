#!/usr/bin/env bash
# team.sh — ตรวจสุขภาพ 2 ทีม: TEAM CODING + TEAM RESEARCH
set -uo pipefail
export PATH=/root/.local/bin:$PATH
ENV=/root/.hermes/.env
[ -f "$ENV" ] && { set -a; . "$ENV"; set +a; }

echo "=== TEAM CODING (ทีมเขียนโค้ด) ==="
printf "%-9s %-12s %-30s %s\n" "NAME" "ROLE" "ENGINE" "STATUS"
printf "%-9s %-12s %-30s " "PLANNER" "สั่งงาน/ตรวจ" "Hermes (deepseek-flash + tools)"; echo "OK (ตัวผม)"
printf "%-9s %-12s %-30s " "CODER" "เขียนโค้ด" "Gemini 4 Hydrogen (REST)"; \
  [ -n "${GEMINI_API_KEY:-}" ] && echo "OK key=yes" || echo "NO KEY"
printf "%-9s %-12s %-30s " "WORKER" "งานเยอะ/ซ้ำ" "dsh headless (deepseek-flash)"; \
  dsh --version >/dev/null 2>&1 && [ -n "${DEEPSEEK_API_KEY:-}" ] && echo "OK $(dsh --version)" || echo "DOWN"
printf "%-9s %-12s %-30s " "ADVISOR" "งานคิดยาก" "dsh --patch dsh-pro.yml (v4-pro)"; \
  [ -f /root/hermes_shared/dsh-pro.yml ] && echo "OK patch=yes" || echo "NO PATCH"
printf "%-9s %-12s %-30s " "GROQ" "ฟรี/สำรอง" "Groq API (OpenAI-compatible)"; \
  [ -n "${GROQ_API_KEY:-}" ] && echo "OK key=yes (ฟรี 14,400 req/วัน)" || echo "NO KEY (ฟรี ไม่ต้องบัตร)"
printf "%-9s %-12s %-30s " "OPENROUTER" "failover" "OpenRouter free models"; \
  [ -n "${OPENROUTER_API_KEY:-}" ] && echo "OK key=yes" || echo "NO KEY (ฟรี 25+ โมเดล)"
printf "%-9s %-12s %-30s " "IMAGE" "สร้างรูปฟรี" "Pollinations (watermark) + CF flux (clean)"; \
  echo "OK (pollinations=no key | cf=$(grep -q '^CF_API_TOKEN=' /root/.hermes/.env && echo key=yes || echo no-key))"
printf "%-9s %-12s %-30s " "GOOGLE" "Gmail/Cal/Drive 2 บัญชี" "g.sh [-a udontech] (IPv4 forced)"; \
  N=$(ls /root/.hermes/gaccounts/*/google_token.json 2>/dev/null | wc -l | tr -d ' '); \
  [ "$N" -ge 1 ] && echo "OK accounts=$N" || echo "NO TOKEN"
printf "%-9s %-12s %-30s " "BRAVE" "ค้นเว็บ" "Brave Search API"; \
  [ -n "${BRAVE_API_KEY:-}" ] && echo "OK key=yes" || echo "NO KEY"
printf "%-9s %-12s %-30s " "SANDBOX" "ที่รันทดสอบ" "docker บน VPS"; \
  command -v docker >/dev/null && echo "OK $(docker -v 2>/dev/null | cut -d, -f1)" || echo "n/a"

echo
echo "=== TEAM RESEARCH (ทีมค้นข้อมูล) ==="
printf "%-9s %-12s %-30s " "PLANNER" "ตั้งคำถาม/ค้นweb" "Hermes web_search+web_extract"; echo "OK (ตัวผม)"
printf "%-9s %-12s %-30s " "RESEARCHER" "สังเคราะห์รายงาน" "Gemini 4 Hydrogen (REST)"; \
  [ -n "${GEMINI_API_KEY:-}" ] && echo "OK key=yes" || echo "NO KEY"
printf "%-9s %-12s %-30s " "DEEP-RESEARCH" "วิจัยเชิงลึกอัตโนมัติ" "Gemini Deep Research API"; echo "BLOCKED (free tier limit 0 = ต้องเปิด billing)"

echo
echo "--- disk ---"; df -h / | tail -1
echo "--- research ---"; ls /root/hermes_shared/research 2>/dev/null | wc -l | tr -d ' ' | xargs -I{} echo "{} รายงาน"; du -sh /root/hermes_shared/data /root/hermes_shared/research 2>/dev/null
echo "--- logs ---"; ls /root/hermes_shared/logs 2>/dev/null | wc -l | tr -d ' ' | xargs -I{} echo "{} ไฟล์"
