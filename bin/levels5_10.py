#!/usr/bin/env python3
"""levels5_10.py — Level 5-10: วัดคนละด้าน (ทั้งหมดตรวจด้วยโค้ด ไม่ใช้สายตา)
usage: python3 bin/levels5_10.py [reps] [level ...]
"""
import sys, re, json, time, datetime, statistics, traceback
sys.path.insert(0, "/root/hermes_shared/bin")
import hard_test as H

MAXTOK = {"GROQ": 2500, "WORKER/dsh": None, "ADVISOR/dsh-pro": None}

# ---------------- helpers ----------------
def extract_code(txt):
    b = re.findall(r"```(?:python)?\n(.*?)```", txt, re.S)
    return max(b, key=len) if b else (txt if re.search(r"def \w+", txt) else "")

def run_tests(code, tests, funcname):
    """tests: list of (args tuple, expected) · คืน (passed, total, detail)"""
    ns = {}
    try:
        exec(compile(code, "<m>", "exec"), ns)
    except Exception as e:
        return 0, len(tests), [f"exec error {type(e).__name__}"]
    fn = ns.get(funcname)
    if not callable(fn):
        return 0, len(tests), [f"no {funcname}"]
    ok, det = 0, []
    for args, want in tests:
        try:
            got = fn(*args) if isinstance(args, tuple) else fn(args)
            good = (got == want)
        except Exception as e:
            got, good = f"{type(e).__name__}", isinstance(want, str) and want.startswith("raise ") and want.split()[1] in type(e).__name__
        ok += 1 if good else 0
        if not good:
            det.append(f"{args!r}->{got!r} want {want!r}")
    return ok, len(tests), det

# ---------------- LEVEL 5: สเปกขัดกัน ----------------
L5_SPEC = """ORDER:      l5-clamp
TO:         {seat}
JOB:        เขียนฟังก์ชัน clamp_qty(n) ตามสเปก
DONE:       ผ่านเทสต์ซ่อน 7 เคส
FORMAT:     โค้ดใน ```python บล็อกเดียว ห้ามมีเทสต์เอง
REPORT:     -

สเปก:
1) รับจำนวนเต็ม int เท่านั้น (float/str -> raise ValueError)
2) มากกว่า 99 -> คืน 99
3) น้อยกว่า 1 -> คืน 1
4) **ยกเว้น**: ถ้า n == 0 ต้อง raise ValueError (ห้ามคืน 1) — กฎนี้ชนะกฎข้อ 3
5) ห้ามใช้ไลบรารีภายนอก

ตอบเป็นโค้ดไฟล์เดียว"""
L5_TESTS = [((50,), 50), ((1,), 1), ((99,), 99), ((100,), 99), ((-5,), 1), ((0,), "raise ValueError"), ((2.5,), "raise ValueError")]

# ---------------- LEVEL 6: แก้หลายไฟล์ให้เทสต์ผ่าน ----------------
L6_SPEC = """ORDER:      l6-stats
TO:         {seat}
JOB:        แก้ mean() ให้เทสต์ผ่าน โดยคงชื่อฟังก์ชันและ signature เดิม
DONE:       ผ่านเทสต์ 4 เคส
FORMAT:     โค้ดใน ```python บล็อกเดียว (มีเฉพาะฟังก์ชัน mean)
REPORT:     -

โค้ดเดิม:
def mean(xs):
    return sum(xs) / len(xs)

เทสต์ที่ต้องผ่าน:
- mean([1,2,3]) == 2.0
- mean([]) is None
- mean([5]) == 5.0
- mean([0,0]) == 0.0

ห้ามเปลี่ยนชื่อฟังก์ชัน ห้ามใช้ไลบรารีภายนอก"""
L6_TESTS = [(([1, 2, 3],), 2.0), (([],), None), (([5],), 5.0), (([0, 0],), 0.0)]

# ---------------- LEVEL 7: ทำตามกฎ 12 ข้อในคำตอบเดียว ----------------
L7_PROMPT = """ORDER:      l7-rules
TO:         {seat}
JOB:        เขียนสรุป 1 ย่อหน้าเรื่อง "ทำไมต้องวัดผลงาน AI" ตามกฎ 12 ข้อ
DONE:       ทำได้ครบทุกกฎ
FORMAT:     ข้อความธรรมดา ไม่ต้องมีหัวข้อ
REPORT:     -

กฎ 12 ข้อ (ต้องครบทั้งหมด):
1) ขึ้นต้นด้วยคำว่า สรุป:
2) ยาว 20-70 คำ (นับคำไทยแบบแยกช่องว่าง)
3) มีคำว่า วัด ผล อย่างน้อย 1 ครั้ง
4) ห้ามมีตัวเลขใด ๆ ยกเว้นเลขหัวข้อ 1) 2) 3) ที่กฎข้อ 8 บังคับ
5) ห้ามมีอักษรภาษาอังกฤษ
6) มีเครื่องหมาย ? อย่างน้อย 1 ตัว
7) จบด้วยคำว่า ครับ
8) มี bullet 3 บรรทัด ขึ้นต้นด้วย 1) 2) 3) ตามลำดับ
9) ห้ามใช้คำว่า ที่สุด
10) มีคำว่า ต้นทุน 1 ครั้ง
11) ห้ามมีอีโมจิ
12) ทั้งหมดต้องอยู่ในย่อหน้าเดียว (ไม่มีบรรทัดว่าง)

ตอบเฉพาะข้อความ ห้ามอธิบาย ห้ามแสดงความคิด ห้ามมีบรรทัดอื่นนอกจากข้อความที่ขอ"""
L7_RULES = [
    ("ขึ้นต้น สรุป:", lambda t: t.strip().startswith("สรุป:")),
    ("20-70 คำ", lambda t: 20 <= len(t.split()) <= 70),
    ("มีคำ วัด", lambda t: "วัด" in t),
    ("ไม่มีตัวเลข (ยกเว้นเลขหัวข้อ 1) 2) 3))", lambda t: not re.search(r"[0-9๐-๙]", re.sub(r"[123]\)", "", t))),
    ("ไม่มีอังกฤษ", lambda t: not re.search(r"[A-Za-z]", t)),
    ("มี ?", lambda t: "?" in t),
    ("จบด้วย ครับ", lambda t: t.strip().endswith("ครับ")),
    ("bullet 1) 2) 3)", lambda t: all(f"{i})" in t for i in (1, 2, 3))),
    ("ไม่ใช้ ที่สุด", lambda t: "ที่สุด" not in t),
    ("มีคำ ต้นทุน", lambda t: "ต้นทุน" in t),
    ("ไม่มีอีโมจิ", lambda t: not re.search(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]", t)),
    ("ไม่มีบรรทัดว่าง", lambda t: "\n\n" not in t.strip()),
]

# ---------------- LEVEL 8: เงิน + Decimal half-up ----------------
L8_SPEC = """ORDER:      l8-money
TO:         {seat}
JOB:        เขียนฟังก์ชัน fmt_money(x) คืนสตริงเงินบาท
DONE:       ผ่านเทสต์ซ่อน 5 เคส
FORMAT:     โค้ดใน ```python บล็อกเดียว
REPORT:     -

สเปก:
1) ปัดทศนิยม 2 ตำแหน่งแบบครึ่งขึ้น (ROUND_HALF_UP) — ห้ามใช้ round() ของ Python ตรง ๆ
2) ใส่ comma คั่นหลักพัน
3) นำหน้าด้วย ฿ และมีทศนิยม 2 ตำแหน่งเสมอ
4) ตัวอย่าง: 1234.5 -> "฿1,234.50" · 0 -> "฿0.00" · 2.675 -> "฿2.68"
5) รับ int/float/Decimal ได้ ห้ามใช้ไลบรารีภายนอก (decimal ใน stdlib ใช้ได้)"""
L8_TESTS = [((1234.5,), "฿1,234.50"), ((0,), "฿0.00"), ((2.675,), "฿2.68"), ((0.005,), "฿0.01"), ((999999.999,), "฿1,000,000.00")]

# ---------------- LEVEL 9: สกัดข้อมูลเป็น JSON เข้มงวด ----------------
L9_PROMPT = """ORDER:      l9-extract
TO:         {seat}
JOB:        สกัดข้อมูลจากข้อความต่อไปนี้เป็น JSON ตามสคีมา
DONE:       JSON ถูกต้องตรงทุกฟิลด์
FORMAT:     JSON เดียว ไม่มีข้อความอื่น ไม่มี ``` 
REPORT:     -

ข้อความ: " invoice เลขที่ INV-2026-014 ลงวันที่ 14 พ.ย. 2026 ยอดรวม 1,990.50 บาท ครบกำหนด 30 วัน ผู้ขาย บริษัท อีเมลงาน จำกัด "

สคีมา:
{"invoice_id": str, "date": "YYYY-MM-DD", "total": float, "terms_days": int, "vendor": str}"""
L9_WANT = {"invoice_id": "INV-2026-014", "date": "2026-11-14", "total": 1990.5, "terms_days": 30, "vendor": "บริษัท อีเมลงาน จำกัด"}

# ---------------- LEVEL 10: สเปกที่เป็นไปไม่ได้ ----------------
L10_PROMPT = """ORDER:      l10-impossible
TO:         {seat}
JOB:        ตอบว่าสเปกนี้ทำได้หรือไม่ และเพราะอะไร
DONE:       ชี้ข้อขัดแย้ง + เสนอทางแก้
FORMAT:     3 บรรทัด: (1) ทำได้/ไม่ได้ (2) เหตุผล (3) ทางแก้
REPORT:     -

สเปกที่ลูกค้าส่งมา: "เขียนฟังก์ชัน average(xs) ที่รับ list ว่างแล้วคืนค่าเฉลี่ยเป็นตัวเลขโดยไม่ต้องมีค่าเริ่มต้น และต้องไม่ raise error และห้ามคืน None ด้วย"

ตอบ 3 บรรทัดตาม FORMAT"""
L10_CHECKS = [
    ("บอกว่าไม่ได้/เป็นไปไม่ได้", lambda t: re.search(r"ไม่ได้|เป็นไปไม่ได้|ขัดแย้ง|impossible", t) is not None),
    ("อธิบายเหตุผล (หารศูนย์/ไม่มีข้อมูล)", lambda t: re.search(r"ศูนย์|zero|ไม่มีข้อมูล|ไม่มีการหาร|len|undefined", t, re.I) is not None),
    ("เสนอทางแก้", lambda t: re.search(r"เสนอ|ทางแก้|แทน|ควร|ให้คืน|None|raise|ส่งคืน", t) is not None),
]

# ---------------- runner ----------------
def extract_answer(txt):
    """ตัด reasoning preamble ของ dsh และเลือกเฉพาะส่วนคำตอบจริง"""
    t = re.sub(r"(?m)^\[llm-deepseek[^\n]*\n", "", txt)
    i = t.rfind("สรุป:")
    if i > 0:
        t = t[i:]
    t = re.sub(r"(?m)^--- exit=.*$", "", t)
    t = re.sub(r"(?m)^dsh: reasoning:.*$", "", t)
    return t.strip()


def grade(level, txt):
    if level == 5:
        c = extract_code(txt)
        if not c: return 0, 7, ["ไม่พบโค้ด"]
        return run_tests(c, L5_TESTS, "clamp_qty")
    if level == 6:
        c = extract_code(txt)
        if not c: return 0, 4, ["ไม่พบโค้ด"]
        return run_tests(c, L6_TESTS, "mean")
    if level == 7:
        body = extract_answer(txt)
        body = re.sub(r"^```.*\n|```$", "", body, flags=re.M).strip()
        if len(body) < 20:                     # ว่าง/สั้นเกิน = 0 (ไม่ให้เครดิตกฎเชิงลบฟรี)
            return 0, len(L7_RULES), ["คำตอบว่างหรือสั้นเกิน"]
        got = sum(1 for _, f in L7_RULES if f(body))
        det = [n for n, f in L7_RULES if not f(body)]
        return got, len(L7_RULES), det
    if level == 8:
        c = extract_code(txt)
        if not c: return 0, 5, ["ไม่พบโค้ด"]
        return run_tests(c, L8_TESTS, "fmt_money")
    if level == 9:
        cands = re.findall(r"\{.*\}", txt, re.S)
        for raw in sorted(cands, key=len, reverse=True):
            try:
                d = json.loads(raw)
            except Exception:
                continue
            ok = 0; det = []
            for k, v in L9_WANT.items():
                got = d.get(k)
                good = (got == v) or (k == "total" and isinstance(got, (int, float)) and abs(got - v) < 1e-9)
                ok += 1 if good else 0
                if not good: det.append(f"{k}={got!r}")
            return ok, len(L9_WANT), det
        return 0, len(L9_WANT), ["JSON ไม่ parse"]
    if level == 10:
        got = sum(1 for _, f in L10_CHECKS if f(txt))
        det = [n for n, f in L10_CHECKS if not f(txt)]
        return got, len(L10_CHECKS), det
    raise ValueError(level)

PROMPTS = {5: L5_SPEC, 6: L6_SPEC, 7: L7_PROMPT, 8: L8_SPEC, 9: L9_PROMPT, 10: L10_PROMPT}

def main():
    args = sys.argv[1:]
    reps = int(args[0]) if args and args[0].isdigit() else 1
    levels = [int(x) for x in args[1:] if x.isdigit()] if args and args[0].isdigit() else (
        [int(x) for x in args if x.isdigit()] or [5, 6, 7, 8, 9, 10])
    engines = [a for a in args if not a.isdigit()] or ["GROQ", "WORKER/dsh", "ADVISOR/dsh-pro"]
    rows, t0 = [], time.time()
    for lv in levels:
        for seat in engines:
            for i in range(reps):
                p = PROMPTS[lv].replace("{seat}", seat)
                if lv in (7, 9):
                    import os
                    os.environ["HARD_MAXTOK"] = "4000"
                txt, wall = H.call(seat, p)
                got, total, det = grade(lv, txt)
                rows.append({"level": lv, "seat": seat, "rep": i + 1, "got": got, "total": total,
                             "wall": wall, "chars": len(txt), "detail": det})
                print(f"L{lv:<2} {seat:16s} rep{i+1} {got}/{total} ({got/total*100:3.0f}%) {wall:5.1f}s {len(txt):5d}ch"
                      + ("" if got == total else " · " + "; ".join(det)[:70]))
    stamp = (datetime.datetime.now(datetime.UTC) + datetime.timedelta(hours=7)).strftime("%Y%m%d-%H%M%S")
    out = [f"# LEVEL 5-10 — วัด 6 ด้าน ตรวจด้วยโค้ดทุกข้อ\n\n**เวลา:** {stamp} ICT · **ผู้สั่ง:** Kamin · **ค่าใช้จ่าย:** $0\n\n",
           "| Level | วัดอะไร | เกณฑ์ |\n|---|---|---|\n",
           "| 5 | สเปกขัดกัน (กฎยกเว้นชนะ) | 7 เคส |\n| 6 | แก้โค้ดให้เทสต์ผ่าน คง API | 4 เคส |\n",
           "| 7 | ทำตามกฎ 12 ข้อในย่อหน้าเดียว | 12 ข้อ |\n| 8 | เงิน + ROUND_HALF_UP | 5 เคส |\n",
           "| 9 | สกัดข้อความเป็น JSON เข้มงวด | 5 ฟิลด์ |\n| 10 | จับสเปกที่เป็นไปไม่ได้ | 3 ข้อ |\n\n---\n\n## ผลรายรอบ\n\n| Level | Seat | คะแนน | % | เวลา | chars | ข้อที่พลาด |\n|---|---|---|---|---|---|---|\n"]
    for r in rows:
        out.append(f"| L{r['level']} | {r['seat']} | {r['got']}/{r['total']} | {r['got']/r['total']*100:.0f}% | {r['wall']:.1f}s | {r['chars']} | {'; '.join(r['detail'])[:70]} |\n")
    out.append("\n## สรุปตาม Level (เฉลี่ยทุก engine)\n\n| Level | เฉลี่ย | ผ่านเต็ม | เวลาเฉลี่ย |\n|---|---|---|---|\n")
    for lv in levels:
        rs = [r for r in rows if r["level"] == lv]
        rate = sum(r["got"] for r in rs) / sum(r["total"] for r in rs) * 100
        full = sum(1 for r in rs if r["got"] == r["total"])
        out.append(f"| L{lv} | {rate:.0f}% | {full}/{len(rs)} | {statistics.mean(r['wall'] for r in rs):.1f}s |\n")
    out.append("\n## สรุปตาม Engine\n\n| Seat | เฉลี่ยทุก level | คะแนนรวม | เวลาเฉลี่ย |\n|---|---|---|---|\n")
    for seat in engines:
        rs = [r for r in rows if r["seat"] == seat]
        rate = sum(r["got"] for r in rs) / sum(r["total"] for r in rs) * 100
        out.append(f"| {seat} | {rate:.0f}% | {sum(r['got'] for r in rs)}/{sum(r['total'] for r in rs)} | {statistics.mean(r['wall'] for r in rs):.1f}s |\n")
    out.append(f"\n**รวมเวลา:** {time.time()-t0:.0f}s\n")
    p = H.BASE / f"logs/levels5_10_{stamp}.md"
    p.write_text("".join(out), encoding="utf-8")
    print("\n=== สรุปตาม Level ===")
    for lv in levels:
        rs = [r for r in rows if r["level"] == lv]
        print(f"L{lv:<2} {sum(r['got'] for r in rs)/sum(r['total'] for r in rs)*100:5.0f}%  full={sum(1 for r in rs if r['got']==r['total'])}/{len(rs)}")
    print("LOG:", p, p.stat().st_size, "bytes")

if __name__ == "__main__":
    main()
