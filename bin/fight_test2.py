#!/usr/bin/env python3
"""fight_test2.py — harder canonical test: money rounding (half-up vs Python's half-even).
Expected values are computed independently here from the SPEC, not taken from any model.
"""
import json, re, subprocess, time, pathlib, sys
from decimal import Decimal, ROUND_HALF_UP

ORDER = "/root/hermes_shared/orders/fight-settle-rounding.md"
BASE = pathlib.Path("/root/hermes_shared/bench/fight2"); BASE.mkdir(parents=True, exist_ok=True)
RES = BASE / "results.jsonl"
HANDOFF = "/root/hermes_shared/bin/handoff.sh"
PRICE = {"gemini": (1.50, 7.50), "groq": (0.0, 0.0), "dsh": (0.30, 1.20), "dsh-pro": (1.32, 3.96)}

CASES = [
    (["10.005"], 250), (["0"], 250), (["-3.335"], 250), (["1234.5678"], 250),
    (["0.004"], 250), (["10.005", "-3.335", "0", "1234.5678"], 250),
    (["100"], 0), (["100"], 10000), ([], 250), (["0.005"], 100),
]


def expect(amounts, bps):
    out = []
    for a in amounts:
        amt = Decimal(a)
        fee = (amt * Decimal(bps) / Decimal(10000)).quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)
        net = (amt - fee).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        out.append(f"{net:.2f}")
    return out


def extract_code(text):
    blocks = re.findall(r"```(?:python|py)?\n(.*?)```", text, re.S)
    for b in blocks:
        if "def settle" in b:
            return b
    i = text.find("def settle")
    return text[i:] if i >= 0 else ""


def score(code):
    if not code.strip():
        return 0, 0, ["no code block"]
    ns = {}
    try:
        exec(compile(code, "<m>", "exec"), ns)
    except Exception as e:
        return 0, 0, [f"exec: {type(e).__name__}: {e}"]
    fn = ns.get("settle")
    if not callable(fn):
        return 0, 0, ["settle not defined"]
    passed = fails = 0; errs = []
    for amounts, bps in CASES:
        want = expect(amounts, bps)
        try:
            got = fn(list(amounts), bps)
            if got == want:
                passed += 1
            else:
                fails += 1; errs.append(f"{amounts}@{bps} -> {got} want {want}")
        except Exception as e:
            fails += 1; errs.append(f"{amounts}@{bps} raised {type(e).__name__}")
    return passed, fails, errs


def run_engine(engine, timeout=900):
    wd = BASE / engine; wd.mkdir(exist_ok=True)
    t0 = time.time()
    try:
        p = subprocess.run(["bash", HANDOFF, engine, ORDER, str(wd)], capture_output=True, text=True, timeout=timeout)
        out, rc = p.stdout + p.stderr, p.returncode
    except subprocess.TimeoutExpired:
        out, rc = "", 124
    wall = time.time() - t0
    code = extract_code(out)
    (wd / "model.py").write_text(code, encoding="utf-8")
    passed, fails, errs = score(code)
    tin = int(len(open(ORDER, encoding="utf-8").read()) / 3.5); tout = int(len(out) / 3.5)
    ci, co = PRICE.get(engine, (0, 0))
    row = dict(test="settle-rounding", engine=engine, wall_s=round(wall, 1), exit=rc, out_chars=len(out),
               code_chars=len(code), passed=passed, fails=fails, errors=errs[:5],
               est_in_tok=tin, est_out_tok=tout, est_cost_usd=round((tin * ci + tout * co) / 1e6, 6))
    with RES.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    return row


if __name__ == "__main__":
    for e in (sys.argv[1:] or ["gemini", "groq", "dsh", "dsh-pro"]):
        r = run_engine(e)
        print(f"[{e}] pass={r['passed']}/{r['passed']+r['fails']} wall={r['wall_s']}s out={r['out_chars']}c "
              f"cost=${r['est_cost_usd']} errs={r['errors'][:1]}", flush=True)
