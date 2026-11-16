#!/usr/bin/env python3
"""fix_py.py — วงจรซ่อมโค้ด Python ด้วยเทสต์จริง (smoke -> ป้อน error กลับ -> smoke)
ต่างจาก fix_compile.py ที่ทำงานกับ Rust/cargo: ตัวนี้ใช้ชุดเคส JSON และ engine ฟรีผ่าน bridge
usage: python3 bin/fix_py.py --src out/model.py --cases bench/cases/parse_duration.json [--rounds 2]
เกณฑ์: จบเมื่อ smoke ผ่านทุกเคส หรือครบจำนวนรอบ · ไม่เรียก engine ที่ติด dead list
"""
import argparse, json, pathlib, re, subprocess, sys, time

SH = pathlib.Path("/shared") if pathlib.Path("/shared").is_dir() else pathlib.Path("/root/hermes_shared")
HOST_SH = "/root/hermes_shared"
HOST = "root@172.17.0.1"


def smoke(path, cases):
    r = subprocess.run([sys.executable, str(SH / "bin" / "code_smoke.py"), str(path), "--cases", str(cases)],
                       capture_output=True, text=True, timeout=120)
    return r.returncode == 0, (r.stdout or "").strip()


def ask_repair(code, err, cases_txt, tag):
    brief = SH / "tmp" / f"fix_{tag}.brief.md"
    digest = SH / "tmp" / f"fix_{tag}.digest.md"
    out = SH / "tmp" / f"fix_{tag}.out.md"
    brief.write_text("CODE_TASK:\nซ่อมโค้ด Python ด้านล่างให้ผ่านเทสต์ทั้งหมด "
                     "ตอบเป็น code block เดียว (```python) ห้ามอธิบาย ห้ามเพิ่มเทสต์\n"
                     f"=== ข้อผิดพลาดที่รันแล้วพบ ===\n{err[:1200]}\n=== โค้ดเดิม ===\n{code}",
                     encoding="utf-8")
    digest.write_text(cases_txt, encoding="utf-8")
    payload = json.dumps({"op": "run", "args": {"script": "research.py", "argv": [
        f"{HOST_SH}/tmp/{brief.name}", f"{HOST_SH}/tmp/{digest.name}", f"{HOST_SH}/tmp/{out.name}"]}})
    p = subprocess.run(["ssh", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=no", HOST, payload],
                       capture_output=True, text=True, timeout=600)
    if not out.is_file():
        return None, "engine ไม่ตอบ"
    blocks = re.findall(r"```(?:python|py)?\n(.*?)```", out.read_text(encoding="utf-8"), re.S)
    new = next((b for b in blocks if "def " in b), "")
    return (new or None), (p.stdout or "")[:120]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--cases", required=True)
    ap.add_argument("--rounds", type=int, default=2)
    a = ap.parse_args()
    src = pathlib.Path(a.src)
    cases_txt = "=== ชุดเคสที่ต้องผ่าน ===\n" + "\n".join(
        f"{c.get('arg')!r} -> {c.get('want') if 'want' in c else 'ต้อง raise ' + c['raises']}"
        for c in json.loads(pathlib.Path(a.cases).read_text(encoding="utf-8"))["cases"])
    ok, out = smoke(src, a.cases)
    print(f"[round 0] {out.splitlines()[0] if out else 'ไม่ตอบ'}")
    if ok:
        print("ผล: ผ่านแล้ว ไม่ต้องซ่อม")
        return 0
    for i in range(1, a.rounds + 1):
        t0 = time.time()
        code = src.read_text(encoding="utf-8")
        new, info = ask_repair(code, out, cases_txt, f"{src.stem}_{i}")
        if not new:
            print(f"[round {i}] ซ่อมไม่ได้: {info}")
            return 1
        bak = src.with_suffix(".bak")
        if not bak.exists():
            bak.write_text(code, encoding="utf-8")
        src.write_text(new, encoding="utf-8")
        ok, out = smoke(src, a.cases)
        print(f"[round {i}] {out.splitlines()[0] if out else 'ไม่ตอบ'} · {round(time.time()-t0,1)}s"
              + ("" if ok else "\n" + out))
        if ok:
            print(f"ผล: ผ่านหลังซ่อม {i} รอบ (สำรองเดิมไว้ที่ {bak.name})")
            return 0
    print("ผล: ยังไม่ผ่านหลังครบรอบ")
    return 1


if __name__ == "__main__":
    sys.exit(main())
