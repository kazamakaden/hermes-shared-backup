#!/usr/bin/env python3
"""growth_order.py — ตี 6: ประเมินว่า "ทีมเราเป็นอย่างไร" + ทางโตที่ทำได้จริง
ทำงานแบบ deterministic (ไม่ใช้ LLM): อ่านตัวเลขจริง → จับคู่จุดอ่อนที่วัดได้ → action + วิธีวัด
เขียน growth/GROWTH_<date>.md แล้วโพสต์ Discord
usage: python3 growth_order.py [--dry]
"""
import datetime, json, pathlib, re, subprocess, sys

BASE = pathlib.Path("/root/hermes_shared")
CH = "1571003475179868270"
DRY = "--dry" in sys.argv

def ict():
    return datetime.datetime.now(datetime.UTC) + datetime.timedelta(hours=7)

def env(k):
    for line in pathlib.Path("/root/.hermes/.env").read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    return ""

def count(p, pat="SKILL.md"):
    p = pathlib.Path(p)
    return len(list(p.rglob(pat))) if p.exists() else 0

def facts():
    led = BASE / "growth/ledger.jsonl"
    jobs = rework = 0
    if led.exists():
        for l in led.read_text(encoding="utf-8", errors="replace").splitlines():
            if not l.strip():
                continue
            jobs += 1
            try:
                rework += int(json.loads(l).get("attempts", 1) or 1) - 1
            except Exception:
                pass
    mcp = BASE / "research/MCP_SKILLS_LOG.md"
    rounds = mcp.read_text(encoding="utf-8", errors="replace").count("\n## ") if mcp.exists() else 0
    mcp_kb = round(mcp.stat().st_size / 1024, 1) if mcp.exists() else 0
    disk = subprocess.run(["df", "--output=pcent", "/"], capture_output=True, text=True).stdout.split()[-1]
    return {
        "agent_cards": len(list((BASE / "agents").glob("*.md"))),
        "skills": count("/root/.hermes/skills"),
        "orders": jobs,
        "rework": rework,
        "m3": (rework / jobs * 100) if jobs else 0,
        "mcp_rounds": rounds,
        "mcp_kb": mcp_kb,
        "engines_free": len([p for p in (BASE / "bin").glob("*_engine.py")]),
        "disk": disk,
    }

def plan(f):
    out = []
    if f["mcp_rounds"] < 12:
        out.append(("วิจัย MCP ยังไม่ครบ", f"รันแล้ว {f['mcp_rounds']}/12 หัวข้อ ({f['mcp_kb']} KB)",
                    "ให้ cron วิจัยต่อจนครบ 12 หัวข้อ แล้วสรุปว่าตัวไหนคุ้มติดตั้ง",
                    "นับรอบใน MCP_SKILLS_LOG.md ถึง 12 · ขนาด log <= 200KB"))
    if f["m3"] > 10:
        out.append(("งานต้องแก้ซ้ำสูง", f"rework {f['rework']} จาก {f['orders']} งาน (M3 {f['m3']:.0f}% เป้า <=10%)",
                    "เพิ่ม pre-check ในทุก ORDER: ระบุ FORMAT + ตัวอย่างผลลัพธ์ 1 บรรทัด",
                    "วัด M3 รายสัปดาห์จาก ledger.jsonl"))
    out.append(("HEAD LEADER เดิมถูกปิด", "dsh-pro (Depth 84%) ปิดเพราะเป็นตัวจ่ายเงิน",
                "ย้ายหัวหน้าทีมวิจัยไป groq (Depth 78%) และบังคับให้ทุกข้อสรุปอ้างตัวเลขจาก FACTS",
                "รัน Depth Test 3 engine ฟรี เทียบ 78% เป็นฐาน"))
    out.append(("โมเดลใหม่ยังใช้ไม่ได้", "gem (Gemma 4 31B) ติด 429 จากต้นทาง",
                "ตั้ง retry แบบ backoff 3 ครั้ง ก่อนตัดเข้าถึง chain",
                "ทดสอบ 5 ครั้งติด ต้องสำเร็จ >=3"))
    out.append(("งานยากยังไม่มีตัวแทน", "dsh-pro คือตัวเดียวที่ Depth >=80%",
                "ใช้แผน 2 engine: groq ทำงาน + cer ตรวจซ้ำ (2 รอบถูกกว่า 1 รอบลึก)",
                "วัดผลตอบที่ตรงกัน 2 engine ต่อ 20 งาน"))
    return out[:4]

def main():
    f = facts()
    rows = plan(f)
    body = [f"# GROWTH REVIEW — {ict():%d %b %Y %H:%M} ICT\n",
            "\n## สถานะทีม (ตัวเลขจริง)\n",
            f"- agent cards: **{f['agent_cards']}** · skills: **{f['skills']}**\n",
            f"- ORDER ที่บันทึก: **{f['orders']}** · rework **{f['rework']}** (M3 **{f['m3']:.0f}%**, เป้า <=10%)\n",
            f"- วิจัย MCP: **{f['mcp_rounds']}/12** หัวข้อ ({f['mcp_kb']} KB) · engine scripts: {f['engines_free']} · disk {f['disk']}\n",
            "\n## ทางโตที่ทำได้จริง (เรียงตาม 영향)\n"]
    for i, (title, ev, act, meas) in enumerate(rows, 1):
        body.append(f"{i}) **{title}** — ปัญหา: {ev}\n   - ทำ: {act}\n   - วัด: {meas}\n")
    body.append("\n## ทำก่อน\n")
    body.append(f"- {rows[0][0]} ({rows[0][2]})\n" if rows else "- ไม่มีงานค้าง\n")
    gf = BASE / f"growth/GROWTH_{ict():%Y%m%d}.md"
    gf.write_text("".join(body), encoding="utf-8")
    print(f"growth -> {gf} ({gf.stat().st_size} bytes)")
    if DRY:
        print("".join(body)[:1200])
        return 0
    cap = (f"🌅 **GROWTH REVIEW ตี 6 — ทีมเราเป็นอย่างไร + ทางโต**\n"
           f"agents {f['agent_cards']} · skills {f['skills']} · orders {f['orders']} · M3 {f['m3']:.0f}% · MCP {f['mcp_rounds']}/12 · disk {f['disk']}\n\n"
           + "".join(f"{i}) {r[0]}: {r[2]}\n" for i, r in enumerate(rows, 1))
           + f"\nทำก่อน: {rows[0][0] if rows else '-'}\nไฟล์เต็ม: growth/GROWTH_{ict():%Y%m%d}.md")
    pf = pathlib.Path("/tmp/growth_payload.json")
    pf.write_text(json.dumps({"content": cap[:1950], "allowed_mentions": {"parse": []}}, ensure_ascii=False), encoding="utf-8")
    r = subprocess.run(["curl", "-sS", "-X", "POST", f"https://discord.com/api/v10/channels/{CH}/messages",
        "-H", "Authorization: Bot " + env("DISCORD_BOT_TOKEN"), "-H", "Content-Type: application/json",
        "-d", "@" + str(pf)], capture_output=True, text=True)
    print("post:", "ok" if '"id"' in (r.stdout or "") else (r.stdout or r.stderr)[:160])
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
