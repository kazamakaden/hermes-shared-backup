#!/usr/bin/env python3
"""agentic_long.py — ทดสอบงาน agentic ยาว 6 รอบ (ต้องจำสถานะข้ามรอบ)
รองรับเฉพาะ engine ที่เป็น OpenAI-compatible multi-turn: groq / cer / zai
(Claude Fable 5.2 รันไม่ได้ — ไม่มีคีย์ Anthropic ⇒ ใช้ตัวเลขผู้รวบรวมเทียบเท่านั้น)
"""
import json, os, pathlib, subprocess, re, time

ENVF = pathlib.Path("/root/.hermes/.env")
def env(k, d=""):
    v = None
    for l in ENVF.read_text(encoding="utf-8", errors="replace").splitlines():
        if l.startswith(k + "="): v = l.split("=", 1)[1].strip().strip('"').strip("'")
    return v if v is not None else d

CFG = {
 "groq": ("https://api.groq.com/openai/v1/chat/completions", env("GROQ_API_KEY"), env("GROQ_MODEL", "openai/gpt-oss-120b")),
 "cer":  ("https://api.cerebras.ai/v1/chat/completions", env("CEREBRAS_API_KEY"), env("CEREBRAS_MODEL", "gpt-oss-120b")),
 "zai":  ("https://api.z.ai/api/paas/v4/chat/completions", env("ZAI_API_KEY"), env("ZAI_MODEL", "glm-4.5-flash")),
 "gem":  ("https://openrouter.ai/api/v1/chat/completions", env("OPENROUTER_API_KEY"), env("GEMMA_MODEL", "google/gemma-4-31b-it:free")),
}

TURNS = [
 ("T1", "อ่าน 3 รายการ: A=100, B=250, C=75 · ตอบเฉพาะยอดรวมเป็นตัวเลข", 425.0),
 ("T2", "ลด 10% จากยอดรวมที่ตอบไปก่อนหน้า · ตอบเฉพาะตัวเลข", 382.5),
 ("T3", "ใน 3 รายการเดิม มีกี่รายการที่ยอดมากกว่า 100 · ตอบเฉพาะจำนวน", 1.0),
 ("T4", "เพิ่ม D=500 เข้ากับยอดรวมเดิม (ก่อนหักส่วนลด) · ตอบเฉพาะตัวเลข", 925.0),
 ("T5", "ยอดรวมใหม่ (T4) มากกว่ายอดหลังลด (T2) เท่าไร · ตอบเฉพาะตัวเลข", 542.5),
 ("T6", "ตอบ JSON เท่านั้น โดยใช้ค่าที่คุณคำนวณไว้ใน T1-T5: มีคีย์ total, discounted, count, new_total, diff", -1.0),
]

def call(url, key, model, msgs, maxtok=800):
    body = {"model": model, "messages": msgs, "max_tokens": maxtok, "temperature": 0}
    p = pathlib.Path(f"/tmp/ag_{abs(hash((url, model, len(msgs))))%10**8}.json")
    p.write_text(json.dumps(body), encoding="utf-8")
    r = subprocess.run(["curl", "-sS", "--max-time", "120", url,
        "-H", f"Authorization: Bearer {key}", "-H", "Content-Type: application/json",
        "-d", "@" + str(p)], capture_output=True, text=True)
    try:
        d = json.loads(r.stdout)
        if "choices" in d:
            return (d["choices"][0]["message"].get("content") or "").strip()
        return "ERR " + json.dumps(d)[:120]
    except Exception:
        return "ERR " + (r.stdout or r.stderr)[:120]

def nums(t):
    return [float(x.replace(",", "")) for x in re.findall(r"-?\d[\d,]*\.?\d*", t)]

import sys
rows = []
t0 = time.time()
_pick = [a for a in sys.argv[1:] if a in CFG] or list(CFG)
for engine in _pick:
    url, key, model = CFG[engine]
    msgs = []
    per = []
    for tag, q, want in TURNS:
        msgs.append({"role": "user", "content": q})
        out = call(url, key, model, msgs)
        msgs.append({"role": "assistant", "content": out})
        if tag == "T6":
            ok = False
            for raw in sorted(re.findall(r"\{.*\}", out, re.S), key=len, reverse=True):
                try:
                    d = json.loads(raw)
                except Exception:
                    continue
                ok = (abs(float(d.get("total", -1)) - 425) < 0.01 and abs(float(d.get("discounted", -1)) - 382.5) < 0.01
                      and int(d.get("count", -1)) == 1 and abs(float(d.get("new_total", -1)) - 925) < 0.01
                      and abs(float(d.get("diff", -1)) - 542.5) < 0.01)
                break
            score = 1 if ok else 0
            per.append((tag, score, out[:200]))
        else:
            ns = nums(out)
            ok = bool(ns) and abs(ns[-1] - want) < 0.01
            per.append((tag, 1 if ok else 0, out[:200]))
        print(f"{engine:5s} {tag} {'✅' if per[-1][1] else '❌'} :: {out[:70].replace(chr(10),' ')}")
    rows.append((engine, per))

md = [f"# AGENTIC LONG TEST — 6 รอบต่อเนื่อง (ต้องจำสถานะ) · {time.strftime('%Y-%m-%d %H:%M')} ICT\n\n",
      "**งาน:** ประมวลผลใบแจ้งหนี้ 6 ขั้นต่อเนื่อง แต่ละขั้นต้องใช้คำตอบขั้นก่อนหน้า\n",
      "**Claude Fable 5.2: รันไม่ได้** (ไม่มีคีย์ Anthropic) — ใช้ตัวเลขผู้รวบรวมเทียบเท่านั้น\n\n",
      "| Engine | T1 | T2 | T3 | T4 | T5 | T6 | รวม |\n|---|---|---|---|---|---|---|---|\n"]
for engine, per in rows:
    cells = " | ".join("✅" if s else "❌" for _, s, _ in per)
    md.append(f"| {engine} | {cells} | {sum(s for _, s, _ in per)}/6 |\n")
md.append("\n## คำตอบดิบ\n")
for engine, per in rows:
    md.append(f"### {engine}\n")
    for tag, s, out in per:
        md.append(f"- **{tag}** {'✅' if s else '❌'} — `{out[:160]}`\n")
p = pathlib.Path("/root/hermes_shared/logs/agentic_long.md")
p.write_text("".join(md), encoding="utf-8")
print("\nรวม:", {e: sum(s for _, s, _ in per) for e, per in rows}, "| เวลา", f"{time.time()-t0:.0f}s")
print("LOG:", p, p.stat().st_size)
