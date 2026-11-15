#!/usr/bin/env python3
"""_capability_probe.py — ทดสอบความสามารถ 5 ด้านของ engine ที่จ้างใหม่ (cf / cer / zai)
ด้าน: code · json · rules · summarize · debug
ทุก ORDER ผ่าน check_header (≤50 ตัวอักษร/ช่อง)
"""
import pathlib, subprocess, json, re, datetime

BASE = pathlib.Path("/root/hermes_shared"); ORD = BASE / "orders"

TASKS = [
 ("code", """ORDER:  cap-code
TO:     {e}
JOB:    เขียนฟังก์ชัน is_pal(s) คืน bool
DONE:   ผ่านเทสต์ 3 เคส
FORMAT: โค้ด ```python เดียว
REPORT: 4 บรรทัด

สเปก: ไม่สนตัวพิมพ์/ช่องว่าง · "abcba" True · "ab" False · "" True
ตอบเป็นโค้ดไฟล์เดียว"""),
 ("json", """ORDER:  cap-json
TO:     {e}
JOB:    สกัดข้อมูลเป็น JSON
DONE:   ครบ 3 ฟิลด์ ถูกต้อง
FORMAT: JSON เดียว ไม่มีข้อความอื่น
REPORT: 4 บรรทัด

ข้อความ: "ออเดอร์ A-77 ยอด 250 บาท วันที่ 14 พ.ย. 2026"
สคีมา: {"id": str, "amount": int, "date": "YYYY-MM-DD"}"""),
 ("rules", """ORDER:  cap-rules
TO:     {e}
JOB:    เขียนสรุป 3 บรรทัดตามกฎ
DONE:   ครบ 3 บรรทัด มีเลข 1) 2) 3)
FORMAT: 3 บรรทัด ไม่มีบรรทัดอื่น
REPORT: 3 บรรทัด

กฎ: 1) ขี้นด้วย 1) 2) ขี้นด้วย 2) 3) ขี้นด้วย 3) · ห้ามมีตัวอักษรภาษาอังกฤษ
เรื่อง: ทำไมต้องตรวจงานก่อนส่ง"""),
 ("summarize", """ORDER:  cap-sum
TO:     {e}
JOB:    สรุปข้อความให้สั้นที่สุด
DONE:   ไม่เกิน 20 คำ ภาษาไทย
FORMAT: บรรทัดเดียว
REPORT: 1 บรรทัด

ข้อความ: "ทีมตรวจพบว่างานที่ส่งมอบบ่อยครั้งมีตัวเลขที่ไม่มีแหล่งอ้างอิง และคำโฆษณาเกินจริง ทำให้ต้องส่งกลับแก้บ่อยครั้ง ทางแก้คือต้องมีด่านตรวจข้อความก่อนส่งทุกครั้ง และบันทึกจำนวนครั้งที่ต้องแก้ไว้ด้วย"
ตอบเฉพาะสรุป"""),
 ("debug", """ORDER:  cap-debug
TO:     {e}
JOB:    หาบั๊กในโค้ด 1 จุด
DONE:   ระบุสาเหตุถูก
FORMAT: 2 บรรทัด: สาเหตุ / วิธีแก้
REPORT: 2 บรรทัด

โค้ด:
x = []
for i in 3:
    x.append(i)
ตอบ 2 บรรทัด"""),
]

def grade(task, txt):
    t = txt.strip().lower()
    if task == "code":
        code = ""
        b = re.findall(r"```(?:python)?\n(.*?)```", txt, re.S)
        if b: code = max(b, key=len)
        elif "def is_pal" in txt: code = txt
        ns = {}
        try:
            exec(compile(code, "<m>", "exec"), ns)
            f = ns.get("is_pal")
            cases = [("abcba", True), ("ab", False), ("", True)]
            ok = sum(1 for a, w in cases if callable(f) and f(a) == w)
            return ok, 3, f"pal {ok}/3"
        except Exception as e:
            return 0, 3, f"exec {type(e).__name__}"
    if task == "json":
        for raw in sorted(re.findall(r"\{.*?\}", txt, re.S), key=len, reverse=True):
            try: d = json.loads(raw)
            except Exception: continue
            ok = (d.get("id") == "A-77") + (d.get("amount") == 250) + (d.get("date") == "2026-11-14")
            return ok, 3, f"json {ok}/3"
        return 0, 3, "JSON ไม่ parse"
    if task == "rules":
        lines = [l for l in txt.strip().splitlines() if l.strip()]
        ok = sum(1 for i in (1, 2, 3) if any(l.strip().startswith(f"{i})") for l in lines))
        if ok == 3 and len(lines) <= 4 and not re.search(r"[A-Za-z]", txt): return 3, 3, "rules 3/3"
        return min(ok, 2), 3, f"rules {ok}/3 lines={len(lines)}"
    if task == "summarize":
        words = len(txt.split())
        ok = (words <= 20) and not re.search(r"[A-Za-z]", txt)
        return (1 if ok else 0), 1, f"words={words}"
    if task == "debug":
        ok = ("range" in t or "int" in t or "iter" in t or "ไม่สามารถ" in t or "วนซ้ำ" in t)
        return (1 if ok else 0), 1, "debug ok" if ok else "ไม่ระบุสาเหตุ"
    return 0, 1, "?"

SEATS = ["cf", "cer", "zai"]
rows = []
stamp = (datetime.datetime.now(datetime.UTC) + datetime.timedelta(hours=7)).strftime("%Y%m%d-%H%M%S")
for seat in SEATS:
    for task, tpl in TASKS:
        p = ORD / f"cap_{seat}_{task}.md"
        p.write_text(tpl.replace("{e}", seat), encoding="utf-8")
        hdr = subprocess.run(["python3", str(BASE / "bin/check_header.py"), str(p)], capture_output=True, text=True).stdout.strip().splitlines()[-1]
        r = subprocess.run(["bash", str(BASE / "bin/handoff.sh"), seat, str(p), "/tmp"], capture_output=True, text=True, timeout=420)
        out = (r.stdout or "").split("--- exit=")[0]
        out = "\n".join(l for l in out.splitlines() if not l.startswith("[llm-deepseek") and not l.startswith("dsh: reasoning:")).strip()
        got, tot, note = grade(task, out)
        rows.append(dict(seat=seat, task=task, got=got, total=tot, note=note, header=hdr, chars=len(out)))
        print(f"{seat:4s} {task:10s} {got}/{tot} {hdr:4s} {len(out):4d}ch {note}")

md = [f"# CAPABILITY PROBE — engine จ้างใหม่ 5 ด้าน ({stamp} ICT)\n\n| Engine | code | json | rules | summarize | debug | รวม |\n|---|---|---|---|---|---|---|\n"]
for seat in SEATS:
    rs = [r for r in rows if r["seat"] == seat]
    cells = " | ".join(f"{r['got']}/{r['total']}" for r in rs)
    md.append(f"| {seat} | {cells} | {sum(r['got'] for r in rs)}/{sum(r['total'] for r in rs)} |\n")
md.append("\n## รายละเอียด\n\n| Engine | ด้าน | คะแนน | หมายเหตุ |\n|---|---|---|---|\n")
for r in rows:
    md.append(f"| {r['seat']} | {r['task']} | {r['got']}/{r['total']} | {r['note']} |\n")
p = BASE / f"logs/capability_probe_{stamp}.md"
p.write_text("".join(md), encoding="utf-8")
print("LOG:", p, p.stat().st_size)
