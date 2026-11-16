#!/usr/bin/env python3
"""ctx_rot_test.py — ทดสอบ context rot บน stack ของเรา (อ้าง FLenQA: 250 -> 3,000 token, 0.92 -> 0.68)
วิธี: โจทย์คำนวณ 3 ข้อ (คำตอบเป็นตัวเลขตรวจได้) × 2 ความยาว context (สั้น / +noise ~3,000 token)
ทุกคำตอบวัดด้วยโค้ด ไม่ใช่โมเดลตัดสิน · engine ฟรีผ่าน bridge
usage: python3 bin/ctx_rot_test.py [--rounds 1]
"""
import argparse, json, pathlib, re, subprocess, sys, time

SH = pathlib.Path("/shared") if pathlib.Path("/shared").is_dir() else pathlib.Path("/root/hermes_shared")
HOST_SH = "/root/hermes_shared"
HOST = "root@172.17.0.1"
NOISE_SRC = SH / "research" / "ai-breakage-2026.md"

TASKS = [
    ("เครื่องจักร 37 เครื่อง เครื่องละ 59 ชิ้นต่อวัน รวมวันละกี่ชิ้น", 37 * 59),
    ("ถัง 240 ลิตร แบ่งใส่ขวด 16 ลิตร ได้กี่ขวดพอดี", 240 // 16),
    ("พนักงาน 68 คน ในนั้นลางาน 13 คน เหลือทำงานกี่คน", 68 - 13),
]


def ask(question, noise, tag):
    brief = SH / "tmp" / f"ctx_{tag}.brief.md"
    digest = SH / "tmp" / f"ctx_{tag}.digest.md"
    out = SH / "tmp" / f"ctx_{tag}.out.md"
    brief.write_text("CODE_TASK:\nตอบคำถามนี้ด้วยตัวเลขเดียว ห้ามอธิบาย ห้ามใส่หน่วย:\n" + question,
                     encoding="utf-8")
    digest.write_text(noise if noise else "ไม่มีข้อมูลเพิ่ม\n", encoding="utf-8")
    payload = json.dumps({"op": "run", "args": {"script": "research.py", "argv": [
        f"{HOST_SH}/tmp/{brief.name}", f"{HOST_SH}/tmp/{digest.name}", f"{HOST_SH}/tmp/{out.name}"]}})
    t0 = time.time()
    subprocess.run(["ssh", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=no", HOST, payload],
                   capture_output=True, text=True, timeout=600)
    dur = round(time.time() - t0, 1)
    body = out.read_text(encoding="utf-8") if out.is_file() else ""
    m = re.search(r"\d[\d,]*", body.replace(".", ""))
    got = int(m.group(0).replace(",", "")) if m else None
    return got, dur, body[:60].replace("\n", " ")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rounds", type=int, default=1)
    a = ap.parse_args()
    # ทำซ้ำ 2 รอบให้ใกล้กรณีทดสอบ FLenQA (~3,000 token)
    base = NOISE_SRC.read_text(encoding="utf-8", errors="replace") if NOISE_SRC.is_file() else ""
    noise = (base + "\n\n" + base) if base else ""
    print(f"noise = {len(noise)} chars (~{len(noise)//3} token) จาก {NOISE_SRC.name}")
    rows = []
    for label, nz in (("สั้น", ""), ("ยาว", noise)):
        ok = tot = 0
        for i, (q, want) in enumerate(TASKS):
            for r in range(a.rounds):
                got, dur, raw = ask(q, nz, f"{'s' if not nz else 'l'}{i}_{r}")
                tot += 1
                ok += (got == want)
                print(f"  [{label}] {q[:34]:<34} -> {got!r} (ต้อง {want}) {dur}s")
                rows.append(dict(len=label, task=i, want=want, got=got, sec=dur))
        print(f"{label}: ถูก {ok}/{tot}")
    log = SH / "bench" / "ctx_rot.jsonl"
    log.parent.mkdir(parents=True, exist_ok=True)
    with log.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"ts": time.strftime("%Y-%m-%dT%H:%M:%S"), "noise_chars": len(noise), "rows": rows},
                           ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
