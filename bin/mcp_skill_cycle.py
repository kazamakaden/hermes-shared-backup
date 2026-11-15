#!/usr/bin/env python3
"""mcp_skill_cycle.py — วงจรวิจัย MCP + Skills (ไม่เปลืองดิสก์ ไม่ใช้ LLM)
- 1 รอบ = 1 หัวข้อ: ค้นเว็บ 2 คำถาม → ดึง 2 หน้า (จำกัดตัวอักษร) → เขียนโน้ตสั้น ≤2.5KB
- เก็บทุกอย่างในไฟล์เดียว research/MCP_SKILLS_LOG.md (เพดาน 200KB แล้วหยุดเพิ่ม)
- ลบไฟล์ชั่วคราวทันที · หยุดเองเมื่อเวลา ICT >= 06:00 (ให้ cron ยิงทุก 30 นาที)
usage: python3 bin/mcp_skill_cycle.py [--force]
"""
import json, os, pathlib, re, subprocess, sys, datetime

BASE = pathlib.Path("/root/hermes_shared")
LOG = BASE / "research/MCP_SKILLS_LOG.md"
STATE = BASE / "research/.mcp_skill_state.json"
TMP = pathlib.Path("/tmp/mcp_cycle")
MAX_LOG = 200_000          # 200 KB เพดาน
NOTE_MAX = 2500            # ต่อรอบ

TOPICS = [
 ("MCP คืออะไร สถาปัตยกรรม", ["Model Context Protocol architecture server client 2026", "MCP specification transports stdio http 2026"]),
 ("MCP server ยอดนิยมสายโค้ด", ["best MCP servers for coding 2026 filesystem git github", "MCP server registry official list 2026"]),
 ("MCP สายฐานข้อมูล/ข้อมูล", ["MCP server postgres sqlite database 2026", "MCP server data warehouse bigquery snowflake 2026"]),
 ("MCP สายเว็บ/ค้นหา/เบราว์เซอร์", ["MCP server web search fetch browser playwright 2026", "MCP brave search server setup 2026"]),
 ("MCP ความปลอดภัย", ["MCP server security risks prompt injection 2026", "MCP tool poisoning attack mitigations 2026"]),
 ("วิธีติดตั้ง MCP ใน ไคลเอนต์", ["how to install MCP server claude desktop config json 2026", "install MCP server python uvx npx guide 2026"]),
 ("MCP กับ Hermes/agent framework", ["MCP client implementation agent framework 2026", "MCP tools integration best practices 2026"]),
 ("Skills คืออะไร ต่างจาก MCP", ["agent skills vs MCP tools difference 2026", "what are agent skills SKILL.md standard 2026"]),
 ("วิธีเขียน Skill ที่ดี", ["how to write agent skill SKILL.md best practices 2026", "skill authoring guidelines progressive disclosure 2026"]),
 ("แหล่งรวม Skill/Registry", ["agent skills marketplace registry 2026", "awesome claude skills repository list 2026"]),
 ("ต้นทุน/โควตาของ MCP และ Skill", ["MCP server token overhead cost 2026", "too many MCP servers context bloat 2026"]),
 ("ทางเลือกเบา: CLI แทน MCP", ["MCP vs CLI tools tradeoff 2026 token cost", "when not to use MCP server 2026"]),
]

def ict_now():
    return datetime.datetime.now(datetime.UTC) + datetime.timedelta(hours=7)

def load_state():
    if STATE.exists():
        try:
            return json.loads(STATE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"cycle": 0}

def save_state(s):
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(s), encoding="utf-8")

def log_size():
    return LOG.stat().st_size if LOG.exists() else 0

def append_note(title, urls, bullets):
    head = f"\n\n## {ict_now().strftime('%d %b %H:%M')} · {title}\n"
    body = "".join(f"- {b}\n" for b in bullets[:6])
    src = "".join(f"  - {u}\n" for u in urls[:3])
    chunk = head + body + ("**แหล่ง:**\n" + src if urls else "")
    if len(chunk.encode()) > NOTE_MAX:
        chunk = chunk.encode()[:NOTE_MAX].decode("utf-8", "ignore") + "\n"
    with LOG.open("a", encoding="utf-8") as f:
        f.write(chunk)
    return len(chunk.encode())

def main():
    force = "--force" in sys.argv
    now = ict_now()
    hours = now.hour
    # หยุดเองหลัง 06:00 (ทำงานเฉพาะช่วง 22:00–06:00)
    if not force and not (hours >= 22 or hours < 6):
        print(f"skip: {now:%H:%M} ICT อยู่นอกช่วงวิจัย (22:00–06:00)")
        return 0
    if log_size() >= MAX_LOG:
        print(f"skip: log ถึงเพดาน {MAX_LOG} bytes แล้ว")
        return 0

    st = load_state()
    idx = st["cycle"] % len(TOPICS)
    title, queries = TOPICS[idx]
    st["cycle"] = idx + 1
    save_state(st)

    # ค้นเว็บผ่าน Brave Search API (ฟรี ใช้คีย์ใน .env) — ไม่ใช้ LLM ไม่เปลืองโทเคน
    bullets, urls = [], []
    key = ""
    for line in pathlib.Path("/root/.hermes/.env").read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith("BRAVE_API_KEY="):
            key = line.split("=", 1)[1].strip().strip('"').strip("'")
    for q in queries:
        try:
            qq = q.replace(" ", "%20")
            r = subprocess.run(["curl", "-sS", "--max-time", "25",
                f"https://api.search.brave.com/res/v1/web/search?q={qq}&count=3",
                "-H", "X-Subscription-Token: " + key, "-H", "Accept: application/json"],
                capture_output=True, text=True)
            d = json.loads(r.stdout)
            for it in (d.get("web", {}) or {}).get("results", [])[:2]:
                u = it.get("url"); desc = (it.get("description") or "").strip()
                if u and u not in urls:
                    urls.append(u)
                if desc:
                    bullets.append(re.sub(r"\s+", " ", desc)[:180])
        except Exception as e:
            bullets.append(f"(brave error: {type(e).__name__})")

    if not bullets:
        bullets = ["ไม่พบข้อมูลรอบนี้ (จะลองหัวข้อถัดไปรอบหน้า)"]
    n = append_note(title, urls, bullets)
    print(f"cycle {idx+1}/{len(TOPICS)} · {title} · +{n} bytes · log {log_size()} bytes")
    for p in TMP.glob("*"):
        try: p.unlink()
        except Exception: pass
    return 0

if __name__ == "__main__":
    sys.exit(main())
