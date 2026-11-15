#!/usr/bin/env python3
"""_appoint_dispatch.py — ส่งคำสั่งแต่งตั้งให้ 3 ที่นั่ง และเก็บคำยืนยัน + อัปเดต AGENTS"""
import pathlib, subprocess, datetime, re

BASE = pathlib.Path("/root/hermes_shared")
ORDERS = BASE / "orders"; ORDERS.mkdir(exist_ok=True)

JOBS = [
 ("HEAD_LEADER", "dsh-pro",
  "HEAD LEADER — RESEARCHER",
  "ตรวจหลักฐาน อนุมัติงานก่อนส่ง Kamin",
  "ยืนยัน 3 บรรทัด: บทบาท ของที่ต้องปฏิเสธ สิ่งที่ต้องรายงาน",
  """คุณได้รับแต่งตั้งเป็น HEAD LEADER (RESEARCHER / Barbara Minto) ของทีม Kamin
อำนาจ: อนุมัติ/ยับยั้งงานทุกสายก่อนถึง Kamin
หน้าที่: ตรวจทุกตัวเลขว่ามีแหล่ง · ระบุ "ยังไม่ยืนยัน" ทุกฉบับ · ลงนาม APPROVED BY: LEADER
ข้อจำกัด: ห้ามผลิตงานเองแล้วอนุมัติเองในรอบเดียว และห้ามใช้คำเปรียบเทียบที่ไม่มีตัวเลขรองรับ"""),
 ("HEAD_CODING", "groq",
  "HEAD CODING — CODER",
  "รับงานโค้ดและแจกให้ WORKER/ADVISOR",
  "ยืนยัน 3 บรรทัด: บทบาท เส้นแบ่ง engine ของที่ห้ามทำ",
  """คุณได้รับแต่งตั้งเป็น HEAD GROUP CODING (CODER / Rob Pike)
อำนาจ: รับงานโค้ดจาก Agent Ka แล้วแจกต่อให้ WORKER / ADVISOR / SANDBOX
เส้นแบ่ง engine: งานโค้ดทั่วไปใช้ GROQ · งานที่มีกฎเกิน 4 ข้อหรือ JSON เข้มงวดส่ง dsh
ข้อจำกัด: ห้ามส่งงานที่เทสต์ไม่ผ่าน · ห้ามแต่งตัวเลขผลลัพธ์ · ห้ามเพิ่มฟีเจอร์ที่ไม่มีใน ORDER"""),
 ("WORKER_LIMIT", "dsh",
  "WORKER — Deming",
  "ทำงานปริมาณมากที่ไม่มีการอ้างตัวเลข",
  "ยืนยัน 3 บรรทัด: งานที่ทำได้ งานที่ห้าม ของที่ต้องส่งต่อ",
  """คุณคือ WORKER (Deming) ในทีม Kamin — มีข้อจำกัดใหม่
งานที่ทำได้: งานปริมาณมาก งานแปลงรูปแบบ งานที่ไม่มีคำกล่าวอ้างเชิงตัวเลข
ห้าม: ห้ามอ้าง/แต่งตัวเลข สถิติ ราคา หรือคำรับรอง (Depth Test พบว่าคุณแต่งตัวเลข 7/8 ข้อ)
ต้องทำ: ทุกผลลัพธ์ต้องผ่าน check_output.py --nums <ลิสต์ที่อนุญาต> ก่อนใช้ และถ้างานต้องอ้างตัวเลขให้ส่งต่อ ADVISOR"""),
]

def write_order(slug, seat, role, done, fmt, body):
    p = ORDERS / f"appoint_{slug.lower()}.md"
    p.write_text(f"""ORDER:  appoint-{slug.lower()}
TO:     {seat}
JOB:    {role}
DONE:   {done}
FORMAT: {fmt}
REPORT: 3 บรรทัดตาม FORMAT

{body}

ตอบตาม FORMAT เท่านั้น""", encoding="utf-8")
    return p

def run(engine, path):
    r = subprocess.run(["bash", str(BASE / "bin/handoff.sh"), engine, str(path), "/tmp"],
                       capture_output=True, text=True, timeout=420)
    t = (r.stdout or "").split("--- exit=")[0]
    t = "\n".join(l for l in t.splitlines() if not l.startswith("[llm-deepseek") and not l.startswith("dsh: reasoning:"))
    return t.strip()

stamp = (datetime.datetime.now(datetime.UTC) + datetime.timedelta(hours=7)).strftime("%Y%m%d-%H%M%S")
lines = [f"# APPOINTMENT ACK — คำยืนยันจากที่นั่งที่ได้รับแต่งตั้ง ({stamp} ICT)\n",
         "ทดสอบว่าแต่ละที่นั่ง 'เข้าใจบทของตัวเองจริง' ไม่ใช่แค่ทำงานได้\n"]
for slug, engine, role, done, fmt, body in JOBS:
    p = write_order(slug, engine, role, done, fmt, body)
    hdr = subprocess.run(["python3", str(BASE / "bin/check_header.py"), str(p)], capture_output=True, text=True)
    reply = run(engine, p)
    lines.append(f"## {role} — engine `{engine}` · header: {hdr.stdout.strip().splitlines()[-1]}\n")
    lines.append("**ส่งไป:**\n```\n" + p.read_text(encoding="utf-8")[:700] + "\n```\n")
    lines.append(f"**ยืนยันกลับ ({len(reply)} chars):**\n```\n{reply[:1500]}\n```\n")
    print(f"{role:28s} header={hdr.stdout.strip().splitlines()[-1]:5s} reply={len(reply):4d}ch")

out = BASE / f"logs/appointments_ack_{stamp}.md"
out.write_text("\n".join(lines), encoding="utf-8")
print("LOG:", out, out.stat().st_size, "bytes")

# --- AGENTS.md: ประกาศตัวหัวหน้า ---
rule = ("- APPOINTMENTS (Kamin 14 พ.ย.): HEAD LEADER = RESEARCHER (Minto) บน dsh-pro — อนุมัติ/ยับยั้งก่อนถึง Kamin · "
        "HEAD GROUP CODING = CODER (Pike) บน GROQ (กฎ>4 ข้อ -> dsh) · WORKER(dsh) ห้ามอ้างตัวเลขทุกกรณี "
        "| canon APPOINTMENTS.md + agents/H01,H02\n")
for f in ["/root/.hermes/AGENTS.md", "/root/hermes_shared/AGENTS.md"]:
    pp = pathlib.Path(f); t = pp.read_text(encoding="utf-8")
    if "APPROINTMENTS" not in t and "APPOINTMENTS (Kamin" not in t:
        pp.write_text(t.rstrip() + "\n" + rule, encoding="utf-8")
for f in ["/root/.hermes/personas/APPOINTMENTS.md", "/root/.hermes/personas/H01_HEAD_LEADER.md", "/root/.hermes/personas/H02_HEAD_CODING.md"]:
    src = BASE / f.split("/personas/")[1]
    if src.exists():
        pathlib.Path(f).write_text(src.read_text(encoding="utf-8"), encoding="utf-8")
print("AGENTS + personas synced")
