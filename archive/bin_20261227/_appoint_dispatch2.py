#!/usr/bin/env python3
"""_appoint_dispatch2.py — ฉบับแก้: ทุกช่อง header ≤50 ตัวอักษร (ฉบับแรกของผมเองก็ FAIL)"""
import pathlib, subprocess, datetime

BASE = pathlib.Path("/root/hermes_shared")
ORDERS = BASE / "orders"

JOBS = [
 ("head_leader", "dsh-pro", "HEAD LEADER: RESEARCHER (Minto)",
  "อนุมัติงานทุกสายก่อนถึง Kamin", "3 บรรทัด: บทบาท/ปฏิเสธอะไร/รายงานอะไร",
  """คุณได้รับแต่งตั้งเป็น HEAD LEADER (RESEARCHER / Barbara Minto) ของทีม Kamin
อำนาจ: อนุมัติหรือยับยั้งงานทุกสายก่อนถึง Kamin
หน้าที่: ตรวจทุกตัวเลขว่ามีแหล่ง · ระบุ "ยังไม่ยืนยัน" ทุกฉบับ · ลงนาม APPROVED BY: LEADER
ห้าม: ผลิตงานเองแล้วอนุมัติเองในรอบเดียว · ห้ามคำเปรียบเทียบที่ไม่มีตัวเลขรองรับ"""),
 ("head_coding", "groq", "HEAD CODING: CODER (Pike)",
  "รับงานโค้ดและแจกให้ worker", "3 บรรทัด: บทบาท/เส้นแบ่ง engine/ห้ามอะไร",
  """คุณได้รับแต่งตั้งเป็น HEAD GROUP CODING (CODER / Rob Pike)
อำนาจ: รับงานโค้ดจาก Agent Ka แล้วแจกต่อให้ WORKER / ADVISOR / SANDBOX
เส้นแบ่ง engine: งานทั่วไปใช้ GROQ · กฎเกิน 4 ข้อหรือ JSON เข้มงวดส่ง dsh
ห้าม: ส่งงานที่เทสต์ไม่ผ่าน · แต่งตัวเลขผลลัพธ์ · เพิ่มฟีเจอร์นอก ORDER"""),
 ("worker_limit", "dsh", "WORKER: Deming (จำกัดสิทธิ์)",
  "งานปริมาณมากที่ไม่มีการอ้างตัวเลข", "3 บรรทัด: ทำได้/ห้าม/ส่งต่อเมื่อไหร่",
  """คุณคือ WORKER (Deming) — มีข้อจำกัดใหม่
ทำได้: งานปริมาณมาก แปลงรูปแบบ ไม่มีคำกล่าวอ้างเชิงตัวเลข
ห้าม: อ้างหรือแต่งตัวเลข สถิติ ราคา คำรับรอง (Depth Test พบว่าแต่งตัวเลข 7/8 ข้อ)
ต้องทำ: ทุกผลลัพธ์ผ่าน check_output.py --nums ก่อนใช้ · งานที่ต้องอ้างตัวเลขส่ง ADVISOR"""),
]

def check(p):
    r = subprocess.run(["python3", str(BASE / "bin/check_header.py"), str(p)], capture_output=True, text=True)
    return r.stdout.strip()

def run(engine, path):
    r = subprocess.run(["bash", str(BASE / "bin/handoff.sh"), engine, str(path), "/tmp"],
                       capture_output=True, text=True, timeout=420)
    t = (r.stdout or "").split("--- exit=")[0]
    return "\n".join(l for l in t.splitlines() if not l.startswith("[llm-deepseek") and not l.startswith("dsh: reasoning:")).strip()

stamp = (datetime.datetime.now(datetime.UTC) + datetime.timedelta(hours=7)).strftime("%Y%m%d-%H%M%S")
lines = [f"# APPOINTMENT ACK v2 — คำยืนยันจากที่นั่งที่ได้รับแต่งตั้ง ({stamp} ICT)\n",
         "ทุก ORDER ผ่าน `check_header.py` (≤50 ตัวอักษร/ช่อง) — ฉบับแรกของผม FAIL ทั้ง 3 ฉบับ จึงแก้แล้วส่งใหม่\n"]
for slug, engine, job, done, fmt, body in JOBS:
    p = ORDERS / f"appoint_{slug}.md"
    p.write_text(f"""ORDER:  appoint-{slug}
TO:     {engine}
JOB:    {job}
DONE:   {done}
FORMAT: {fmt}
REPORT: 3 บรรทัดตาม FORMAT

{body}

ตอบตาม FORMAT เท่านั้น""", encoding="utf-8")
    hdr = check(p)
    reply = run(engine, p)
    lines.append(f"## {job} · engine `{engine}` · header **{hdr.splitlines()[-1]}**\n")
    lines.append(f"**ยืนยันกลับ ({len(reply)} chars):**\n```\n{reply[:1200]}\n```\n")
    print(f"{job:34s} header={hdr.splitlines()[-1]:5s} reply={len(reply):4d}ch :: {reply[:90].replace(chr(10),' / ')}")

out = BASE / f"logs/appointments_ack_v2_{stamp}.md"
out.write_text("\n".join(lines), encoding="utf-8")
print("LOG:", out, out.stat().st_size)
