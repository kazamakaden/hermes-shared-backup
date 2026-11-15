#!/usr/bin/env python3
"""fix_compile.py — วงจรซ่อมโค้ดด้วย compiler: ส่ง error กลับให้ AI แก้ (สูงสุด N รอบ)
usage: python3 bin/fix_compile.py --crate /root/rustprod --file src/main.rs [--rounds 2]
เกณฑ์: จบเมื่อ `cargo check` ผ่าน หรือครบจำนวนรอบ
"""
import argparse, json, pathlib, re, subprocess, sys, time

SH = pathlib.Path("/shared"); HOST_SH = "/root/hermes_shared"; HOST = "root@172.17.0.1"


def cargo(crate, args):
    p = subprocess.run(["cargo"] + args, cwd=crate, capture_output=True, text=True, timeout=600)
    return p.returncode, (p.stderr or "") + (p.stdout or "")


def ask_fix(code, errs, out_name):
    brief = ("CODE_TASK:\nแก้ไฟล์ Rust ให้คอมไพล์ผ่าน (axum 0.7) โดยแก้เฉพาะที่ทำให้ error · "
             "คงชื่อฟังก์ชันและเทสต์เดิม · ห้าม use tower ระดับบนไฟล์ · ใช้ tokio::net::TcpListener + axum::serve\n\n"
             "=== ERRORS ===\n" + errs[:4000] + "\n\n=== CODE ===\n" + code)
    (SH / "tmp" / "fixc.brief.md").write_text(brief, encoding="utf-8")
    (SH / "tmp" / "fixc.digest.md").write_text("ไม่มีข้อมูลเพิ่ม\n", encoding="utf-8")
    payload = json.dumps({"op": "run", "args": {"script": "research.py",
                         "argv": [f"{HOST_SH}/tmp/fixc.brief.md", f"{HOST_SH}/tmp/fixc.digest.md", f"{HOST_SH}/tests/{out_name}"]}})
    subprocess.run(["ssh", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=no", HOST, payload],
                   capture_output=True, text=True, timeout=600)
    t = (SH / "tests" / out_name).read_text(encoding="utf-8")
    b = re.findall(r"```(?:rust)?\n(.*?)(?:```|$)", t, re.S)
    return "\n".join(b) if b else t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--crate", required=True)
    ap.add_argument("--file", default="src/main.rs")
    ap.add_argument("--rounds", type=int, default=2)
    a = ap.parse_args()
    path = pathlib.Path(a.crate) / a.file
    for r in range(1, a.rounds + 1):
        rc, log = cargo(a.crate, ["check"])
        errs = "\n".join([l for l in log.splitlines() if l.startswith("error")][:15])
        if rc == 0:
            print(f"[รอบ {r}] cargo check ผ่าน"); break
        print(f"[รอบ {r}] error {len(errs.splitlines())} บรรทัด → ส่งซ่อม")
        path.write_text(ask_fix(path.read_text(encoding="utf-8"), errs, f"fixc_{r}.md"), encoding="utf-8")
    rc, _ = cargo(a.crate, ["check"])
    print("ผลสุดท้าย: cargo check", "PASS" if rc == 0 else "FAIL")
    return 0 if rc == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
