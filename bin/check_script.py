#!/usr/bin/env python3
"""check_script.py — วัดว่าโค้ดที่ AI เขียน "ทำตามสคริปต์" กี่ %
usage: python3 bin/check_script.py --contract spec/contracts/<name>.json --src <dir|file>
contract ตัวอย่าง:
{
  "lang": "rust",
  "files": ["src/main.rs"],
  "symbols": ["list_tasks", "create_task", "get_task"],
  "min_tests": 3,
  "must_compile": true
}
วัด 4 หมวด: ไฟล์ครบ / symbol ครบ / เทสต์ขั้นต่ำ / ไม่ละเมิด HOUSE_RULES
exit 0 = ≥90%
"""
import argparse, json, pathlib, re, subprocess, sys

SH = pathlib.Path("/shared") if pathlib.Path("/shared").is_dir() else pathlib.Path("/root/hermes_shared")


def gather(src):
    p = pathlib.Path(src)
    if p.is_file():
        return {p.name: p.read_text(encoding="utf-8", errors="replace")}
    out = {}
    for f in p.rglob("*"):
        if f.is_file() and f.suffix in {".rs", ".ts", ".tsx", ".js", ".py", ".php"} and "target" not in f.parts and "node_modules" not in f.parts:
            out[str(f.relative_to(p))] = f.read_text(encoding="utf-8", errors="replace")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--contract", required=True)
    ap.add_argument("--src", required=True)
    a = ap.parse_args()
    c = json.loads(pathlib.Path(a.contract).read_text(encoding="utf-8"))
    files = gather(a.src)
    blob = "\n".join(files.values())

    checks = []

    # 1) ไฟล์ครบ
    want = c.get("files", [])
    have = set(files.keys()) | {pathlib.Path(k).name for k in files}
    got = [f for f in want if f in have or pathlib.Path(f).name in have]
    checks.append(("ไฟล์ครบ", len(got), len(want), want and len(got) == len(want)))

    # 2) symbol ครบ
    syms = c.get("symbols", [])
    found = [s for s in syms if re.search(rf"\b{re.escape(s)}\b", blob)]
    checks.append(("ชื่อฟังก์ชันครบ", len(found), len(syms), syms and len(found) == len(syms)))

    # 3) เทสต์ขั้นต่ำ
    mt = c.get("min_tests", 0)
    if c.get("lang") == "rust":
        nt = len(re.findall(r"#\[(?:tokio::)?test\]", blob))
    elif c.get("lang") in ("python",):
        nt = len(re.findall(r"^\s*def test_", blob, re.M))
    else:
        nt = len(re.findall(r"\b(it|test)\(", blob))
    checks.append((f"เทสต์ ≥{mt}", nt, mt, mt == 0 or nt >= mt))

    # 4) ไม่ละเมิด HOUSE_RULES
    r = subprocess.run([sys.executable, str(SH / "bin" / "check_manual.py"), a.src], capture_output=True, text=True)
    checks.append(("ไม่ละเมิด HOUSE_RULES", 0 if r.returncode == 0 else 1, 0, r.returncode == 0))

    score = sum(1 for _, _, _, ok in checks if ok) / len(checks) * 100
    print(f"{'หมวด':<26}{'ได้':>8}{'ต้อง':>8}   ผล")
    for name, gotv, wantv, ok in checks:
        print(f"{name:<26}{gotv:>8}{wantv:>8}   {'OK' if ok else 'FAIL'}")
    print(f"\nความสอดคล้องสคริปต์: {score:.0f}%")
    if r.returncode != 0:
        print(r.stdout.strip().splitlines()[0][:100])
    return 0 if score >= 90 else 1


if __name__ == "__main__":
    sys.exit(main())
