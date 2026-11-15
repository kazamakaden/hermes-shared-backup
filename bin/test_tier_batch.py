#!/usr/bin/env python3
"""test_tier_batch.py — ทดสอบว่าเมื่อปล่อยให้ tier_route แบ่งงาน 70/30 แล้วเกิดอะไรขึ้นจริง
รัน 6 งาน (เบา 3 / หนัก 3) ผ่าน research.py โดยให้ tier_route เขียน skip.txt ก่อนทุกงาน
วัด: tier ที่ตัดสิน · engine ที่ตอบจริง · เวลา · ความยาว · gate_text · สัดส่วนฟรี
usage: python3 bin/test_tier_batch.py [--out growth/TIER_TEST.md]
"""
import argparse, json, pathlib, re, subprocess, sys, time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from gate_text import degenerate

SH = pathlib.Path("/shared")
HOST_SH = "/root/hermes_shared"
HOST = "root@172.17.0.1"

TASKS = [
    ("light", "สรุปสั้น 3 บรรทัด: ระบบโควตาคืออะไร"),
    ("light", "เปลี่ยนชื่อหัวข้อให้เป็นตัวพิมพ์เล็ก แล้วจัดรูปแบบเป็น bullet 3 ข้อ"),
    ("light", "แปลประโยคนี้เป็นไทย: the free tier resets at midnight"),
    ("heavy", "เขียนสคริปต์ Python ตรวจไฟล์ CSV 200 บรรทัด พร้อมคำนวณผลรวมและตรวจ schema"),
    ("heavy", "วางแผน refactor ทั้งระบบ หลายไฟล์ พร้อมคำนวณงบและความเสี่ยง"),
    ("heavy", "สร้าง JSON schema สำหรับใบเสนอราคาลูกค้า พร้อม SLA และตัวเลขราคา"),
]


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def bridge(brief, digest, out):
    payload = json.dumps({"op": "run", "args": {"script": "research.py",
                                                "argv": [f"{HOST_SH}/tmp/{brief}", f"{HOST_SH}/tmp/{digest}", f"{HOST_SH}/tests/{out}"]}})
    t0 = time.time()
    p = run(["ssh", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=no", HOST, payload], timeout=600)
    dur = round(time.time() - t0, 1)
    try:
        d = json.loads(p.stdout.strip())
    except Exception:
        return dur, "PARSE-ERR", "", ""
    if d.get("ok") is False:
        return dur, "BRIDGE-ERR", "", str(d.get("error"))[:120]
    o = d.get("out", "")
    eng = o.split("engine=")[1].split(",")[0] if "engine=" in o else "?"
    f = SH / "tests" / out
    body = f.read_text(encoding="utf-8") if f.is_file() else ""
    return dur, eng, body, d.get("err", "")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(SH / "growth/TIER_TEST.md"))
    a = ap.parse_args()

    (SH / "tmp").mkdir(exist_ok=True)
    (SH / "tests").mkdir(exist_ok=True)
    digest = SH / "tmp" / "tier_digest.md"
    digest.write_text("ข้อมูลอ้างอิง: โควตาฟรีรีเซ็ตเที่ยงคืน ICT; groq 300 ครั้ง/วัน; deepseek จ่ายตาม token\n",
                      encoding="utf-8")

    rows = []
    for i, (kind, text) in enumerate(TASKS, 1):
        # 1) tier_route ตัดสิน + เขียน skip.txt
        tr = run([sys.executable, str(SH / "bin/tier_route.py"), "--text", text, "--explain"])
        tier_line = (tr.stdout or "").strip().splitlines()
        tier = "paid" if "TIER: PAID" in tr.stdout else "free"
        # 2) รันงานจริง
        brief = f"tier_{i}.brief.md"
        (SH / "tmp" / brief).write_text(text + "\n", encoding="utf-8")
        o = f"tier_{i}.out.md"
        dur, eng, body, err = bridge(brief, "tier_digest.md", o)
        bad = degenerate(body) if body else ["ไม่มีผล"]
        rows.append(dict(n=i, kind=kind, text=text, tier=tier, engine=eng, sec=dur,
                         chars=len(body), gate="FAIL " + ",".join(bad)[:60] if bad else "PASS",
                         note=(tier_line[0][:90] if tier_line else "")))
        print(f"{i}. [{kind}/{tier}] engine={eng:<9} {dur:>5}s {len(body):>5}c gate={'FAIL' if bad else 'PASS'}")

    free = sum(1 for r in rows if r["tier"] == "free")
    paid = len(rows) - free
    okc = sum(1 for r in rows if r["gate"] == "PASS")
    tfree = sum(r["sec"] for r in rows if r["tier"] == "free")
    tpaid = sum(r["sec"] for r in rows if r["tier"] == "paid")

    md = ["# ผลทดสอบ tier_route 70/30 (ปล่อยให้ระบบแบ่งงานเอง)", ""]
    md.append(f"- งาน: {len(rows)} (เบา {sum(1 for r in rows if r['kind']=='light')} · หนัก {sum(1 for r in rows if r['kind']=='heavy')})")
    md.append(f"- แบ่งได้: ฟรี {free} งาน / จ่ายเงิน {paid} งาน → สัดส่วนฟรี {free/len(rows)*100:.0f}%")
    md.append(f"- เวลารวม: ฟรี {tfree:.1f}s · จ่ายเงิน {tpaid:.1f}s")
    md.append(f"- ผ่าน gate_text: {okc}/{len(rows)}")
    md.append("")
    md.append("| # | ประเภท | งาน | tier | engine จริง | เวลา | chars | gate |")
    md.append("|---|---|---|---|---|---|---|---|")
    for r in rows:
        md.append(f"| {r['n']} | {r['kind']} | {r['text'][:38]} | {r['tier']} | {r['engine']} | {r['sec']}s | {r['chars']} | {r['gate']} |")
    pathlib.Path(a.out).write_text("\n".join(md) + "\n", encoding="utf-8")

    print(f"\nสรุป: ฟรี {free}/{len(rows)} ({free/len(rows)*100:.0f}%) · ผ่าน gate {okc}/{len(rows)} · ไฟล์ {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
