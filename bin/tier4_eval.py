#!/usr/bin/env python3
"""tier4_eval.py — วัดว่า 'thinking mode' (DeepSeek V4 Pro) ดีกว่า Flash กี่ % บนงานที่ตรวจได้
ผล -> bench/tier4/results.jsonl
"""
import json, re, subprocess, sys, time, pathlib

ORDER = "/root/hermes_shared/orders/tier4-eval.md"
BASE = pathlib.Path("/root/hermes_shared/bench/tier4"); BASE.mkdir(parents=True, exist_ok=True)
RES = BASE / "results.jsonl"
HANDOFF = "/root/hermes_shared/bin/handoff.sh"
PRICE = {"dsh": (0.30, 1.20), "dsh-pro": (1.32, 3.96), "groq": (0.0, 0.0), "gemini": (1.50, 7.50)}

EXPECTED = ["3", "1091.40", "วันจันทร์", "5", "9", "31375", "5", "1048576", "02:02", "10", "208.33", "42"]
ALIASES = {2: ["1091.4", "1091.40", "1,091.40"], 10: ["208.33", "208.3"], 8: ["02:02", "2:02"]}


def norm(v):
    s = str(v).strip().lower().replace(",", "").replace("บาท", "").replace("ครั้ง", "").replace("ตัว", "")
    s = s.replace("น.", "").replace("น", "").strip()
    return s


def grade(raw):
    # หา array ที่ parse ได้และมี 12 ค่า — ใช้ตัวสุดท้าย (โมเดลมักมี [1] citation หรือวงเล็บอื่นก่อนหน้า)
    best = None
    for m in re.finditer(r"\[[^\[\]]*\]", raw, re.S):
        try:
            vals = json.loads(m.group(0))
        except json.JSONDecodeError:
            continue
        if isinstance(vals, list) and len(vals) == 12:
            best = vals
    if best is None:
        return 0, ["no 12-item JSON array found"]
    vals = best
    ok, errs = 0, []
    for i, (got, want) in enumerate(zip(vals, EXPECTED), 1):
        g = norm(got)
        acc = {norm(want)} | {norm(a) for a in ALIASES.get(i, [])}
        if g in acc:
            ok += 1
        else:
            errs.append(f"Q{i}: got {got!r} want {want}")
    return ok, errs


def run(engine, timeout=600):
    wd = BASE / engine; wd.mkdir(exist_ok=True)
    t0 = time.time()
    try:
        p = subprocess.run(["bash", HANDOFF, engine, ORDER, str(wd)], capture_output=True, text=True, timeout=timeout)
        out = p.stdout + p.stderr
    except subprocess.TimeoutExpired:
        out = ""
    wall = time.time() - t0
    (wd / "raw.txt").write_text(out, encoding="utf-8")
    ok, errs = grade(out)
    tin = int(len(open(ORDER, encoding="utf-8").read()) / 3.5); tout = int(len(out) / 3.5)
    ci, co = PRICE.get(engine, (0, 0))
    row = dict(test="tier4-reasoning", engine=engine, passed=ok, total=12, wall_s=round(wall, 1),
               out_chars=len(out), est_in_tok=tin, est_out_tok=tout,
               est_cost_usd=round((tin * ci + tout * co) / 1e6, 6), errors=errs[:6])
    with RES.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    return row


if __name__ == "__main__":
    engs = sys.argv[1:] or ["dsh", "dsh-pro", "groq"]
    for e in engs:
        r = run(e)
        print(f"[{e}] {r['passed']}/12  wall={r['wall_s']}s  cost=${r['est_cost_usd']}  errs={r['errors'][:3]}", flush=True)
