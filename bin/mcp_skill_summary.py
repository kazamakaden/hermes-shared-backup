#!/usr/bin/env python3
"""mcp_skill_summary.py — สรุปผลวิจัย MCP+Skills แบบไม่ใช้ LLM (no_agent) แล้วโพสต์เข้า Discord
ใช้กับ cron 06:00 · อ่าน research/MCP_SKILLS_LOG.md → เขียน SUMMARY.md → โพสต์ผ่าน REST
"""
import json, os, pathlib, re, subprocess

BASE = pathlib.Path("/root/hermes_shared")
LOG = BASE / "research/MCP_SKILLS_LOG.md"
OUT = BASE / "research/MCP_SKILLS_SUMMARY.md"
STATE = BASE / "research/.mcp_skill_state.json"
CH = "1571003475179868270"

def env(k):
    for line in pathlib.Path("/root/.hermes/.env").read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    return ""

def main():
    if not LOG.exists():
        print("ไม่มีไฟล์ log — ไม่มีอะไรสรุป")
        return 0
    txt = LOG.read_text(encoding="utf-8", errors="replace")
    secs = re.split(r"\n## ", txt)
    rounds = len(secs) - 1
    size = LOG.stat().st_size
    heads = [s.splitlines()[0] for s in secs[1:]]
    srcs = sorted(set(re.findall(r"https?://[^\s)]+", txt)))
    body = [f"# สรุปวิจัย MCP + Skills (ข้ามคืน 14→15 พ.ย. 2026)\n",
            f"**รอบที่รัน:** {rounds} · **ขนาด log:** {size:,} bytes · **แหล่งอ้างอิง:** {len(srcs)} แหล่ง\n",
            "\n## หัวข้อที่วิจัย\n"]
    for h in heads:
        body.append(f"- {h}\n")
    body.append("\n## แหล่งอ้างอิงทั้งหมด\n")
    for s in srcs[:40]:
        body.append(f"- {s}\n")
    body.append("\n## หมายเหตุ\n- สรุปนี้สร้างด้วยสคริปต์ (ไม่ใช้ LLM) จากเนื้อหาที่ดึงมาจริง\n- ถ้าต้องการวิเคราะห์เชิงลึก/คัดแนะ ต้องให้ Agent Ka อ่าน log แล้วสรุปในรอบถัดไป\n")
    OUT.write_text("".join(body)[:40000], encoding="utf-8")

    cap = (f"🌙 **วิจัย MCP + Skills ข้ามคืนเสร็จ**\n"
           f"• รอบ: {rounds} · log: {size:,} bytes · แหล่งอ้างอิง: {len(srcs)}\n"
           f"• หัวข้อ: " + " · ".join(h.split("·")[-1].strip() for h in heads[:6]) + "\n"
           f"• สรุปเต็ม: research/MCP_SKILLS_SUMMARY.md (สร้างด้วยสคริปต์ ไม่ใช้ LLM)\n"
           f"• แหล่งเด่น: " + (srcs[0] if srcs else "-"))
    tok = env("DISCORD_BOT_TOKEN")
    payload = pathlib.Path("/tmp/sum_payload.json")
    payload.write_text(json.dumps({"content": cap[:1900], "allowed_mentions": {"parse": []}}, ensure_ascii=False), encoding="utf-8")
    r = subprocess.run(["curl", "-sS", "-X", "POST", f"https://discord.com/api/v10/channels/{CH}/messages",
        "-H", "Authorization: Bot " + tok, "-H", "Content-Type: application/json",
        "-d", "@" + str(payload)], capture_output=True, text=True)
    ok = '"id"' in (r.stdout or "")
    for f in (STATE,):
        try: f.unlink()
        except Exception: pass
    print(f"สรุปเสร็จ: {rounds} รอบ · {size} bytes · โพสต์={'ok' if ok else 'fail'} · ลบ state แล้ว")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
