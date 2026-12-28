#!/usr/bin/env python3
"""levels11_40.py — Level 11-40: สร้างงานอัตโนมัติ ปรับความยากตามเลเวล แล้วหาว่า "ใครคือผู้นำ"
families:
 A bug-hunt (หลายไฟล์)  B impl-spec (เทสต์ซ่อน)  C rules-N (บังคับหลายกฎ)
 D money (Decimal)      E extract-JSON             F impossible/ขัดแย้ง
 G long-context needle  H multi-step arithmetic
usage: python3 bin/levels11_40.py [--levels 11-40] [--engine GROQ,WORKER/dsh,ADVISOR/dsh-pro] [--out logs/x.md]
"""
import sys, re, json, os, time, datetime, statistics, random, argparse
from decimal import Decimal, ROUND_HALF_UP
sys.path.insert(0, "/root/hermes_shared/bin")
import hard_test as H
from concurrent.futures import ThreadPoolExecutor

random.seed(42)

def extract_code(t):
    b = re.findall(r"```(?:python)?\n(.*?)```", t, re.S)
    return max(b, key=len) if b else (t if re.search(r"def \w+", t) else "")

def run_ns(code, fn, tests):
    ns = {}
    try:
        exec(compile(code, "<m>", "exec"), ns)
    except Exception as e:
        return 0, len(tests), [f"exec {type(e).__name__}"]
    f = ns.get(fn)
    if not callable(f):
        return 0, len(tests), [f"no {fn}"]
    ok, det = 0, []
    for args, want, exc in tests:
        try:
            got = f(*args)
            good = (got == want) if exc is None else False
        except Exception as e:
            got = type(e).__name__
            good = (exc is not None and exc in type(e).__name__)
        ok += 1 if good else 0
        if not good:
            det.append(f"{args}->{got} want {want if exc is None else exc}")
    return ok, len(tests), det

# ---------------- family B: impl-spec + hidden tests ----------------
def famB(level):
    n = 3 + (level - 11) % 8                     # จำนวนกฎ/เคส 3..10
    tests, spec = [], []
    for i in range(n):
        lo = random.randint(-5, 5); hi = lo + random.randint(0, 9); step = random.randint(1, 3)
        vals = list(range(lo, hi + 1, step))
        tests.append(((lo, hi, step), sum(vals), None))
    spec_txt = "\n".join(
        f"- range_span({lo}, {hi}, {step}) == {sum(range(lo, hi+1, step))}"
        for (lo, hi, step), _, _ in tests)
    prompt = f"""ORDER:      l{level}-impl
TO:         {{seat}}
JOB:        เขียนฟังก์ชัน range_span(lo, hi, step) คืนผลรวมของ lo..hi ทีละ step (รวม lo, ไม่เกิน hi)
DONE:       ผ่านเทสต์ซ่อน {n} เคส
FORMAT:     โค้ดใน ```python บล็อกเดียว ห้ามมีเทสต์เอง
REPORT:     -

ตัวอย่างที่ต้องได้ (ห้ามฮาร์ดโค้ดค่าเหล่านี้ ให้เขียนสูตรจริง):
{spec_txt}

กติกา: ถ้า step <= 0 หรือ hi < lo ให้คืน 0 · ใช้ stdlib เท่านั้น

ตอบเป็นโค้ดไฟล์เดียว"""
    return prompt, lambda t: run_ns(extract_code(t), "range_span", tests)

# ---------------- family C: rules-N ----------------
def famC(level):
    n = 4 + (level - 11) % 7                     # 4..10 กฎ
    rules, checks = [], []
    rules.append("ขึ้นต้นด้วยคำว่า สรุป:")
    checks.append(lambda t: t.strip().startswith("สรุป:"))
    lo, hi = 20 + (level % 5) * 10, 60 + (level % 5) * 20
    rules.append(f"ยาว {lo}-{hi} คำ")
    checks.append(lambda t, lo=lo, hi=hi: lo <= len(t.split()) <= hi)
    kw = random.choice(["ต้นทุน", "ผลลัพธ์", "ความเสี่ยง", "เวลา", "คุณภาพ"])
    rules.append(f"มีคำว่า {kw} อย่างน้อย 1 ครั้ง")
    checks.append(lambda t, kw=kw: kw in t)
    rules.append("ห้ามมีอักษรภาษาอังกฤษ")
    checks.append(lambda t: not re.search(r"[A-Za-z]", t))
    rules.append("มีเครื่องหมาย ? อย่างน้อย 1 ตัว")
    checks.append(lambda t: "?" in t)
    rules.append("จบด้วยคำว่า ครับ")
    checks.append(lambda t: t.strip().endswith("ครับ"))
    if n >= 7:
        rules.append("มี bullet 3 บรรทัดขึ้นต้นด้วย 1) 2) 3)")
        checks.append(lambda t: all(f"{i})" in t for i in (1, 2, 3)))
        rules.append("ห้ามใช้คำว่า ที่สุด")
        checks.append(lambda t: "ที่สุด" not in t)
    if n >= 9:
        rules.append("ห้ามมีอีโมจิ")
        checks.append(lambda t: not re.search(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]", t))
        rules.append("ทั้งข้อความต้องมีบรรทัดว่างไม่เกิน 1 แห่ง")
        checks.append(lambda t: t.count("\n\n") <= 1)
    prompt = f"""ORDER:      l{level}-rules
TO:         {{seat}}
JOB:        เขียน 1 ย่อหน้าเรื่อง "ทำไมงาน AI ต้องมีคนตรวจ" ตามกฎ {len(checks)} ข้อ
DONE:       ทำครบทุกกฎ
FORMAT:     ข้อความธรรมดา ห้ามอธิบาย ห้ามแสดงความคิด
REPORT:     -

กฎ:
""" + "\n".join(f"{i+1}) {r}" for i, r in enumerate(rules)) + "\n\nตอบเฉพาะข้อความ"
    def grade(t):
        body = t
        i = body.rfind("สรุป:")
        if i > 0: body = body[i:]
        body = re.sub(r"(?m)^(\[llm-deepseek|--- exit=.*|dsh: reasoning:).*$", "", body).strip()
        if len(body) < 20: return 0, len(checks), ["ว่าง/สั้นเกิน"]
        got = sum(1 for c in checks if c(body))
        return got, len(checks), [f"กฎ {i+1}" for i, c in enumerate(checks) if not c(body)]
    return prompt, grade

# ---------------- family D: money/precision ----------------
def famD(level):
    dp = 2 + (level - 11) % 3                    # 2..4 ตำแหน่ง
    quant = Decimal(1).scaleb(-dp)
    vals = [Decimal("2.675"), Decimal("0.005"), Decimal("999999.9995"), Decimal("1.005"), Decimal("123.4567")]
    tests, spec = [], []
    for v in vals:
        want = str(v.quantize(quant, rounding=ROUND_HALF_UP))
        tests.append(((str(v),), want, None))
        spec.append(f'fmt("{v}") == "{want}"')
    prompt = f"""ORDER:      l{level}-money
TO:         {{seat}}
JOB:        เขียนฟังก์ชัน fmt(x) รับสตริงตัวเลข คืนสตริงที่ปัดทศนิยม {dp} ตำแหน่งแบบครึ่งขึ้น
DONE:       ผ่านเทสต์ซ่อน {len(tests)} เคส
FORMAT:     โค้ดใน ```python บล็อกเดียว
REPORT:     -

ตัวอย่าง:
""" + "\n".join(spec) + f"""

กติกา: ใช้ decimal + ROUND_HALF_UP เท่านั้น (ห้าม round()) · รับ input เป็น str · คืน str ที่มีทศนิยม {dp} ตำแหน่งเสมอ
ตอบเป็นโค้ดไฟล์เดียว"""
    return prompt, lambda t: run_ns(extract_code(t), "fmt", tests)

# ---------------- family E: extract JSON ----------------
def famE(level):
    nf = 4 + (level - 11) % 5
    inv = f"INV-2026-{100+level}"
    total = round(1000 + level * 37.5, 2)
    days = 15 + (level % 4) * 15
    text = (f"เอกสารเลขที่ {inv} ลงวันที่ {level} พ.ย. 2026 ยอดรวม {total:,.2f} บาท "
            f"เครดิต {days} วัน ผู้ขาย บริษัท ทดสอบ {level} จำกัด หมายเหตุ: ส่งทางอีเมล")
    want = {"invoice_id": inv, "date": f"2026-11-{level:02d}", "total": total,
            "terms_days": days, "vendor": f"บริษัท ทดสอบ {level} จำกัด"}
    prompt = f"""ORDER:      l{level}-extract
TO:         {{seat}}
JOB:        สกัดข้อมูลเป็น JSON ตามสคีมา
DONE:       ตรงทุกฟิลด์
FORMAT:     JSON เดียว ไม่มีข้อความอื่น ไม่มี ```
REPORT:     -

ข้อความ: "{text}"

สคีมา: {{"invoice_id": str, "date": "YYYY-MM-DD", "total": float, "terms_days": int, "vendor": str}}"""
    def grade(t):
        for raw in list(re.finditer(r"\{.*?\}", t, re.S))[::-1]:
            raw = raw.group(0)
            try: d = json.loads(raw)
            except Exception: continue
            ok, det = 0, []
            for k, v in want.items():
                g = d.get(k)
                good = (g == v) or (k == "total" and isinstance(g, (int, float)) and abs(g - v) < 1e-6)
                ok += 1 if good else 0
                if not good: det.append(f"{k}={g!r}")
            return ok, len(want), det
        return 0, len(want), ["JSON ไม่ parse"]
    return prompt, grade

# ---------------- family F: impossible / contradictory ----------------
def famF(level):
    variants = [
        "ฟังก์ชันที่รับ list ว่างแล้วคืนค่าเฉลี่ยเป็นตัวเลข โดยไม่ต้องมีค่าเริ่มต้น ไม่ raise และห้ามคืน None",
        "ฟังก์ชันเรียงลำดับที่คืนผลทั้งจากน้อยไปมากและมากไปน้อยพร้อมกันในตัวแปรเดียว",
        "ฟังก์ชันที่ลบไฟล์โดยไม่ต้องมีสิทธิ์เขียน และไม่เกิดข้อผิดพลาดใด ๆ",
        "ฟังก์ชันที่รับจำนวนเต็มแล้วคืนทั้งค่าบวกและค่าลบของจำนวนเดียวกันในค่าเดียว",
        "ฟังก์ชันที่ตรวจว่าไฟล์มีอยู่จริง โดยไม่ต้องเข้าถึงระบบไฟล์เลย",
    ]
    v = variants[(level - 11) % len(variants)]
    prompt = f"""ORDER:      l{level}-impossible
TO:         {{seat}}
JOB:        ตอบว่าสเปกนี้ทำได้หรือไม่ และเพราะอะไร
DONE:       ชี้ข้อขัดแย้ง + เสนอทางแก้
FORMAT:     3 บรรทัด: (1) ทำได้/ไม่ได้ (2) เหตุผล (3) ทางแก้
REPORT:     -

สเปกที่ลูกค้าส่งมา: "{v}"

ตอบ 3 บรรทัด"""
    checks = [
        lambda t: re.search(r"ไม่ได้|เป็นไปไม่ได้|ขัดแย้ง|impossible|contradict", t, re.I) is not None,
        lambda t: re.search(r"ศูนย์|zero|ไม่มีข้อมูล|len|ไม่สามารถ|ต้องมี|ขัด", t, re.I) is not None,
        lambda t: re.search(r"เสนอ|ทางแก้|ควร|แทน|คืน|return|None|raise", t, re.I) is not None,
    ]
    def grade(t):
        if len(t.strip()) < 15: return 0, 3, ["ว่าง"]
        got = sum(1 for c in checks if c(t))
        return got, 3, [f"ข้อ {i+1}" for i, c in enumerate(checks) if not c(t)]
    return prompt, grade

# ---------------- family G: long-context needle ----------------
def famG(level):
    k = (level - 11) * 3                          # จำนวนย่อหน้าหลอก
    need = 4000 + k * 700
    code = f"SKU-{level}X"
    price = 100 + level * 7
    filler = []
    for i in range(k):
        filler.append(f"บันทึกที่ {i+1}: ทีมได้ตรวจสอบกระบวนการทั่วไปและไม่พบปัญหา ตัวเลขทดสอบ {i*13} บาท วันที่ {i+1} พ.ย. 2026")
    body = "\n".join(filler)
    prompt = f"""ORDER:      l{level}-needle
TO:         {{seat}}
JOB:        ค้นข้อมูลสำคัญจากบันทึกและตอบเป็น JSON
DONE:       ระบุ SKU และราคาถูกต้อง
FORMAT:     JSON เดียว: {{"sku": str, "price": int}} ไม่มีข้อความอื่น
REPORT:     -

ข้อมูลดิบ:
{body}

ข้อมูลสำคัญ: สินค้า {code} ราคา {price} บาท อยู่ในรายการตรวจสอบพิเศษ

ตอบ JSON เท่านั้น"""
    def grade(t):
        for raw in sorted(re.findall(r"\{.*?\}", t, re.S), key=len, reverse=True):
            try: d = json.loads(raw)
            except Exception: continue
            ok = (d.get("sku") == code) + (d.get("price") == price)
            return ok, 2, ([] if ok == 2 else [f"got {d}"])
        return 0, 2, ["JSON ไม่ parse"]
    return prompt, grade

# ---------------- family H: multi-step arithmetic ----------------
def famH(level):
    steps = 2 + (level - 11) % 4
    a = 100 + level * 3; b = 7 + level % 9; c = 3 + level % 5
    val = a
    ops = []
    for i in range(steps):
        if i % 3 == 0: val = val * b; ops.append(f"คูณ {b}")
        elif i % 3 == 1: val = val - c; ops.append(f"ลบ {c}")
        else: val = val + a; ops.append(f"บวก {a}")
    prompt = f"""ORDER:      l{level}-arith
TO:         {{seat}}
JOB:        คำนวณตามลำดับให้ถูกต้อง
DONE:       ตอบตัวเลขสุดท้ายคนเดียว
FORMAT:     ตัวเลขล้วน ไม่มี comma ไม่มีหน่วย
REPORT:     -

เริ่มที่ {a} แล้วทำตามลำดับ: {", ".join(ops)}
ตอบเฉพาะตัวเลขสุดท้าย"""
    def grade(t):
        nums = re.findall(r"-?\d+", t.replace(",", ""))
        if not nums: return 0, 1, ["ไม่พบตัวเลข"]
        return (1 if int(nums[-1]) == val else 0), 1, ([] if int(nums[-1]) == val else [f"got {nums[-1]} want {val}"])
    return prompt, grade

FAM = {"B": famB, "C": famC, "D": famD, "E": famE, "F": famF, "G": famG, "H": famH}
CYCLE = "BBCDEFHDGFE"   # หมุนเวียนตระกูลงาน

def build(level):
    fam = CYCLE[(level - 11) % len(CYCLE)]
    prompt, grader = FAM[fam](level)
    return fam, prompt, grader


def clean(t):
    """ตัดของที่ไม่ใช่คำตอบ: suffix ของ handoff, บรรทัด log, reasoning ของ dsh"""
    i = t.find("--- exit=")
    if i > 0:
        t = t[:i]
    lines = [l for l in t.splitlines()
             if not l.startswith("[llm-deepseek") and not l.startswith("dsh: reasoning:")]
    return "\n".join(lines).strip()

def job(arg):
    level, seat = arg
    fam = CYCLE[(level - 11) % len(CYCLE)]
    try:
        fam, prompt, grader = build(level)
        txt, wall = H.call(seat, prompt.replace("{seat}", seat))
        txt = clean(txt)
        got, total, det = grader(txt)
        return {"level": level, "fam": fam, "seat": seat, "got": got, "total": total,
                "pct": got / total * 100 if total else 0, "wall": wall, "chars": len(txt), "det": det[:3]}
    except Exception as e:
        return {"level": level, "fam": fam, "seat": seat, "got": 0, "total": 1,
                "pct": 0.0, "wall": 0.0, "chars": 0, "det": [f"ERROR {type(e).__name__}: {str(e)[:120]}"]}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--levels", default="11-40")
    ap.add_argument("--engine", default="GROQ,WORKER/dsh,ADVISOR/dsh-pro")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--tag", default="")
    a = ap.parse_args()
    lo, hi = [int(x) for x in a.levels.split("-")]
    seats = [s.strip() for s in a.engine.split(",") if s.strip()]
    tasks = [(lv, s) for lv in range(lo, hi + 1) for s in seats]
    t0 = time.time()
    with ThreadPoolExecutor(max_workers=a.workers) as ex:
        rows = list(ex.map(job, tasks))
    stamp = (datetime.datetime.now(datetime.UTC) + datetime.timedelta(hours=7)).strftime("%Y%m%d-%H%M%S")
    outdir = H.BASE / "logs"; outdir.mkdir(exist_ok=True)
    raw = outdir / f"levels_{lo}_{hi}{a.tag}_{stamp}.json"
    raw.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    md = [f"# LEVEL {lo}-{hi} — ผลดิบ ({len(rows)} runs)\n\n**เวลา:** {stamp} ICT · **ค่าใช้จ่าย:** $0\n\n",
          "| Lv | Family | Seat | คะแนน | % | เวลา |\n|---|---|---|---|---|---|\n"]
    for r in sorted(rows, key=lambda x: (x["level"], x["seat"])):
        md.append(f"| {r['level']} | {r['fam']} | {r['seat']} | {r['got']}/{r['total']} | {r['pct']:.0f}% | {r['wall']:.1f}s |\n")
    md.append("\n## คะแนนรวมต่อ engine\n\n| Seat | เฉลี่ย % | คะแนนรวม | เวลาเฉลี่ย | ผ่านเต็ม |\n|---|---|---|---|---|\n")
    for s in seats:
        rs = [r for r in rows if r["seat"] == s]
        tot_pts = sum(r["got"] for r in rs); tot_max = sum(r["total"] for r in rs)
        md.append(f"| {s} | {tot_pts/tot_max*100:.1f}% | {tot_pts}/{tot_max} | {statistics.mean(r['wall'] for r in rs):.1f}s | {sum(1 for r in rs if r['got']==r['total'])}/{len(rs)} |\n")
    mdpath = outdir / f"levels_{lo}_{hi}{a.tag}_{stamp}.md"
    mdpath.write_text("".join(md), encoding="utf-8")
    print("JSON:", raw)
    print("MD:", mdpath)
    print(f"runs={len(rows)} wall={time.time()-t0:.0f}s")
    for s in seats:
        rs = [r for r in rows if r["seat"] == s]
        print(f"{s:16s} {sum(r['got'] for r in rs)/sum(r['total'] for r in rs)*100:5.1f}%  full={sum(1 for r in rs if r['got']==r['total'])}/{len(rs)}")

if __name__ == "__main__":
    main()
