#!/usr/bin/env python3
"""multirole.py — บอทตัวเดียวพูดหลายบท (PLANNER -> CRITIC -> WRITER) แบบประหยัด token
หลักการ: แต่ละบทเห็นแค่ "คำสั่งบท + งาน + ข้อความบทก่อนหน้า (ตัดที่ --cap)" ไม่ส่ง transcript ทั้งหมด
engine: research.py บน host (gemini -> groq) ผ่าน ssh bridge
usage: python3 bin/multirole.py --q "คำถาม" [--roles PLANNER,CRITIC,WRITER] [--cap 900]
"""
import argparse, json, pathlib, subprocess, sys, time, datetime
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from manual import load_manual
from gate_text import degenerate
from textcut import cut_lines

HOST = "root@172.17.0.1"
SHARED = pathlib.Path("/shared")          # เห็นจากในคอนเทนเนอร์
HOST_SHARED = "/root/hermes_shared"        # path เดียวกันฝั่ง host


def bridge(script, argv, timeout=300):
    payload = json.dumps({"op": "run", "args": {"script": script, "argv": argv}})
    pr = subprocess.run(["ssh", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=no", HOST, payload],
                        capture_output=True, text=True, timeout=timeout)
    try:
        d = json.loads(pr.stdout.strip())
        return d.get("out") or d.get("stdout") or d.get("error") or pr.stderr.strip()
    except Exception:
        return (pr.stdout or pr.stderr).strip()


def gen(prompt_file, prev_file, out_file, role):
    """เขียน brief = คำสั่งบท ; digest = งาน + ข้อความบทก่อนหน้า"""
    brief = SHARED / "tmp" / f"mr_{role}.brief.md"
    brief.parent.mkdir(parents=True, exist_ok=True)
    brief.write_text(prompt_file, encoding="utf-8")
    out = SHARED / "tmp" / f"mr_{role}.out.md"
    msg = bridge("research.py", [HOST_SHARED + "/tmp/" + brief.name, HOST_SHARED + "/tmp/" + pathlib.Path(prev_file).name, HOST_SHARED + "/tmp/" + out.name])
    if out.is_file():
        return out.read_text(encoding="utf-8").strip(), msg
    return "", msg


ROLES = {
    "PLANNER": ("คุณคือ PLANNER ในทีม\nตอบภาษาไทยไม่เกิน 6 บรรทัด: (1) เป้าหมาย (2) 3 ขั้นตอนที่ทำได้จริง (3) เกณฑ์วัดผล 1 ข้อ\n"
                "ห้ามเขียนรายงาน ห้ามมีหัวข้อ 1-6 ห้ามเกริ่นนำ ตอบเฉพาะเนื้อแผน"),
    "CRITIC":  ("คุณคือ CRITIC ในทีม\nตรวจข้อความใน digest แล้วตอบไม่เกิน 5 บรรทัด: จุดอ่อน 2 ข้อที่กระทบผลจริง + 1 จุดที่ต้องแก้ก่อน\n"
                "ห้ามเพิ่มข้อเท็จจริงใหม่ ห้ามเขียนรายงาน ห้ามมีหัวข้อ 1-6"),
    "WRITER":  ("คุณคือ WRITER ในทีม\nเขียนคำตอบสุดท้ายภาษาไทยไม่เกิน 10 บรรทัด โดยใช้แผนและแก้ตามคำวิจารณ์ใน digest\n"
                "ห้ามแต่งตัวเลขใหม่ ห้ามมีหัวข้อ 1-6"),
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--q", required=True)
    ap.add_argument("--roles", default="PLANNER,CRITIC,WRITER")
    ap.add_argument("--cap", type=int, default=900)
    ap.add_argument("--digest", default="", help="ไฟล์ digest ภายนอก ใส่ให้ทุกบท")
    a = ap.parse_args()

    roles = [r.strip().upper() for r in a.roles.split(",") if r.strip()]
    t0 = time.time()
    ext = load_manual("", mode="minimal")   # งานเขียน: เฉพาะกฎรายงาน (ประหยัด token)
    
    if a.digest and pathlib.Path(a.digest).is_file():
        ext = pathlib.Path(a.digest).read_text(encoding="utf-8")
    prev_text = a.q
    msgs, tin, tout = [], 0, 0
    for role in roles:
        digest = SHARED / "tmp" / f"mr_{role}.digest.md"
        digest.write_text(f"=== งาน ===\n{a.q}\n\n=== แหล่งข้อมูล ===\n{cut_lines(ext, 20000)}\n\n=== บทก่อนหน้า ===\n{prev_text[: a.cap]}\n", encoding="utf-8")
        tin += int(len(digest.read_text(encoding='utf-8')) / 3.5)
        body, meta = gen(ROLES.get(role, ROLES["WRITER"]), digest, None, role)
        # กันของเพี้ยน: ถ้า engine ตกลงไปตัวอื่นแล้วปล่อย junk อย่าส่งต่อ
        problems = degenerate(body) if body else [f"ไม่ตอบ ({meta[:120]})"]
        if problems:
            digest.write_text(f"=== งาน ===\n{a.q}\n\n=== แหล่งข้อมูล (ตัดสั้น) ===\n{cut_lines(ext, 6000)}\n\n=== บทก่อนหน้า ===\n{prev_text[: a.cap]}\n", encoding="utf-8")
            body2, meta2 = gen(ROLES.get(role, ROLES["WRITER"]), digest, None, role + "_r2")
            if body2 and not degenerate(body2):
                body, meta = body2, meta2
                problems = []
        if problems:
            body = f"(บท {role} ล้มเหลว: {' · '.join(problems)})"
            eng = "n/a"
        else:
            eng = (meta.split("engine=")[1].split(")")[0].split(",")[0] if "engine=" in meta else "?")
        meta = f"{meta} [engine={eng}]"
        tout += int(len(body) / 3.5)
        msgs.append((role, body, meta))
        prev_text = body

    dur = round(time.time() - t0, 1)
    cost = (tin * 1.50 + tout * 7.50) / 1_000_000
    ts = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    log = SHARED / "logs" / f"multirole_{ts}.md"
    log.parent.mkdir(parents=True, exist_ok=True)
    with log.open("w", encoding="utf-8") as f:
        f.write(f"# multirole (บอทเดียวหลายบท) — {a.q}\n- roles: {' -> '.join(roles)} · cap {a.cap}\n")
        f.write(f"- tokens ประมาณ in={tin} out={tout} · ${cost:.6f} · {dur}s\n\n")
        for role, body, meta in msgs:
            f.write(f"## {role}\n{body}\n\n<!-- {meta} -->\n\n")
    for role, body, _ in msgs:
        print(f"**[{role}]**\n{body}\n")
    print(f"--- tokens in≈{tin} out≈{tout} · ${cost:.6f} · {dur}s · log {log}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
