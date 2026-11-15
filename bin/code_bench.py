#!/usr/bin/env python3
"""code_bench.py — ทดสอบงานโค้ดแบบมีคำตอบถูกผิด (วัดเป็น % ผ่าน)
สร้างโจทย์ -> ส่งให้ engine เขียนโค้ด -> รัน assert จริง -> รายงาน % ที่ผ่าน
usage: python3 bin/code_bench.py [--tag flash] [--digest FILE]
"""
import argparse, json, pathlib, re, subprocess, sys, time

SH = pathlib.Path("/shared")
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from manual import load_manual
HOST_SH = "/root/hermes_shared"
HOST = "root@172.17.0.1"

import os
BRIEF = load_manual("") + """
CODE_TASK:
เขียนโค้ด Python 3 (ไลบรารีมาตรฐานเท่านั้น) ตอบเป็น code block เดียว:
1) roman_to_int(s: str) -> int  — แปลงเลขโรมัน (I,V,X,L,C,D,M) เป็น int, ตัวพิมพ์เล็กก็ได้, ถ้าแปลงกลับไม่ตรงให้ raise ValueError
2) merge_intervals(pairs: list[tuple[int,int]]) -> list[tuple[int,int]] — รวมช่วงที่ทับซ้อน, เรียงตามจุดเริ่ม
3) lru_sim(capacity: int, ops: list[tuple]) -> list — จำลอง LRU: คืน list ยาวเท่า ops โดย put คืน None, get คืนค่าที่เจอหรือ -1
ห้ามอธิบาย ห้ามใช้ typing ที่ไม่จำเป็น
"""

TESTS = r'''
import sys, importlib.util
spec = importlib.util.spec_from_file_location("m", sys.argv[1]); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
cases = [
 ("roman_to_int", [("XIV",14),("mcmxciii",1993),("IV",4),("XLII",42)]),
 ("merge_intervals", [([(1,3),(2,6),(8,10),(15,18)], [(1,6),(8,10),(15,18)]),
                      ([(1,4),(4,5)], [(1,5)]), ([], [])]),
 ("lru_sim", [((2,[("put",1,1),("put",2,2),("get",1),("put",3,3),("get",2),("put",4,4),("get",1),("get",3),("get",4)]), [None,None,1,None,-1,None,-1,3,4])]),
]
ok = bad = 0
for name, pairs in cases:
    fn = getattr(m, name, None)
    if fn is None:
        print(f"MISSING {name}"); bad += len(pairs); continue
    for args, exp in pairs:
        try:
            got = fn(*args) if isinstance(args, tuple) else fn(args)
            good = got == exp
        except Exception as e:
            got, good = f"ERROR {e}", False
        print(("OK   " if good else "FAIL ") + f"{name}{args} -> {got}" + ("" if good else f" exp {exp}"))
        ok += good; bad += (not good)
try:
    m.roman_to_int("IIII"); print("FAIL invalid not raised"); bad += 1
except ValueError: print("OK   invalid raises ValueError"); ok += 1
except Exception as e: print("FAIL wrong exception", e); bad += 1
tot = ok + bad
print(f"SCORE {ok}/{tot} = {ok/tot*100:.0f}%")
'''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="run")
    a = ap.parse_args()
    brief = SH / "tmp" / "codebench.brief.md"
    brief.write_text(BRIEF, encoding="utf-8")
    digest = SH / "tmp" / "codebench.digest.md"
    if not digest.is_file():
        digest.write_text("ไม่มีข้อมูลเพิ่ม ใช้ความรู้เรื่องอัลกอริทึม\n", encoding="utf-8")

    out = f"codebench_{a.tag}.md"
    payload = json.dumps({"op": "run", "args": {"script": "research.py",
                                                "argv": [f"{HOST_SH}/tmp/{brief.name}", f"{HOST_SH}/tmp/{digest.name}", f"{HOST_SH}/tests/{out}"]}})
    t0 = time.time()
    p = subprocess.run(["ssh", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=no", HOST, payload],
                       capture_output=True, text=True, timeout=900)
    dur = round(time.time() - t0, 1)
    try:
        d = json.loads(p.stdout.strip())
    except Exception:
        print("PARSE", p.stdout[:200]); return 1
    eng = (d.get("out") or "").split("engine=")[1].split(",")[0] if "engine=" in (d.get("out") or "") else "ERR"
    body = (SH / "tests" / out).read_text(encoding="utf-8") if (SH / "tests" / out).is_file() else ""
    m = re.search(r"```(?:python)?\n(.*?)```", body, re.S)
    if not m:
        print(f"[{a.tag}] engine={eng} {dur}s — ไม่พบ code block"); return 1
    code = pathlib.Path(f"/tmp/cb_{a.tag}.py"); code.write_text(m.group(1), encoding="utf-8")
    tp = pathlib.Path(f"/tmp/cb_{a.tag}_test.py"); tp.write_text(TESTS, encoding="utf-8")
    r = subprocess.run([sys.executable, str(tp), str(code)], capture_output=True, text=True)
    score = re.search(r"SCORE (\d+/\d+ = \d+%)", r.stdout)
    print(f"[{a.tag}] engine={eng} · {dur}s · {len(body)} chars · {score.group(1) if score else 'SCORE?'}")
    for line in r.stdout.splitlines():
        if line.startswith("FAIL") or line.startswith("MISSING"):
            print("   ", line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
