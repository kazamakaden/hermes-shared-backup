#!/usr/bin/env python3
"""fix_research_imports.py — รันบน HOST: เติม import ที่ขาดใน research.py (สาเหตุ: helper ใหม่ใช้ time)
usage: python3 /root/hermes_shared/bin/fix_research_imports.py [--apply] [--path FILE]
"""
import hashlib, pathlib, shutil, sys

P = pathlib.Path("/root/hermes_shared/bin/research.py")
if "--path" in sys.argv:
    P = pathlib.Path(sys.argv[sys.argv.index("--path") + 1])

OLD = "import json, os, subprocess, sys, pathlib"
NEW = "import json, os, subprocess, sys, pathlib, time"


def main():
    apply = "--apply" in sys.argv
    t = P.read_text(encoding="utf-8")
    if OLD not in t:
        if "import time" in t or ", time" in t.split("\n")[3]:
            print("SKIP: มี time อยู่แล้ว")
            return 1
        print("SKIP: ไม่พบบรรทัด import ที่คาดไว้")
        return 1
    t2 = t.replace(OLD, NEW, 1)
    import ast
    try:
        ast.parse(t2)
    except SyntaxError as e:
        print("FAIL: syntax จะพัง — ไม่เขียน:", e)
        return 2
    if not apply:
        print("--- dry-run: จะเพิ่ม 'time' ใน import")
        return 0
    shutil.copy2(P, P.with_suffix(".py.bak5"))
    P.write_text(t2, encoding="utf-8")
    print(f"OK · sha256={hashlib.sha256(P.read_bytes()).hexdigest()}")
    print("""
อัปเดต manifest:
chmod 600 /usr/local/sbin/host_exec.manifest && python3 -c "import hashlib,json,pathlib;mp=pathlib.Path('/usr/local/sbin/host_exec.manifest');rp=pathlib.Path('/root/hermes_shared/bin/research.py');d=json.loads(mp.read_text());d['research.py']=hashlib.sha256(rp.read_bytes()).hexdigest();mp.write_text(json.dumps(d,indent=1));print('manifest ->',d['research.py'])" && chmod 400 /usr/local/sbin/host_exec.manifest
""")
    return 0


if __name__ == "__main__":
    sys.exit(main())
