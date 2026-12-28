#!/usr/bin/env python3
"""hard_test4.py — LEVEL 4: เขียนโค้ดตามสเปกให้ผ่าน "เทสต์ซ่อน"
ต่างจาก L1-L3 (หาบั๊ก) ตรงที่ L4 วัด "สร้างของให้ถูก" → ตรวจด้วยการรันโค้ดจริง ไม่ใช่ keyword
usage: python3 bin/hard_test4.py [reps] [engine ...]
"""
import sys, re, json, subprocess, tempfile, pathlib, time, datetime, statistics
sys.path.insert(0, "/root/hermes_shared/bin")
import hard_test as H

SPEC = """ORDER:      level4-1
TO:         {seat}
JOB:        เขียนฟังก์ชัน fmt_duration(seconds) คืนสตริงเวลาแบบอ่านง่าย
DONE:       ผ่านเทสต์ซ่อน 10 เคส
FORMAT:     โค้ดใน ```python บล็อกเดียว ห้ามมีเทสต์ของตัวเอง
REPORT:     -

สเปก (ต้องทำตามเป๊ะ):
1) รับตัวเลข (int/float) ที่ >= 0 · ถ้าติดลบหรือไม่ใช่ตัวเลข → raise ValueError
2) ปัดเศษวินาทีลง (floor) ก่อนจัดรูปแบบ
3) seconds < 60        -> "{n}s"                 เช่น 0 -> "0s", 45 -> "45s"
4) 60 <= seconds < 3600 -> "{m}m" ถ้าเศษวินาทีเป็น 0, ไม่งั้น "{m}m {s}s"   เช่น 60 -> "1m", 90 -> "1m 30s"
5) seconds >= 3600      -> "{h}h" ถ้าเศษนาทีเป็น 0, ไม่งั้น "{h}h {m}m"   (ไม่ต้องแสดงวินาที)  เช่น 3600 -> "1h", 5400 -> "1h 30m", 3661 -> "1h 1m"
6) ห้าม import ไลบรารีภายนอก ใช้ stdlib ได้
7) ชื่อฟังก์ชันต้องเป็น fmt_duration เท่านั้น

ตอบเป็นโค้ดไฟล์เดียว ไม่มีคำอธิบาย"""

TESTS = [
    (0, "0s"), (45, "45s"), (59, "59s"), (60, "1m"), (90, "1m 30s"),
    (3600, "1h"), (5400, "1h 30m"), (3661, "1h 1m"), (86399, "23h 59m"), (1.9, "1s"),
]

def run_tests(code: str):
    """คืน (passed, total, detail) โดยรันเทสต์ซ่อนบนโค้ดที่โมเดลให้"""
    ok, detail = 0, []
    ns = {}
    try:
        exec(compile(code, "<model>", "exec"), ns)
    except Exception as e:
        return 0, len(TESTS) + 1, [f"import error: {type(e).__name__}: {e}"]
    fn = ns.get("fmt_duration")
    if not callable(fn):
        return 0, len(TESTS) + 1, ["ไม่มีฟังก์ชัน fmt_duration"]
    for val, want in TESTS:
        try:
            got = fn(val)
            good = (got == want)
        except Exception as e:
            got, good = f"raise {type(e).__name__}", False
        ok += 1 if good else 0
        if not good:
            detail.append(f"{val!r} -> {got!r} (ต้องได้ {want!r})")
    # เคสติดลบ
    try:
        fn(-1); good = False; got = "ไม่ raise"
    except ValueError:
        good = True
    except Exception as e:
        good, got = False, f"raise {type(e).__name__}"
    ok += 1 if good else 0
    if not good:
        detail.append(f"-1 -> {got} (ต้อง raise ValueError)")
    return ok, len(TESTS) + 1, detail

def extract(txt: str) -> str:
    blocks = re.findall(r"```(?:python)?\n(.*?)```", txt, re.S)
    if blocks:
        return max(blocks, key=len)
    # เผื่อโมเดลตอบโค้ดดิบ
    return txt if "def fmt_duration" in txt else ""

def main():
    args = sys.argv[1:]
    reps = int(args[0]) if args and args[0].isdigit() else 1
    engines = args[1:] if args and args[0].isdigit() else (args or ["GROQ", "WORKER/dsh", "ADVISOR/dsh-pro"])
    rows, t0 = [], time.time()
    for seat in engines:
        prompt = SPEC.replace("{seat}", seat)
        for i in range(reps):
            txt, wall = H.call(seat, prompt)
            code = extract(txt)
            if code:
                passed, total, detail = run_tests(code)
            else:
                passed, total, detail = 0, len(TESTS) + 1, ["ไม่พบโค้ดในคำตอบ"]
            rows.append({"seat": seat, "rep": i + 1, "wall": wall, "passed": passed,
                         "total": total, "chars": len(txt), "detail": detail,
                         "has_code": bool(code)})
            print(f"{seat:16s} rep{i+1} {passed}/{total} {'PASS' if passed == total else 'FAIL'} {wall:5.1f}s {len(txt):5d}ch"
                  + ("" if passed == total else " · " + "; ".join(detail[:2])[:90]))
    stamp = (datetime.datetime.now(datetime.UTC) + datetime.timedelta(hours=7)).strftime("%Y%m%d-%H%M%S")
    out = [f"# LEVEL 4 — เขียนโค้ดตามสเปก + เทสต์ซ่อน ({reps} รอบ/engine)\n\n**เวลา:** {stamp} ICT · **ผู้สั่ง:** Kamin · **ค่าใช้จ่าย:** $0\n",
           "**งาน:** `fmt_duration(seconds)` ตามสเปก 7 ข้อ · **ตรวจ:** รันเทสต์ซ่อน 11 เคสบนโค้ดจริง (ไม่ใช่ keyword)\n",
           "**ต่างจาก Level 1-3:** L1-L3 = หาบั๊ก (อ่าน) · **L4 = สร้างของให้ถูก (เขียน)**\n\n---\n\n## ผลรายรอบ\n\n| Seat | รอบ | ผ่าน | เวลา | chars | หมายเหตุ |\n|---|---|---|---|---|---|\n"]
    for r in rows:
        note = "ok" if r["passed"] == r["total"] else "; ".join(r["detail"])[:60]
        out.append(f"| {r['seat']} | {r['rep']} | {r['passed']}/{r['total']} | {r['wall']:.1f}s | {r['chars']} | {note} |\n")
    out.append("\n## สรุป\n\n| Seat | ผ่านเทสต์ซ่อน | เวลาเฉลี่ย |\n|---|---|---|\n")
    smy = []
    for seat in engines:
        rs = [r for r in rows if r["seat"] == seat]
        rate = sum(r["passed"] for r in rs) / sum(r["total"] for r in rs) * 100
        avg = statistics.mean(r["wall"] for r in rs)
        smy.append((seat, rate, avg))
        out.append(f"| {seat} | {rate:.0f}% | {avg:.1f}s |\n")
    out.append(f"\n**รวมเวลา:** {time.time()-t0:.0f}s\n")
    p = H.BASE / f"logs/hard_level4_{stamp}.md"
    p.write_text("".join(out), encoding="utf-8")
    print("\n=== สรุป ===")
    for seat, rate, avg in smy:
        print(f"{seat:16s} {rate:5.0f}%  avg {avg:.1f}s")
    print("LOG:", p, p.stat().st_size, "bytes")

if __name__ == "__main__":
    main()
