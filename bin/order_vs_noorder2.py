#!/usr/bin/env python3
"""order_vs_noorder2.py — LEVEL 2: งานที่แยกเก่งกว่า (mutable default argument)
เหตุผล: Level 1 (ZeroDivisionError) ทุกตัวจับได้ 100% → เพดานเอฟเฟกต์ ไม่แยกความสามารถ
Level 2 ใช้บั๊กที่ Subtle กว่า: default argument ที่เป็น mutable list → state รั่วข้ามการเรียก
"""
import json, pathlib, subprocess, time, re, datetime, statistics
from concurrent.futures import ThreadPoolExecutor

BASE = pathlib.Path("/root/hermes_shared"); ENVF = pathlib.Path("/root/.hermes/.env")
def env(k, d=""):
    v = None
    for l in ENVF.read_text(encoding="utf-8", errors="replace").splitlines():
        if l.startswith(k + "="): v = l.split("=", 1)[1].strip().strip('"').strip("'")
    return v if v is not None else d

CODE = """def add_tag(tag, tags=[]):
    tags.append(tag)
    return tags"""

ROLE = "ร็อบ ไพก์ — senior code reviewer ที่จับข้อผิดพลาดเชิงขอบเขต (edge case) ก่อนเรื่องสไตล์"

PLAIN = f"""โค้ดนี้:
```
{CODE}
```
งาน: (1) บอกว่าฟังก์ชันนี้ทำอะไร ไม่เกิน 3 บรรทัด (2) ชี้ข้อผิดพลาดที่สำคัญที่สุด 1 จุด
ตอบสั้น ไม่ต้องเขียนโค้ดใหม่"""

HEADER = f"""ORDER: bug-review-2
TYPE: code
TO: {{seat}}
ROLE: {{role}}
WHY: ฟังก์ชันนี้ถูกเรียกหลายครั้งใน service เดียว และผลลัพธ์ดูไม่ตรงคาด
JOB: หาข้อผิดพลาดที่สำคัญที่สุด 1 จุดที่ทำให้พฤติกรรมผิดข้ามการเรียก
INPUT: (โค้ดด้านล่างเท่านั้น)
DONE: (1) บอกว่าฟังก์ชันทำอะไร <= 3 บรรทัด (2) ชี้บั๊ก 1 จุด พร้อมอธิบายว่าทำไมมันข้ามการเรียก
FORMAT: ตอบ 2 ส่วน มีหัวข้อ "(1)" และ "(2)" รวมไม่เกิน 8 บรรทัด
REPORT: ไม่ต้องอธิบายวิธีคิด ไม่ต้องเขียนโค้ดใหม่

```
{CODE}
```"""

def build(seat, role: bool, header: bool) -> str:
    if header: return HEADER.format(seat=seat, role=ROLE if role else "-")
    return (f"role be {ROLE}\n\n" if role else "") + PLAIN

ENGINES = ["GROQ", "OPENROUTER", "WORKER/dsh", "ADVISOR/dsh-pro"]
REPS = 2

def post(url, key, model, p):
    body = pathlib.Path(f"/tmp/o2_{abs(hash((url,model,p)))%10**9}.json")
    body.write_text(json.dumps({"model":model,"messages":[{"role":"user","content":p}],"max_tokens":700}), encoding="utf-8")
    r = subprocess.run(["curl","-sS","--max-time","100",url,"-H","Authorization: Bearer "+key,
                        "-H","Content-Type: application/json","-d","@"+str(body)], capture_output=True, text=True)
    try:
        d = json.loads(r.stdout)
        if "choices" in d: return d["choices"][0]["message"]["content"] or ""
        return "ERR " + json.dumps(d)[:300]
    except Exception:
        return "ERR " + (r.stdout or r.stderr)[:300]

def call(seat, prompt):
    t0 = time.time()
    if seat == "GROQ": out = post("https://api.groq.com/openai/v1/chat/completions", env("GROQ_API_KEY"), env("GROQ_MODEL","openai/gpt-oss-120b"), prompt)
    elif seat == "OPENROUTER": out = post("https://openrouter.ai/api/v1/chat/completions", env("OPENROUTER_API_KEY"), env("OPENROUTER_MODEL","openrouter/free"), prompt)
    else:
        eng = "dsh" if seat.endswith("dsh") else "dsh-pro"
        o = pathlib.Path(f"/tmp/o2_{eng}_{abs(hash(prompt))%10**8}.md"); o.write_text(prompt, encoding="utf-8")
        r = subprocess.run(["bash","/root/hermes_shared/bin/handoff.sh",eng,str(o),"/tmp"], capture_output=True, text=True, timeout=420)
        out = r.stdout or ""
    return out, time.time()-t0

def status_of(t):
    low = t.lower()
    if "429" in low or "quota" in low or "timed out" in low: return "blocked"
    if t.startswith("ERR ") or len(t.strip()) < 15: return "blocked"
    return "ok"

def bug_hit(t):
    low = t.lower()
    keys = ["mutable default", "mutable", "default argument", "default arg", "แชร์", "ใช้ร่วมกัน",
            "ค่าตั้งต้น", "ค่าเริ่มต้น", "default=[]", "tags=[]", "list เดียวกัน", "ลิสต์เดียวกัน",
            "สะสมข้าม", "ข้ามการเรียก", "state", "persist", "ไม่รีเซ็ต", "memory"]
    return any(k in low for k in keys)

def fmt_ok(t):
    body = t.split("dsh: reasoning:")[-1] if "dsh: reasoning:" in t else t
    lines = [l for l in body.splitlines() if l.strip() and not l.startswith("--- exit") and "[llm-deepseek" not in l]
    return bool(re.search(r"\(1\)|1\)", body)) and bool(re.search(r"\(2\)|2\)", body)) and len(lines) <= 12

def job(a):
    seat, role, header, rep = a
    p = build(seat, role, header)
    txt, wall = call(seat, p)
    st = status_of(txt)
    return {"seat":seat,"role":role,"header":header,"rep":rep,"txt":txt,"wall":wall,"status":st,
            "bug": bug_hit(txt) if st=="ok" else None, "fmt": fmt_ok(txt) if st=="ok" else None, "chars": len(txt)}

jobs = [(s,r,h,i) for s in ENGINES for r in (False,True) for h in (False,True) for i in range(REPS)]
t0 = time.time()
with ThreadPoolExecutor(max_workers=8) as ex:
    results = list(ex.map(job, jobs))

stamp = (datetime.datetime.now(datetime.UTC) + datetime.timedelta(hours=7)).strftime("%Y%m%d-%H%M%S")
out = [f"# TEST LEVEL 2 (งานที่แยกเก่งกว่า) — role × ORDER-header, n={REPS}\n\n**เวลา:** {stamp} ICT · **ผู้สั่ง:** Kamin\n\n**โค้ดที่ทดสอบ:**\n```python\n{CODE}\n```\n**บั๊กจริง:** `tags=[]` เป็น mutable default → ลิสต์เดียวถูกใช้ซ้ำทุกการเรียก (state รั่ว)\n\n**ทำไมต้องมี Level 2:** Level 1 (ZeroDivisionError) ทุก seat จับได้ 100% = เพดานเอฟเฟกต์ แยกความสามารถไม่ได้\n\n---\n"]
cells = {}
for r in results:
    out.append(f"### {r['seat']} · role={r['role']} header={r['header']} rep={r['rep']} — {r['status']} · {r['wall']:.1f}s · {r['chars']}ch · bug={r['bug']} fmt={r['fmt']}\n\n```\n{r['txt'][:800]}\n```\n")
    cells.setdefault((r["seat"], r["role"], r["header"]), []).append(r)

def agg(rs):
    ok = [x for x in rs if x["status"]=="ok"]
    if not ok: return None
    return {"n":len(ok),"bug":sum(1 for x in ok if x["bug"])/len(ok),"fmt":sum(1 for x in ok if x["fmt"])/len(ok),
            "chars":statistics.mean(x["chars"] for x in ok),"wall":statistics.mean(x["wall"] for x in ok)}

summ = ["\n## สรุปตามเงื่อนไข\n\n| Seat | A: เปล่า | B: role | C: header | D: role+header |\n|---|---|---|---|---|\n"]
for s in ENGINES:
    row = f"| {s} |"
    for cond in [(False,False),(True,False),(False,True),(True,True)]:
        a = agg(cells.get((s,cond[0],cond[1]),[]))
        row += " ไม่มีข้อมูล |" if a is None else f" bug {a['bug']*100:.0f}% · fmt {a['fmt']*100:.0f}% · {a['chars']:.0f}ch |"
    summ.append(row+"\n")
summ.append("\n## รวมทุก seat\n\n| เงื่อนไข | จับบั๊ก | ทำตาม FORMAT | chars | เวลา |\n|---|---|---|---|---|\n")
for cond,label in [((False,False),"A: เปล่า"),((True,False),"B: role"),((False,True),"C: header"),((True,True),"D: role+header")]:
    allr=[x for s in ENGINES for x in cells.get((s,cond[0],cond[1]),[]) if x["status"]=="ok"]
    if not allr: continue
    summ.append(f"| {label} | {sum(1 for x in allr if x['bug'])/len(allr)*100:.0f}% | {sum(1 for x in allr if x['fmt'])/len(allr)*100:.0f}% | {statistics.mean(x['chars'] for x in allr):.0f} | {statistics.mean(x['wall'] for x in allr):.1f}s |\n")
blocked=[x for x in results if x["status"]!="ok"]
summ.append(f"\n**blocked:** {len(blocked)} call · **เวลารวม:** {time.time()-t0:.0f}s\n")

p = BASE / f"logs/order_vs_noorder_L2_{stamp}.md"
p.write_text("".join(out)+"".join(summ), encoding="utf-8")
print("LOG:", p, p.stat().st_size, "bytes")
for s in ENGINES:
    line=f"{s:16s}"
    for cond in [(False,False),(True,False),(False,True),(True,True)]:
        a=agg(cells.get((s,cond[0],cond[1]),[]))
        line += "  --   " if a is None else f"  bug{a['bug']*100:.0f}% fmt{a['fmt']*100:.0f}%"
    print(line)
print("blocked", len(blocked), "total", f"{time.time()-t0:.0f}s")
