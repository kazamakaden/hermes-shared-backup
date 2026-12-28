#!/usr/bin/env python3
"""collab.py — ให้ทีม CODING + ทีม RESEARCH ส่งงานเข้าหา DeepSeek Pro (ผู้ประสาน) แล้วรวมเป็นผลเดียว
ไอเดีย Kamin (15 พ.ย. 2026): "team coding + team research ทำงานด้วยกัน ต้องเป็นทีม deepseek pro เป็นคนรับข้อความ 2 ฝั่ง"
ขั้นตอน:
  1) ตั้งชั้นงานเป็น PRO (model.txt = deepseek-v4-pro, skip gemini/groq)
  2) ส่งคำขอ + ข้อความฝั่ง CODING + ข้อความฝั่ง RESEARCH เข้า research.py (deepseek)
  3) บันทึกผลลง growth/COLLAB + log ledger
usage:
  python3 bin/collab.py --q "งานอะไร" --code out_coding.md --research out_research.md [--out FILE]
"""
import argparse, datetime, json, pathlib, subprocess, sys, time

SH = pathlib.Path("/shared") if pathlib.Path("/shared").is_dir() else pathlib.Path("/root/hermes_shared")
HOST_SH = "/root/hermes_shared"
HOST = "root@172.17.0.1"
Q = SH / "growth/quota"

PROMPT = """คุณคือ DeepSeek Pro = ผู้ประสานงานสูงสุดของทีม
คุณได้รับข้อความจาก 2 ทีมย่อย (CODING และ RESEARCH) ในเรื่องเดียวกัน
หน้าที่: รวมเป็นผลลัพธ์เดียวที่ใช้งานได้
- ชี้ข้อขัดแย้งระหว่างสองฝ่าย (ถ้ามี) และตัดสินว่าฝ่ายไหนถูก เพราะอะไร
- รวมงานที่ทำได้แล้ว + งานที่ยังขาด
- ปิดท้ายด้วย "NEXT: " ตามด้วย 3 งานถัดไปที่ต้องทำ เรียงตามลำดับ
ห้ามแต่งตัวเลขที่ไม่มีในข้อความทั้งสองฝ่าย ถ้าข้อมูลไม่พอให้เขียน "ไม่พบข้อมูล"
"""


def bridge(brief, digest, out):
    payload = json.dumps({"op": "run", "args": {"script": "research.py",
                                                "argv": [f"{HOST_SH}/tmp/{brief}", f"{HOST_SH}/tmp/{digest}", f"{HOST_SH}/growth/COLLAB/{out}"]}})
    t0 = time.time()
    p = subprocess.run(["ssh", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=no", HOST, payload],
                       capture_output=True, text=True, timeout=600)
    dur = round(time.time() - t0, 1)
    try:
        d = json.loads(p.stdout.strip())
    except Exception:
        return dur, "PARSE-ERR", "", (p.stdout or p.stderr)[:200]
    if d.get("ok") is False:
        return dur, "BRIDGE-ERR", "", str(d.get("error"))[:200]
    o = d.get("out", "")
    eng = o.split("engine=")[1].split(",")[0] if "engine=" in o else "?"
    f = SH / "growth/COLLAB" / out
    return dur, eng, (f.read_text(encoding="utf-8") if f.is_file() else ""), d.get("err", "")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--q", required=True)
    ap.add_argument("--code", default="")
    ap.add_argument("--research", default="")
    ap.add_argument("--out", default="")
    a = ap.parse_args()

    (SH / "tmp").mkdir(exist_ok=True)
    (SH / "growth/COLLAB").mkdir(parents=True, exist_ok=True)
    Q.mkdir(parents=True, exist_ok=True)
    # 1) ตั้งชั้น PRO
    (Q / "model.txt").write_text("deepseek-v4-pro", encoding="utf-8")
    (Q / "skip.txt").write_text("gemini\ngroq\n", encoding="utf-8")

    code = pathlib.Path(a.code).read_text(encoding="utf-8") if a.code and pathlib.Path(a.code).is_file() else "(ไม่มีข้อความฝั่ง CODING)"
    res = pathlib.Path(a.research).read_text(encoding="utf-8") if a.research and pathlib.Path(a.research).is_file() else "(ไม่มีข้อความฝั่ง RESEARCH)"

    (SH / "tmp" / "collab.brief.md").write_text(PROMPT + "\n\n=== งาน ===\n" + a.q + "\n", encoding="utf-8")
    (SH / "tmp" / "collab.digest.md").write_text(
        "=== ฝั่ง CODING (ทีมโค้ด) ===\n" + code[:12000] +
        "\n\n=== ฝั่ง RESEARCH (ทีมวิจัย) ===\n" + res[:12000] + "\n", encoding="utf-8")

    ts = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    out = a.out or f"collab_{ts}.md"
    dur, eng, body, err = bridge("collab.brief.md", "collab.digest.md", out)
    if eng in ("BRIDGE-ERR", "PARSE-ERR"):
        print(f"[collab] ล้มรอบแรก ({eng}) — ลองใหม่ 1 ครั้ง")
        dur2, eng, body, err = bridge("collab.brief.md", "collab.digest.md", out)
        dur = round(dur + dur2, 1)

    print(f"[collab] engine={eng} · {dur}s · {len(body)} ตัวอักษร")
    if err:
        print("[collab] err:", err.replace("\n", " | ")[:200])
    print(f"[collab] ไฟล์: growth/COLLAB/{out}")
    if body:
        print(body[:1200])
    subprocess.run([sys.executable, str(SH / "bin" / "order_log.py"), "add", "--slug", f"collab-{ts}",
                    "--seat", "ADVISOR", "--engine", eng, "--attempts", "0",
                    "--tests", f"{len(body)} chars", "--note", f"coding+research -> {eng}"],
                   capture_output=True, text=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
