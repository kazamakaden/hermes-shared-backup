#!/usr/bin/env python3
"""gen_code.py — สั่ง AI เขียนโค้ดโดยแนบ "มาตรฐานโปรเจกต์" ให้อ่านก่อนเสมอ
usage: python3 bin/gen_code.py --task-file task.md [--spec spec/RUST_TS_STACK.md] [--out tests/gen.md]
ขั้นตอน: brief = SPEC + task (มี CODE_TASK: อยู่แล้ว) -> research.py -> บันทึกผล
"""
import argparse, json, pathlib, subprocess, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from manual import load_manual, guess

SH = pathlib.Path("/shared") if pathlib.Path("/shared").is_dir() else pathlib.Path("/root/hermes_shared")
HOST_SH = "/root/hermes_shared"
HOST = "root@172.17.0.1"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--task-file", required=True)
    ap.add_argument("--spec", default=str(SH / "spec" / "RUST_TS_STACK.md"))
    ap.add_argument("--out", default="gen_out.md")
    ap.add_argument("--lang", default="", help="ภาษาเป้าหมาย (ถ้าไม่ระบุจะเดาจากงาน)")
    a = ap.parse_args()

    task = pathlib.Path(a.task_file).read_text(encoding="utf-8")
    lang = a.lang or guess(task)
    spec = load_manual(lang, extra_specs=(a.spec,) if a.spec else ())
    if not spec:
        spec_p = pathlib.Path(a.spec) if a.spec else pathlib.Path("")
        spec = spec_p.read_text(encoding="utf-8") if spec_p.is_file() else ""
    if not task.startswith("CODE_TASK:"):
        task = "CODE_TASK:\n" + task

    brief = SH / "tmp" / "gen.brief.md"
    brief.write_text("=== มาตรฐานโปรเจกต์ (ต้องทำตามทุกข้อ) ===\n" + spec + "\n\n=== งาน ===\n" + task, encoding="utf-8")
    digest = SH / "tmp" / "gen.digest.md"
    digest.write_text("ไม่มีข้อมูลเพิ่ม — ใช้มาตรฐานโปรเจกต์และความรู้เรื่อง stack นี้\n", encoding="utf-8")

    payload = json.dumps({"op": "run", "args": {"script": "research.py",
                                                "argv": [f"{HOST_SH}/tmp/gen.brief.md", f"{HOST_SH}/tmp/gen.digest.md", f"{HOST_SH}/tests/{a.out}"]}})
    t0 = time.time()
    p = subprocess.run(["ssh", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=no", HOST, payload],
                       capture_output=True, text=True, timeout=900)
    dur = round(time.time() - t0, 1)
    try:
        d = json.loads(p.stdout.strip())
    except Exception:
        print("PARSE:", p.stdout[:200]); return 1
    eng = (d.get("out") or "").split("engine=")[1].split(",")[0] if "engine=" in (d.get("out") or "") else "ERR"
    out = SH / "tests" / a.out
    body = out.read_text(encoding="utf-8") if out.is_file() else ""
    tin = int((len(spec) + len(task) + 200) / 3.5); tout = int(len(body) / 3.5)
    cost = tin * 0.15 / 1e6 + tout * 0.60 / 1e6
    print(f"engine={eng} · {dur}s · {len(body)} chars · tokens≈{tin+tout} · ${cost:.5f}")
    subprocess.run([sys.executable, str(SH / "bin" / "usage_log.py"), "--kind", "code", "--engine", eng,
                    "--in", str(tin), "--out", str(tout), "--gate", "n/a",
                    "--note", f"lang={lang} spec={len(spec)}b"], capture_output=True, text=True)
    print(f"→ {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
