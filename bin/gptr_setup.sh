#!/usr/bin/env bash
# gptr_setup.sh — ติดตั้ง/รัน GPT Researcher บน host (สำหรับที่นั่ง DEEP-RESEARCH)
# usage:
#   bash bin/gptr_setup.sh install      # ติดตั้งใน venv (ไม่แตะ python ของระบบ)
#   bash bin/gptr_setup.sh test "คำถาม"  # รัน 1 คำถาม วัดเวลา + จำนวนแหล่ง
set -uo pipefail
VENV="${GPTR_VENV:-/root/.venvs/gptr}"
ENVF="${HERMES_ENV:-/root/.hermes/.env}"

need() { command -v "$1" >/dev/null 2>&1 || { echo "ขาดคำสั่ง: $1"; exit 2; }; }

case "${1:-}" in
  install)
    need python3
    python3 -m venv "$VENV" 2>/dev/null || {
      echo "สร้าง venv ไม่ได้ — ติดตั้งก่อน: apt-get install -y python3-venv"; exit 3; }
    "$VENV/bin/pip" install --quiet --upgrade pip
    "$VENV/bin/pip" install gpt-researcher
    echo "ติดตั้งเสร็จ: $VENV"
    "$VENV/bin/python" -c "import gpt_researcher,sys;print('gpt_researcher OK')"
    ;;
  test)
    Q="${2:?ใส่คำถาม}"
    [ -x "$VENV/bin/python" ] || { echo "ยังไม่ติดตั้ง — รัน: bash bin/gptr_setup.sh install"; exit 4; }
    [ -f "$ENVF" ] && { set -a; . "$ENVF"; set +a; }
    export RETRIEVER="${RETRIEVER:-serper}"
    # ค่าเริ่มต้น = Gemini (คีย์ GEMINI_API_KEY ใช้ได้จริงกับทีม) ; groq ใช้ gpt-oss-120b (llama-3.3 ตายแล้ว)
    export GOOGLE_API_KEY="${GOOGLE_API_KEY:-${GEMINI_API_KEY:-}}"
    # LLM = groq (gpt-oss-120b) เพราะ langchain-google-genai 4.5.0 คืน content เป็น list
    # ทำให้ gpt-researcher พังที่ choose_agent (TypeError: expected string, got list)
    export SMART_LLM="${SMART_LLM:-groq:openai/gpt-oss-120b}"
    export FAST_LLM="${FAST_LLM:-groq:openai/gpt-oss-20b}"
    export STRATEGIC_LLM="${STRATEGIC_LLM:-groq:openai/gpt-oss-120b}"
    export EMBEDDING="${EMBEDDING:-google_genai:gemini-embedding-001}"
    export SERPER_API_KEY="${SERPER_API_KEY:-de1a3b0b18bbe3d675866a0d531227b7c8b8a8d1}"
    START=$(date +%s)
    "$VENV/bin/python" - "$Q" <<'PY'
import asyncio, sys, os, json, re
from gpt_researcher import GPTResearcher
q = sys.argv[1]
async def main():
    r = GPTResearcher(query=q, report_type="research_report")
    await r.conduct_research()
    report = await r.write_report()
    urls = set(re.findall(r"https?://[^\s\)\]]+", report)) | set(getattr(r, "visited_urls", []) or [])
    print(json.dumps({"chars": len(report), "urls": len(urls),
                      "head": report[:200].replace("\n", " ")}, ensure_ascii=False))
asyncio.run(main())
PY
    END=$(date +%s)
    echo "เวลา: $((END-START)) วินาที"
    ;;
  *)
    echo "usage: $0 install | test \"คำถาม\""; exit 1;;
esac
