#!/usr/bin/env python3
"""cf_vs_groq.py — ทดสอบ 3 เคส (impl-spec / JSON / กฎซ้อน) เทียบ Cloudflare vs Groq ก่อนเปิดใช้"""
import sys, json, subprocess, pathlib, datetime, time
sys.path.insert(0, "/root/hermes_shared/bin")
import levels11_40 as L
import sys as _s
ENGINES = (_s.argv[1:] or ["cf", "groq"])

BASE = pathlib.Path("/root/hermes_shared")
ORD = BASE / "orders"

def run(engine, text):
    p = ORD / f"_cmp_{engine.replace('/','_')}.md"
    p.write_text(text, encoding="utf-8")
    r = subprocess.run(["bash", str(BASE / "bin/handoff.sh"), engine, str(p), "/tmp"],
                       capture_output=True, text=True, timeout=420)
    out = (r.stdout or "")
    return L.clean(out), r.returncode

CASES = [("impl-spec", L.famB(11)), ("json-extract", L.famE(11)), ("rules-stack", L.famC(11))]
rows = []
t0 = time.time()
for name, (prompt, grader) in CASES:
    for engine in ENGINES:
        txt, rc = run(engine, prompt.replace("{seat}", engine))
        got, total, det = grader(txt)
        rows.append(dict(case=name, engine=engine, got=got, total=total, rc=rc, chars=len(txt), det=det[:2]))
        print(f"{name:12s} {engine:5s} {got}/{total} rc={rc} {len(txt):5d}ch " + ("OK" if got == total else str(det[:1])))

stamp = (datetime.datetime.now(datetime.UTC) + datetime.timedelta(hours=7)).strftime("%Y%m%d-%H%M%S")
md = [f"# Cloudflare Workers AI vs Groq — 3 เคสก่อนเปิดใช้ ({stamp} ICT)\n\n",
      "**Cloudflare**: `@cf/meta/llama-3.3-70b-instruct-fp8-fast` (ฟรี 10,000 neurons/วัน)\n",
      "**เกณฑ์**: ใช้ grader เดียวกับ Level 11–40 (ตัดเกรดด้วยโค้ด)\n\n",
      "| เคส | Cloudflare | Groq | หมายเหตุ |\n|---|---|---|---|\n"]
for name in ("impl-spec", "json-extract", "rules-stack"):
    cf = next(r for r in rows if r["case"] == name and r["engine"] == ENGINES[0])
    gq = next(r for r in rows if r["case"] == name and r["engine"] == ENGINES[-1])
    md.append(f"| {name} | {cf['got']}/{cf['total']} | {gq['got']}/{gq['total']} | {'เท่ากัน' if cf['got']==gq['got'] else 'ต่าง'} |\n")
cft = sum(r["got"] for r in rows if r["engine"] == ENGINES[0]); cfm = sum(r["total"] for r in rows if r["engine"] == ENGINES[0])
gqt = sum(r["got"] for r in rows if r["engine"] == ENGINES[-1]); gqm = sum(r["total"] for r in rows if r["engine"] == ENGINES[-1])
md.append(f"\n**รวม:** Cloudflare {cft}/{cfm} ({cft/cfm*100:.0f}%) · Groq {gqt}/{gqm} ({gqt/gqm*100:.0f}%) · เวลา {time.time()-t0:.0f}s\n")
out = BASE / f"logs/cf_vs_groq_{stamp}.md"
out.write_text("".join(md), encoding="utf-8")
(out.with_suffix(".json")).write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
print("\nรวม: cf", f"{cft}/{cfm}", "| groq", f"{gqt}/{gqm}")
print("LOG:", out, out.stat().st_size)
