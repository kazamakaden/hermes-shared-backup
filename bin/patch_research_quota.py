#!/usr/bin/env python3
"""patch_research_quota.py — รันบน HOST (root): ให้ research.py เคารพไฟล์ตัดโควตา
เพิ่มความสามารถ: ก่อนเรียก engine ใด ๆ อ่าน /root/hermes_shared/growth/quota/skip.txt
ถ้าชื่อ engine อยู่ในไฟล์ = ข้ามทันที (ไม่ยิง API เสียโควตา/เสียเงิน)
ทำต่อจาก patch_research_engines.py (chain gemini -> groq -> deepseek)
usage: python3 /root/hermes_shared/bin/patch_research_quota.py [--apply] [--path FILE]
"""
import hashlib, pathlib, shutil, sys

P = pathlib.Path("/root/hermes_shared/bin/research.py")
if "--path" in sys.argv:
    P = pathlib.Path(sys.argv[sys.argv.index("--path") + 1])

OLD = """    errors = []
    for name, fn in ENGINES:
        try:"""
NEW = """    # เคารพไฟล์ตัดโควตา: engine ที่ถึงเพดานแล้วให้ข้าม (ไม่ยิง API)
    skip = set()
    skip_f = pathlib.Path("/root/hermes_shared/growth/quota/skip.txt")
    if skip_f.is_file():
        skip = {ln.strip() for ln in skip_f.read_text(encoding="utf-8").splitlines() if ln.strip()}

    errors = []
    for name, fn in ENGINES:
        if name in skip:
            print(f"{name} skipped (โควตาตัด)", file=sys.stderr)
            errors.append(f"{name}: skipped (quota)")
            continue
        try:"""


def main():
    apply = "--apply" in sys.argv
    t = P.read_text(encoding="utf-8")
    if OLD not in t:
        print("SKIP: ไม่พบจุดเชื่อม (อาจถูกแก้แล้ว)")
        return 1
    t2 = t.replace(OLD, NEW)
    import ast
    try:
        ast.parse(t2)
    except SyntaxError as e:
        print("FAIL: syntax จะพัง — ไม่เขียน:", e)
        return 2
    if not apply:
        print("--- dry-run (syntax ผ่าน): จะเพิ่มการอ่าน skip.txt ก่อนเรียก engine")
        return 0
    shutil.copy2(P, P.with_suffix(".py.bak2"))
    P.write_text(t2, encoding="utf-8")
    print(f"OK · sha256={hashlib.sha256(P.read_bytes()).hexdigest()}")
    print("""
อัปเดต manifest:
chmod 600 /usr/local/sbin/host_exec.manifest
python3 - <<'PY'
import hashlib, json, pathlib
m = pathlib.Path("/usr/local/sbin/host_exec.manifest")
p = pathlib.Path("/root/hermes_shared/bin/research.py")
d = json.loads(m.read_text(encoding="utf-8"))
d["research.py"] = hashlib.sha256(p.read_bytes()).hexdigest()
m.write_text(json.dumps(d, indent=1), encoding="utf-8")
print("manifest updated:", d["research.py"])
PY
chmod 400 /usr/local/sbin/host_exec.manifest
""")
    return 0


if __name__ == "__main__":
    sys.exit(main())
