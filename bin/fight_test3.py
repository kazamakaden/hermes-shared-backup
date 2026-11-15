#!/usr/bin/env python3
"""fight_test3.py — hard canonical test: wildcard matcher + 2000-char stress.
Expected values written by the PLANNER; stress case is timed.
"""
import json, re, subprocess, time, pathlib, sys

ORDER = "/root/hermes_shared/orders/fight-wildcard.md"
BASE = pathlib.Path("/root/hermes_shared/bench/fight3"); BASE.mkdir(parents=True, exist_ok=True)
RES = BASE / "results.jsonl"
HANDOFF = "/root/hermes_shared/bin/handoff.sh"
PRICE = {"gemini": (1.50, 7.50), "groq": (0.0, 0.0), "dsh": (0.30, 1.20), "dsh-pro": (1.32, 3.96)}

CASES = [
    ("aXXbYYc", "a*b*c", True), ("abc", "a*b*c", True), ("ac", "a*b*c", False),
    ("", "*", True), ("", "?", False), ("abc", "a?c", True), ("ac", "a?c", False),
    ("xyz", "**", True), ("bba", "*a*", True), ("aa", "a*a", True), ("a", "a*a", False),
    ("", "", True), ("a", "", False), ("x", "*?", True), ("", "*?", False),
    ("a/b", "a*b", True), ("a", "A*", False), ("abc.txt", "*.txt", True),
]
STRESS = [("a" * 2000, "*" + "a" * 2000, True), ("a" * 2000, "*" + "b" * 2000, False),
          ("ab" * 1000, "*" + "ab" * 1000 + "*", True)]


def extract_code(text):
    blocks = re.findall(r"```(?:python|py)?\n(.*?)```", text, re.S)
    for b in blocks:
        if "def wildcard_match" in b:
            return b
    i = text.find("def wildcard_match")
    return text[i:] if i >= 0 else ""


def score(code):
    if not code.strip():
        return 0, 0, ["no code block"]
    ns = {}
    try:
        exec(compile(code, "<m>", "exec"), ns)
    except Exception as e:
        return 0, 0, [f"exec: {type(e).__name__}: {e}"]
    fn = ns.get("wildcard_match")
    if not callable(fn):
        return 0, 0, ["wildcard_match not defined"]
    passed = fails = 0; errs = []
    for s, p, want in CASES:
        try:
            got = fn(s, p)
            if got is want or got == want:
                passed += 1
            else:
                fails += 1; errs.append(f"{s!r}/{p!r} -> {got} want {want}")
        except Exception as e:
            fails += 1; errs.append(f"{s!r}/{p!r} raised {type(e).__name__}")
    for s, p, want in STRESS:
        t0 = time.time()
        try:
            got = fn(s, p); dt = time.time() - t0
            if got == want and dt < 5:
                passed += 1
            else:
                fails += 1; errs.append(f"stress len{len(s)} -> {got} in {dt:.2f}s")
        except Exception as e:
            fails += 1; errs.append(f"stress len{len(s)} raised {type(e).__name__} (5s budget)")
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
    row = dict(test="wildcard", engine=engine, wall_s=round(wall, 1), exit=rc, out_chars=len(out),
               code_chars=len(code), passed=passed, fails=fails, errors=errs[:5],
               est_in_tok=tin, est_out_tok=tout, est_cost_usd=round((tin * ci + tout * co) / 1e6, 6))
    with RES.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    return row


if __name__ == "__main__":
    for e in (sys.argv[1:] or ["gemini", "groq", "dsh", "dsh-pro"]):
        r = run_engine(e)
        print(f"[{e}] pass={r['passed']}/{r['passed']+r['fails']} wall={r['wall_s']}s out={r['out_chars']}c "
              f"cost=${r['est_cost_usd']} errs={r['errors'][:2]}", flush=True)
