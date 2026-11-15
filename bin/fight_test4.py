#!/usr/bin/env python3
"""fight_test4.py — medium task: TTLCache (capacity + LRU + expiry + stats), fake clock."""
import json, re, subprocess, time, pathlib, sys

ORDER = "/root/hermes_shared/orders/fight-ttlcache.md"
BASE = pathlib.Path("/root/hermes_shared/bench/fight4"); BASE.mkdir(parents=True, exist_ok=True)
RES = BASE / "results.jsonl"
HANDOFF = "/root/hermes_shared/bin/handoff.sh"
PRICE = {"gemini": (1.50, 7.50), "groq": (0.0, 0.0), "dsh": (0.30, 1.20), "dsh-pro": (1.32, 3.96)}


def checks(fn_cls):
    """Returns list of (name, ok) using a fake clock."""
    out = []
    def ok(name, cond): out.append((name, bool(cond)))

    class C:  # fake clock
        t = 1000.0
    clock = lambda: C.t

    c = fn_cls(2, 10, clock)
    c.set("a", 1); c.set("b", 2)
    ok("get hit", c.get("a") == 1)
    ok("miss default None", c.get("zz") is None)
    ok("miss custom default", c.get("zz2", "d") == "d")
    ok("len=2", len(c) == 2)

    C.t += 11  # both expired
    ok("expired -> default", c.get("a", "gone") == "gone")
    ok("len drops expired", len(c) == 0)

    c2 = fn_cls(2, 10, clock)
    c2.set("x", 1); c2.set("y", 2)
    c2.get("x")           # x becomes MRU -> y is LRU
    c2.set("z", 3)        # evicts y
    ok("LRU evicted", c2.get("y", "no") == "no")
    ok("x survived", c2.get("x") == 1)
    ok("z present", c2.get("z") == 3)

    c3 = fn_cls(2, 10, clock)
    c3.set("k", 1); c3.set("k", 2)
    ok("update no evict", c3.get("k") == 2)

    c4 = fn_cls(2, 10, clock)
    c4.set("e", 1)
    C.t += 5; c4.set("e", 9)      # refresh expiry at t+5
    C.t += 6                      # t+11, 6s after refresh -> alive
    ok("set refreshes ttl", c4.get("e") == 9)

    c5 = fn_cls(2, 10, clock)
    c5.set("a", 1)
    c5.get("a"); c5.get("nope"); C.t += 20; c5.get("a")
    s = c5.stats()
    ok("stats hit", s.get("hits") == 1)
    ok("stats miss", s.get("misses") == 2)
    ok("stats expiration", s.get("expirations") == 1)

    c6 = fn_cls(1, 100, clock)
    c6.set("p", 1); c6.set("q", 2)
    ok("evictions counted", c6.stats().get("evictions") == 1)
    return out


def extract_code(text):
    blocks = [b for b in re.findall(r"```(?:python|py)?\n(.*?)```", text, re.S) if "class TTLCache" in b]
    if blocks:
        # reasoning models often draft 2-5 times in one answer: take the most complete block
        return max(blocks, key=len)
    i = text.find("class TTLCache")
    return text[i:] if i >= 0 else ""


def score(code):
    if not code.strip():
        return 0, 0, ["no code block"]
    ns = {}
    try:
        exec(compile(code, "<m>", "exec"), ns)
    except Exception as e:
        return 0, 0, [f"exec: {type(e).__name__}: {e}"]
    cls = ns.get("TTLCache")
    if not callable(cls):
        return 0, 0, ["TTLCache not defined"]
    try:
        res = checks(cls)
    except Exception as e:
        return 0, 0, [f"checks aborted: {type(e).__name__}: {e}"]
    passed = sum(1 for _, v in res if v)
    fails = [(n) for n, v in res if not v]
    return passed, len(fails), fails[:6]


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
    row = dict(test="ttlcache", engine=engine, wall_s=round(wall, 1), exit=rc, out_chars=len(out),
               code_chars=len(code), passed=passed, fails=fails, errors=errs,
               est_in_tok=tin, est_out_tok=tout, est_cost_usd=round((tin * ci + tout * co) / 1e6, 6))
    with RES.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    return row


if __name__ == "__main__":
    for e in (sys.argv[1:] or ["gemini", "groq", "dsh", "dsh-pro"]):
        r = run_engine(e)
        print(f"[{e}] pass={r['passed']}/{r['passed']+r['fails']} wall={r['wall_s']}s out={r['out_chars']}c "
              f"cost=${r['est_cost_usd']} fails={r['errors'][:4]}", flush=True)
