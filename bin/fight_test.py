#!/usr/bin/env python3
"""fight_test.py — canonical apples-to-apples test across team engines.
Runs the SAME order through each engine, extracts the code block, and scores it
against ONE canonical test file written by the PLANNER (not the tests the model wrote).
"""
import json, re, subprocess, time, pathlib, sys

ORDER = "/root/hermes_shared/orders/fight-parse-duration.md"
BASE = pathlib.Path("/root/hermes_shared/bench/fight"); BASE.mkdir(parents=True, exist_ok=True)
RES = BASE / "results.jsonl"
HANDOFF = "/root/hermes_shared/bin/handoff.sh"

CASES = [("90m", 5400), ("1h30m", 5400), ("45s", 45), ("3h", 10800),
         ("2d5h10m30s", 2 * 86400 + 5 * 3600 + 10 * 60 + 30), ("0s", 0), (" 2h ", 7200)]
BAD = ["", "30m1h", "1h30h", "1x", "1H"]

# per 1M tokens: (input, output) peak list price
PRICE = {"gemini": (1.50, 7.50), "groq": (0.0, 0.0), "dsh": (0.30, 1.20), "dsh-pro": (1.32, 3.96)}


def extract_code(text):
    blocks = re.findall(r"```(?:python|py)?\n(.*?)```", text, re.S)
    for b in blocks:
        if "def parse_duration" in b:
            return b
    # fallback: raw text from first 'def parse_duration'
    i = text.find("def parse_duration")
    return text[i:] if i >= 0 else ""


def score(code):
    if not code.strip():
        return 0, 0, ["no code block found"]
    ns = {}
    try:
        exec(compile(code, "<model>", "exec"), ns)
    except Exception as e:
        return 0, 0, [f"exec error: {type(e).__name__}: {e}"]
    fn = ns.get("parse_duration")
    if not callable(fn):
        return 0, 0, ["parse_duration not defined"]
    passed = fails = 0
    errs = []
    for s, want in CASES:
        try:
            got = fn(s)
            if got == want and isinstance(got, int):
                passed += 1
            else:
                fails += 1; errs.append(f"{s!r} -> {got!r} (want {want})")
        except Exception as e:
            fails += 1; errs.append(f"{s!r} raised {type(e).__name__}")
    for s in BAD:
        try:
            fn(s); fails += 1; errs.append(f"{s!r} should raise ValueError, returned")
        except ValueError:
            passed += 1
        except Exception as e:
            fails += 1; errs.append(f"{s!r} raised {type(e).__name__} not ValueError")
    return passed, fails, errs


def run_engine(engine, timeout=900):
    wd = BASE / engine; wd.mkdir(exist_ok=True)
    t0 = time.time()
    try:
        p = subprocess.run(["bash", HANDOFF, engine, ORDER, str(wd)],
                           capture_output=True, text=True, timeout=timeout)
        out, rc = p.stdout + p.stderr, p.returncode
    except subprocess.TimeoutExpired:
        out, rc = "", 124
    wall = time.time() - t0
    code = extract_code(out)
    (wd / "model.py").write_text(code, encoding="utf-8")
    passed, fails, errs = score(code)
    tin = int(len(open(ORDER, encoding="utf-8").read()) / 3.5)
    tout = int(len(out) / 3.5)
    ci, co = PRICE.get(engine, (0, 0))
    cost = (tin * ci + tout * co) / 1e6
    row = dict(engine=engine, wall_s=round(wall, 1), exit=rc, out_chars=len(out),
               code_chars=len(code), passed=passed, fails=fails, errors=errs[:6],
               est_in_tok=tin, est_out_tok=tout, est_cost_usd=round(cost, 6))
    with RES.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    return row


if __name__ == "__main__":
    engines = sys.argv[1:] or ["gemini", "groq", "dsh", "dsh-pro"]
    for e in engines:
        r = run_engine(e)
        print(f"[{e}] pass={r['passed']}/{r['passed']+r['fails']} wall={r['wall_s']}s "
              f"out={r['out_chars']}c cost=${r['est_cost_usd']} errs={r['errors'][:2]}", flush=True)
