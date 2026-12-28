#!/usr/bin/env python3
"""fix_effort_type.py — รันบน HOST: แก้ให้ reasoning_effort ส่งเป็น "low"|"high"|"max"
สาเหตุ: DeepSeek API รับ reasoning_effort เป็น "low"|"high"|"max" (ไม่รับตัวเลข) และ thinking เปิดเป็นค่าเริ่มต้นที่ high
so: effort.txt = low | high | max  (หรือ 1 = low, 50 = high, 100 = max)
usage: python3 /root/hermes_shared/bin/fix_effort_type.py [--apply] [--path FILE]
"""
import hashlib, pathlib, shutil, sys

P = pathlib.Path("/root/hermes_shared/bin/research.py")
if "--path" in sys.argv:
    P = pathlib.Path(sys.argv[sys.argv.index("--path") + 1])

OLD = '''    if ef.is_file():
        raw = ef.read_text(encoding="utf-8").strip().lower()
        if raw.isdigit():
            eff = int(raw)'''
NEW = '''    if ef.is_file():
        raw = ef.read_text(encoding="utf-8").strip().lower()
        if raw.isdigit():
            n = int(raw)
            eff = "low" if n < 50 else ("max" if n >= 100 else "high")
        elif raw in ("low", "high", "max"):
            eff = raw'''


def main():
    apply = "--apply" in sys.argv
    t = P.read_text(encoding="utf-8")
    if OLD not in t:
        print("SKIP: ไม่พบบล็อก effort แบบเดิม (อาจแก้แล้ว)")
        return 1
    t2 = t.replace(OLD, NEW)
    import ast
    try:
        ast.parse(t2)
    except SyntaxError as e:
        print("FAIL: syntax จะพัง — ไม่เขียน:", e)
        return 2
    if not apply:
        print("--- dry-run: effort.txt รับ low|high|max (1=low, 50=high, 100=max)")
        return 0
    shutil.copy2(P, P.with_suffix(".py.bak6"))
    P.write_text(t2, encoding="utf-8")
    print(f"OK · sha256={hashlib.sha256(P.read_bytes()).hexdigest()}")
    print("""
อัปเดต manifest:
chmod 600 /usr/local/sbin/host_exec.manifest && python3 -c "import hashlib,json,pathlib;mp=pathlib.Path('/usr/local/sbin/host_exec.manifest');rp=pathlib.Path('/root/hermes_shared/bin/research.py');d=json.loads(mp.read_text());d['research.py']=hashlib.sha256(rp.read_bytes()).hexdigest();mp.write_text(json.dumps(d,indent=1));print('manifest ->',d['research.py'])" && chmod 400 /usr/local/sbin/host_exec.manifest
""")
    return 0


if __name__ == "__main__":
    sys.exit(main())
