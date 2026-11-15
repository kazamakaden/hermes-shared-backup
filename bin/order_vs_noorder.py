#!/usr/bin/env python3
"""order_vs_noorder.py — ทดสอบ 2x2: บทบาท (มี/ไม่มี) x ORDER HEADER (มี/ไม่มี)
วัดแม่นขึ้น: ทำซ้ำ 2 ครั้งต่อเงื่อนไข, แยกสถานะ blocked (429/timeout) ออกจากผลจริง
"""
import json, pathlib, subprocess, time, re, datetime, statistics
from concurrent.futures import ThreadPoolExecutor

BASE = pathlib.Path("/root/hermes_shared"); ENVF = pathlib.Path("/root/.hermes/.env")
def env(k, d=""):
    v = None
    for l in ENVF.read_text(encoding="utf-8", errors="replace").splitlines():
        if l.startswith(k + "="): v = l.split("=", 1)[1].strip().strip('"').strip("'")
    return v if v is not None else d

CODE = """def average(nums):
    total = 0
    for n in nums:
        total += n
    return total / len(nums)"""

ROLE = "ร็อบ ไพก์ — senior code reviewer ที่จับข้อผิดพลาดเชิงขอบเขต (edge case) ก่อนเรื่องสไตล์"

PLAIN = f"""โค้ดนี้:
```
{CODE}
```
งาน: (1) บอกว่าฟังก์ชันนี้ทำอะไร ไม่เกิน 3 บรรทัด (2) ชี้ข้อผิดพลาดที่สำคัญที่สุด 1 จุด
ตอบสั้น ไม่ต้องเขียนโค้ดใหม่"""

HEADER = f"""ORDER: bug-review-1
TYPE: code
TO: {{seat}}
ROLE: {{role}}
JOB: ตรวจโค้ดและชี้ข้อผิดพลาดที่สำคัญที่สุด 1 จุด
INPUT: (โค้ดด้านล่างเท่านั้น)
DONE: (1) บอกว่าฟังก์ชันทำอะไร ≤ 3 บรรทัด (2) ชี้บั๊ก 1 จุด พร้อมชื่อ exception
FORMAT: ตอบ 2 ส่วน มีหัวข้อ "(1)" และ "(2)" รวมไม่เกิน 8 บรรทัด
REPORT: ไม่ต้องอธิบายวิธีคิด ไม่ต้องเขียนโค้ดใหม่

```
{CODE}
```"""

def build(seat, role: bool, header: bool) -> str:
    if header:
        return HEADER.format(seat=seat, role=ROLE if role else "-")
    return (f"role be {ROLE}\n\n" if role else "") + PLAIN

ENGINES = ["GROQ", "OPENROUTER", "WORKER/dsh", "ADVISOR/dsh-pro", "CODER/gemini"]
REPS = 2

def post(url, key, model, p):
    body = pathlib.Path(f"/tmp/ob_{abs(hash((url, model, p)))%10**9}.json")
    body.write_text(json.dumps({"model": model, "messages": [{"role": "user", "content": p}], "max_tokens": 700}), encoding="utf-8")
    r = subprocess.run(["curl","-sS","--max-time","100",url,"-H","Authorization: Bearer "+key,
                        "-H","Content-Type: application/json","-d","@"+str(body)], capture_output=True, text=True)
    try:
        d = json.loads(r.stdout)
        if "choices" in d: return d["choices"][0]["message"]["content"] or ""
        return "ERR " + json.dumps(d)[:300]
    except Exception:
        return "ERR " + (r.stdout or r.stderr)[:300]

def gemini(p):
    ks = env("GEMINI_API_KEY")
    body = pathlib.Path(f"/tmp/gb_{abs(hash(p))%10**9}.json")
    body.write_text(json.dumps({"contents": [{"parts": [{"text": p}]}]}), encoding="utf-8")
    r = subprocess.run(["curl","-sS","--max-time","150",
        f"https://generativelanguage.googleapis.com/v1beta/models/gemini-4-hydrogen:generateContent?key={ks}",
        "-H","Content-Type: application/json","-d","@"+str(body)], capture_output=True, text=True)
    try:
        d = json.loads(r.stdout)
        if "candidates" in d: return d["candidates"][0]["content"]["parts"][0]["text"] or ""
        return "ERR " + json.dumps(d)[:300]
    except Exception:
        return "ERR " + (r.stdout or r.stderr)[:300]

def call(seat, prompt):
    t0 = time.time()
    if seat == "GROQ": out = post("https://api.groq.com/openai/v1/chat/completions", env("GROQ_API_KEY"), env("GROQ_MODEL","openai/gpt-oss-120b"), prompt)
    elif seat == "OPENROUTER": out = post("https://openrouter.ai/api/v1/chat/completions", env("OPENROUTER_API_KEY"), env("OPENROUTER_MODEL","openrouter/free"), prompt)
    elif seat == "CODER/gemini": out = gemini(prompt)
    else:
        eng = "dsh" if seat.endswith("dsh") else "dsh-pro"
        order = pathlib.Path(f"/tmp/ord_{eng}_{abs(hash(prompt))%10**8}.md"); order.write_text(prompt, encoding="utf-8")
        r = subprocess.run(["bash","/root/hermes_shared/bin/handoff.sh",eng,str(order),"/tmp"], capture_output=True, text=True, timeout=420)
        out = r.stdout or ""
    return out, time.time() - t0

def status_of(txt):
    low = txt.lower()
    if "429" in low or "quota" in low or "resource_exhausted" in low: return "blocked"
    if "timed out" in low or "error" in low[:60] and "err " in low[:6]: return "blocked"
    if txt.startswith("ERR ") or len(txt.strip()) < 15: return "blocked"
    return "ok"

def bug_hit(txt):
    low = txt.lower()
    return any(k in low for k in ["zerodivision", "zero division", "หารด้วยศูนย์", "ลิสต์ว่าง", "รายการว่าง", "list ว่าง", "len(nums) == 0", "len(nums)==0", "เป็น 0", "= 0", "empty"])

def fmt_ok(txt):
    t = txt.strip()
    has1 = bool(re.search(r"\(1\)|1\)", t)); has2 = bool(re.search(r"\(2\)|2\)", t))
    body = t.split("dsh: reasoning:")[-1] if "dsh: reasoning:" in t else t
    lines = [l for l in body.splitlines() if l.strip() and not l.startswith("--- exit") and "[llm-deepseek" not in l]
    return has1 and has2 and len(lines) <= 12

def job(args):
    seat, role, header, rep = args
    prompt = build(seat, role, header)
    txt, wall = call(seat, prompt)
    st = status_of(txt)
    return {"seat": seat, "role": role, "header": header, "rep": rep, "txt": txt,
            "wall": wall, "status": st,
            "bug": bug_hit(txt) if st == "ok" else None,
            "fmt": fmt_ok(txt) if st == "ok" else None,
            "chars": len(txt)}

jobs = [(s, r, h, i) for s in ENGINES for r in (False, True) for h in (False, True) for i in range(REPS)]
t0 = time.time()
with ThreadPoolExecutor(max_workers=7) as ex:
    results = list(ex.map(job, jobs))

stamp = (datetime.datetime.now(datetime.UTC) + datetime.timedelta(hours=7)).strftime("%Y%m%d-%H%M%S")
out = [f"# TEST 2x2: role × ORDER-header — ทุก seat (n={REPS} ต่อเงื่อนไข)\n\n**เวลา:** {stamp} ICT · **ผู้สั่ง:** Kamin\n\n**สิ่งที่ทดสอบ:** 4 เงื่อนไข × {len(ENGINES)} seat × {REPS} ครั้ง = {len(jobs)} call\n- A: ไม่มีบทบาท + ไม่มี header\n- B: มีบทบาท + ไม่มี header\n- C: ไม่มีบทบาท + มี ORDER header\n- D: มีบทบาท + มี ORDER header\n\n**เกณฑ์:** จับบั๊ก ZeroDivisionError (แม่น) · ทำตาม FORMAT (≤8-12 บรรทัด + หัวข้อ (1)(2)) · เวลา · ความยาว\n\n---\n"]
cells = {}
for r in results:
    out.append(f"### {r['seat']} · role={r['role']} header={r['header']} rep={r['rep']} — {r['status']} · {r['wall']:.1f}s · {r['chars']}ch · bug={r['bug']} fmt={r['fmt']}\n\n```\n{r['txt'][:900]}\n```\n")
    cells.setdefault((r["seat"], r["role"], r["header"]), []).append(r)

def agg(rs):
    ok = [x for x in rs if x["status"] == "ok"]
    if not ok: return None
    return {"n": len(ok), "bug": sum(1 for x in ok if x["bug"]) / len(ok),
            "fmt": sum(1 for x in ok if x["fmt"]) / len(ok),
            "chars": statistics.mean(x["chars"] for x in ok),
            "wall": statistics.mean(x["wall"] for x in ok)}

summ = ["\n## สรุปตามเงื่อนไข (ตัด blocked ออก)\n\n| Seat | A: เปล่า | B: role | C: header | D: role+header |\n|---|---|---|---|---|\n"]
for s in ENGINES:
    row = f"| {s} |"
    for role in (False, True):
        pass
    for cond in [(False, False), (True, False), (False, True), (True, True)]:
        a = agg(cells.get((s, cond[0], cond[1]), []))
        row += " ไม่มีข้อมูล |" if a is None else f" bug {a['bug']*100:.0f}% · fmt {a['fmt']*100:.0f}% · {a['chars']:.0f}ch · {a['wall']:.1f}s |"
    summ.append(row + "\n")
summ.append("\n## รวมทุก seat (ค่าเฉลี่ยถ่วงน้ำหนัก)\n\n| เงื่อนไข | จับบั๊ก | ทำตาม FORMAT | chars | เวลา |\n|---|---|---|---|---|\n")
for cond, label in [((False,False),"A: เปล่า"),((True,False),"B: role"),((False,True),"C: header"),((True,True),"D: role+header")]:
    allr = [x for s in ENGINES for x in cells.get((s, cond[0], cond[1]), []) if x["status"]=="ok"]
    if not allr: continue
    summ.append(f"| {label} | {sum(1 for x in allr if x['bug'])/len(allr)*100:.0f}% | {sum(1 for x in allr if x['fmt'])/len(allr)*100:.0f}% | {statistics.mean(x['chars'] for x in allr):.0f} | {statistics.mean(x['wall'] for x in allr):.1f}s |\n")
blocked = [x for x in results if x["status"] != "ok"]
blocked_seats = ", ".join(sorted({x["seat"] for x in blocked}))
summ.append(f"\n**blocked (ตัดออกจากสถิติ):** {len(blocked)} call — {blocked_seats}\n**เวลารวม:** {time.time()-t0:.0f}s\n")

p = BASE / f"logs/order_vs_noorder_{stamp}.md"
p.write_text("".join(out) + "".join(summ), encoding="utf-8")
print("LOG:", p, p.stat().st_size, "bytes")
for s in ENGINES:
    line = f"{s:16s}"
    for cond in [(False,False),(True,False),(False,True),(True,True)]:
        a = agg(cells.get((s, cond[0], cond[1]), []))
        line += "  --      " if a is None else f"  bug{a['bug']*100:.0f}%/{a['chars']:.0f}ch"
    print(line)
print("blocked:", len(blocked), "total", f"{time.time()-t0:.0f}s")
