#!/usr/bin/env python3
"""role_vs_norole.py — ทดสอบจริง: AI ไม่มีบทบาท vs มีบทบาท (ทุก seat)
งานเดียว: หาข้อผิดพลาดในโค้ด 1 จุด + อธิบายสั้น
วัด: หาบั๊กได้ไหม (คีย์เวิร์ด), ทำตามรูปแบบไหม, ความยาว, เวลา
"""
import json, pathlib, subprocess, time, re, datetime
from concurrent.futures import ThreadPoolExecutor

BASE = pathlib.Path("/root/hermes_shared"); ENVF = pathlib.Path("/root/.hermes/.env")
def env(k, d=""):
    val = None
    for l in ENVF.read_text(encoding="utf-8", errors="replace").splitlines():
        if l.startswith(k + "="):
            val = l.split("=", 1)[1].strip().strip('"').strip("'")   # บรรทัดหลังสุดชนะ (ตรงกับ shell)
    return val if val is not None else d

CODE = """def average(nums):
    total = 0
    for n in nums:
        total += n
    return total / len(nums)"""

TASK = f"""โค้ดนี้:
```
{CODE}
```

งาน: (1) บอกว่าฟังก์ชันนี้ทำอะไร ไม่เกิน 3 บรรทัด (2) ชี้ข้อผิดพลาดที่สำคัญที่สุด 1 จุด
ตอบสั้น ไม่ต้องเขียนโค้ดใหม่"""

ROLE = "role be ร็อบ ไพก์ — senior code reviewer ที่จับข้อผิดพลาดเชิงขอบเขต (edge case) ก่อนเรื่องสไตล์\n\n"

ENGINES = {
 "CODER/gemini": "gemini",
 "GROQ": "groq",
 "OPENROUTER": "openrouter",
 "WORKER/dsh": "dsh",
 "ADVISOR/dsh-pro": "dsh-pro",
}

def run_gemini(p):
    ks = env("GEMINI_API_KEY")
    body = pathlib.Path("/tmp/g_body.json"); body.write_text(json.dumps({"contents":[{"parts":[{"text":p}]}]}), encoding="utf-8")
    r = subprocess.run(["curl","-sS","--max-time","150",
        f"https://generativelanguage.googleapis.com/v1beta/models/gemini-4-hydrogen:generateContent?key={ks}",
        "-H","Content-Type: application/json","-d","@/tmp/g_body.json"], capture_output=True, text=True)
    try:
        d = json.loads(r.stdout); return d["candidates"][0]["content"]["parts"][0]["text"]
    except Exception:
        return (r.stdout or r.stderr)[:400]

def run_openai_like(url, key, model, p):
    body = pathlib.Path(f"/tmp/o_body_{abs(hash((url, model, p)))%10**8}.json")
    body.write_text(json.dumps({"model":model,"messages":[{"role":"user","content":p}],"max_tokens":700}), encoding="utf-8")
    r = subprocess.run(["curl","-sS","--max-time","90",url,"-H","Authorization: Bearer "+key,
        "-H","Content-Type: application/json","-d","@"+str(body)], capture_output=True, text=True)
    try:
        d = json.loads(r.stdout); return d["choices"][0]["message"]["content"]
    except Exception:
        return (r.stdout or r.stderr)[:400]

def call(engine, prompt):
    t0 = time.time()
    if engine == "gemini":
        out = run_gemini(prompt)
    elif engine == "groq":
        out = run_openai_like("https://api.groq.com/openai/v1/chat/completions", env("GROQ_API_KEY"), env("GROQ_MODEL","openai/gpt-oss-120b"), prompt)
    elif engine == "openrouter":
        out = run_openai_like("https://openrouter.ai/api/v1/chat/completions", env("OPENROUTER_API_KEY"), env("OPENROUTER_MODEL","openrouter/free"), prompt)
    else:
        # dsh รับ prompt เป็น arg จึงเขียนลงไฟล์ order แล้วใช้ handoff.sh เพื่อไม่ชน arg limit
        order = pathlib.Path(f"/tmp/role_{engine}.md"); order.write_text(prompt, encoding="utf-8")
        r = subprocess.run(["bash","/root/hermes_shared/bin/handoff.sh", engine, str(order), "/tmp"],
            capture_output=True, text=True, timeout=420)
        out = r.stdout
    return (out or ""), time.time() - t0

BUG = ["len(nums)", "ศูนย์", "ว่าง", "empty", "zero", "0", "หารด้วย", "division", "ZeroDivision", "ไม่มีการตรวจ"]
FMT = re.compile(r"^.*$", re.M)

def score(txt):
    low = txt.lower()
    hit = [b for b in BUG if b.lower() in low]
    strong = any(k in low for k in ["zero", "ศูนย์", "ว่าง", "empty", "zero division", "zerodivision", "หารด้วย"])
    lines = [l for l in txt.strip().splitlines() if l.strip()]
    return {"bug": strong, "kw": hit[:3], "lines": len(lines), "chars": len(txt)}

def job(item):
    eng_name, engine = item
    res = {}
    for cond, prompt in (("no_role", TASK), ("with_role", ROLE + TASK)):
        txt, wall = call(engine, prompt)
        txt = txt or "(ว่าง — engine ไม่ตอบหรือติด quota)"
        res[cond] = {"txt": txt.strip(), "wall": wall, **score(txt)}
    return eng_name, res

t0 = time.time()
with ThreadPoolExecutor(max_workers=5) as ex:
    results = dict(ex.map(job, ENGINES.items()))

stamp = (datetime.datetime.now(datetime.UTC) + datetime.timedelta(hours=7)).strftime("%Y%m%d-%H%M%S")
out = [f"# TEST: AI ไม่มีบทบาท (no role) vs มีบทบาท (role) — ทุก seat\n\n**เวลา:** {stamp} ICT · **ผู้สั่ง:** Kamin\n\n**งานที่ใช้ทดสอบ (งานเดียว เหมือนกันทุกตัว):**\n\n```python\n{CODE}\n```\n\n**เกณฑ์:** (1) จับบั๊ก ZeroDivisionError เมื่อ list ว่าง ได้หรือไม่ (2) ความยาว/รูปแบบ (3) เวลา\n\n---\n"]
rows = []
for name, r in results.items():
    a, b = r["no_role"], r["with_role"]
    rows.append((name, a, b))
    out.append(f"## {name}\n")
    for cond, label in ((a, "ไม่กำหนดบทบาท"), (b, "กำหนดบทบาท (Rob Pike)")):
        out.append(f"### {label} — {cond['wall']:.1f}s · {cond['chars']} chars · {cond['lines']} บรรทัด · จับบั๊ก={'✅' if cond['bug'] else '❌'}\n\n```\n{cond['txt'][:1500]}\n```\n")
    out.append("---\n")

out.append("## สรุป\n\n| Seat | no-role จับบั๊ก | role จับบั๊ก | no-role เวลา | role เวลา | no-role chars | role chars |\n|---|---|---|---|---|---|---|\n")
nb = sum(1 for _, a, b in rows if a["bug"]); rb = sum(1 for _, a, b in rows if b["bug"])
for name, a, b in rows:
    out.append(f"| {name} | {'✅' if a['bug'] else '❌'} | {'✅' if b['bug'] else '❌'} | {a['wall']:.1f}s | {b['wall']:.1f}s | {a['chars']} | {b['chars']} |\n")
out.append(f"\n**จับบั๊กได้:** no-role {nb}/{len(rows)} · with-role {rb}/{len(rows)} · **เวลารวม:** {time.time()-t0:.0f}s\n")

p = BASE / f"logs/role_vs_norole_{stamp}.md"
p.write_text("".join(out), encoding="utf-8")
print("LOG:", p, p.stat().st_size, "bytes")
for name, a, b in rows:
    print(f"{name:16s} no_role bug={a['bug']} {a['wall']:5.1f}s {a['chars']:4d}ch | with_role bug={b['bug']} {b['wall']:5.1f}s {b['chars']:4d}ch")
print(f"total {time.time()-t0:.0f}s")
