#!/usr/bin/env python3
"""diag_engines.py — หาว่า engine ล้มเพราะอะไร: ขนาด prompt? เวลา? สุ่ม?
รันจากคอนเทนเนอร์ (ใช้ bridge ที่มีอยู่ ไม่ต้องแก้ host)
usage: python3 bin/diag_engines.py [--rounds 2] [--sizes 200,5000,25000]
ผล: ตาราง engine ที่ใช้จริง + เวลา + ขนาดผล + gate_text verdict
"""
import argparse, json, pathlib, subprocess, sys, time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from gate_text import degenerate

HOST = "root@172.17.0.1"
SH = pathlib.Path("/shared")
HOST_SH = "/root/hermes_shared"


def call(tag):
    payload = json.dumps({"op": "run", "args": {"script": "research.py", "argv": [
        f"{HOST_SH}/tmp/dg_{tag}.brief.md", f"{HOST_SH}/tmp/dg_{tag}.digest.md", f"{HOST_SH}/tmp/dg_{tag}.out.md"]}})
    out_f = SH / "tmp" / f"dg_{tag}.out.md"
    if out_f.exists():
        out_f.rename(str(out_f) + ".old")   # กันอ่านไฟล์เก่ามาหลอกตัวเอง
    t0 = time.time()
    pr = subprocess.run(["ssh", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=no", HOST, payload],
                        capture_output=True, text=True, timeout=600)
    dur = round(time.time() - t0, 1)
    try:
        d = json.loads(pr.stdout.strip())
        if d.get("ok") is False:
            return dict(tag=tag, engine="BRIDGE-ERR", sec=dur, chars=0,
                        bad="bridge ปฏิเสธ: " + str(d.get("error"))[:90], err="")
        out, err = d.get("out", ""), d.get("err", "")
    except Exception:
        out, err = pr.stdout, pr.stderr
    engine = out.split("engine=")[1].split(",")[0] if "engine=" in out else "?"
    f = SH / "tmp" / f"dg_{tag}.out.md"
    body = f.read_text(encoding="utf-8") if f.is_file() else ""
    bad = degenerate(body) if body else ["ไม่มีไฟล์ผล"]
    return dict(tag=tag, engine=engine, sec=dur, chars=len(body), bad=", ".join(bad)[:90],
                err=err.replace("\n", " | ")[:120])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rounds", type=int, default=2)
    ap.add_argument("--sizes", default="200,5000,25000")
    a = ap.parse_args()
    sizes = [int(x) for x in a.sizes.split(",")]
    filler = ("ข้อมูลทดสอบ: ตัวเลข 41.3 และ 58.7 และ 2033 ปรากฏในแหล่งนี้. " * 400)
    rows = []
    for size in sizes:
        for r in range(a.rounds):
            tag = f"s{size}r{r}"
            (SH / "tmp" / f"dg_{tag}.brief.md").write_text(
                "สรุปสั้น ๆ 3 บรรทัดจากแหล่งข้อมูลนี้ ใช้เฉพาะตัวเลขที่มีในแหล่ง\n", encoding="utf-8")
            (SH / "tmp" / f"dg_{tag}.digest.md").write_text(filler[:size], encoding="utf-8")
            row = call(tag)
            row["size"] = size
            rows.append(row)
            print(f"size={size:<6} round={r} engine={row['engine']:<10} {row['sec']:>6}s "
                  f"chars={row['chars']:<6} bad={row['bad'] or '-'} err={row['err'] or '-'}")
    print("\nสรุปตามขนาด:")
    for size in sizes:
        sub = [x for x in rows if x["size"] == size]
        ok = [x for x in sub if not x["bad"]]
        print(f"  {size:>6} chars: สำเร็จ {len(ok)}/{len(sub)} · engine={sorted({x['engine'] for x in sub})} "
              f"· เวลาเฉลี่ย {round(sum(x['sec'] for x in sub)/len(sub),1)}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
