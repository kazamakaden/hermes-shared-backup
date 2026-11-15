#!/usr/bin/env python3
"""fight_test5.py — L3 multi-file task: bank package (idempotency, atomicity, persistence).
The model must emit 3 files with '# FILE: <path>' markers; we materialise them and run OUR suite.
"""
import json, re, subprocess, sys, tempfile, time, pathlib, shutil

ORDER = "/root/hermes_shared/orders/fight-bank-l3.md"
BASE = pathlib.Path("/root/hermes_shared/bench/fight5"); BASE.mkdir(parents=True, exist_ok=True)
RES = BASE / "results.jsonl"
HANDOFF = "/root/hermes_shared/bin/handoff.sh"
PRICE = {"gemini": (1.50, 7.50), "groq": (0.0, 0.0), "dsh": (0.30, 1.20), "dsh-pro": (1.32, 3.96)}


def parse_files(text):
    files = {}
    for block in re.findall(r"```(?:python|py)?\n(.*?)```", text, re.S):
        m = re.search(r"^\s*#\s*FILE:\s*(\S+)\s*$", block, re.M)
        if m:
            path = m.group(1)
            body = block[m.end():]
            files[path] = body.lstrip("\n")
    return files


SUITE = r'''
import json, os, tempfile
import bank
from bank import Bank, Account, AccountError

results = []
def ck(name, fn):
    try:
        fn(); results.append((name, True, ""))
    except AssertionError as e:
        results.append((name, False, str(e)))
    except Exception as e:
        results.append((name, False, f"{type(e).__name__}: {e}"))

def new_bank():
    return Bank()

def t_open():
    b = new_bank(); a = b.open_account("k")
    assert a.balance_cents == 0, a.balance_cents
    try:
        b.open_account("k"); raise AssertionError("duplicate id allowed")
    except ValueError: pass

def t_deposit():
    b = new_bank(); b.open_account("k")
    assert b.deposit("k", 500) == 500
    assert b.balances()["k"] == 500
    for bad in (0, -5, 1.5, "5"):
        try:
            b.deposit("k", bad); raise AssertionError(f"accepted {bad!r}")
        except ValueError: pass

def t_unknown():
    b = new_bank()
    try:
        b.deposit("nope", 10); raise AssertionError("no AccountError")
    except AccountError: pass

def t_withdraw():
    b = new_bank(); b.open_account("k"); b.deposit("k", 100)
    assert b.withdraw("k", 40) == 60
    before = b.balances()["k"]
    try:
        b.withdraw("k", 1000); raise AssertionError("no AccountError")
    except AccountError: pass
    assert b.balances()["k"] == before, "balance changed on failed withdraw"

def t_transfer():
    b = new_bank(); b.open_account("a"); b.open_account("c")
    b.deposit("a", 1000)
    assert b.transfer("a", "c", 300) == "ok"
    bal = b.balances()
    assert bal["a"] == 700 and bal["c"] == 300, bal
    assert b.total() == 1000

def t_atomic():
    b = new_bank(); b.open_account("a"); b.open_account("c"); b.deposit("a", 100)
    try:
        b.transfer("a", "c", 500); raise AssertionError("no AccountError")
    except AccountError: pass
    bal = b.balances()
    assert bal["a"] == 100 and bal["c"] == 0, bal

def t_idem():
    b = new_bank(); b.open_account("a"); b.open_account("c"); b.deposit("a", 1000)
    assert b.transfer("a", "c", 400, idem_key="X1") == "ok"
    assert b.transfer("a", "c", 400, idem_key="X1") == "replayed"
    bal = b.balances()
    assert bal["a"] == 600 and bal["c"] == 400, bal

def t_txns():
    b = new_bank(); b.open_account("a"); b.open_account("c"); b.deposit("a", 500)
    b.transfer("a", "c", 200)
    acc = b  # reach accounts through balances + txns via attribute if exposed
    tx_a = None
    for attr in ("accounts", "_accounts"):
        if hasattr(b, attr):
            tx_a = getattr(b, attr)["a"].txns
            break
    assert tx_a is not None, "no accounts registry exposed"
    assert any(t.get("kind") == "transfer" and t.get("cents") == 200 for t in tx_a), tx_a

def t_persist():
    d = tempfile.mkdtemp(); p = os.path.join(d, "b.json")
    b = Bank(p); b.open_account("a"); b.deposit("a", 777)
    b.save()
    assert os.path.exists(p), "file not written"
    b2 = Bank(p); b2.load()
    assert b2.balances().get("a") == 777, b2.balances()

for name, fn in [("open", t_open), ("deposit", t_deposit), ("unknown", t_unknown),
                 ("withdraw", t_withdraw), ("transfer", t_transfer), ("atomic", t_atomic),
                 ("idempotency", t_idem), ("txns", t_txns), ("persist", t_persist)]:
    ck(name, fn)

print(json.dumps([{"n": n, "ok": o, "e": e} for n, o, e in results]))
'''


def score(files):
    if not files:
        return 0, 0, ["no FILE: blocks"]
    missing = [f for f in ("bank/__init__.py", "bank/models.py", "bank/bank.py")
               if not any(k.endswith(f.split("/")[-1]) for k in files)]
    work = pathlib.Path(tempfile.mkdtemp(prefix="bank5_"))
    try:
        for path, body in files.items():
            p = work / path
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(body, encoding="utf-8")
        if not (work / "bank" / "__init__.py").exists():
            return 0, 0, [f"no bank/__init__.py (got {list(files)})"]
        (work / "_suite.py").write_text(SUITE, encoding="utf-8")
        pr = subprocess.run([sys.executable, "_suite.py"], cwd=str(work),
                            capture_output=True, text=True, timeout=60)
        if pr.returncode != 0:
            return 0, 0, [f"import/run failed: {(pr.stderr or pr.stdout).strip()[-300:]}"]
        rows = json.loads(pr.stdout.strip().splitlines()[-1])
        passed = sum(1 for r in rows if r["ok"])
        fails = [f'{r["n"]}: {r["e"]}'[:90] for r in rows if not r["ok"]]
        return passed, len(fails), fails
    except subprocess.TimeoutExpired:
        return 0, 9, ["suite timed out (60s)"]
    finally:
        shutil.rmtree(work, ignore_errors=True)


def run_engine(engine, timeout=900):
    wd = BASE / engine; wd.mkdir(exist_ok=True)
    t0 = time.time()
    try:
        p = subprocess.run(["bash", HANDOFF, engine, ORDER, str(wd)], capture_output=True, text=True, timeout=timeout)
        out, rc = p.stdout + p.stderr, p.returncode
    except subprocess.TimeoutExpired:
        out, rc = "", 124
    wall = time.time() - t0
    (wd / "raw.txt").write_text(out, encoding="utf-8")
    files = parse_files(out)
    for path, body in files.items():
        fp = wd / path.replace("/", "__")
        fp.write_text(body, encoding="utf-8")
    passed, fails, errs = score(files)
    tin = int(len(open(ORDER, encoding="utf-8").read()) / 3.5); tout = int(len(out) / 3.5)
    ci, co = PRICE.get(engine, (0, 0))
    row = dict(test="bank-l3", engine=engine, wall_s=round(wall, 1), exit=rc, out_chars=len(out),
               files=sorted(files), passed=passed, fails=fails, errors=errs[:5],
               est_in_tok=tin, est_out_tok=tout, est_cost_usd=round((tin * ci + tout * co) / 1e6, 6))
    with RES.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    return row


if __name__ == "__main__":
    for e in (sys.argv[1:] or ["groq", "dsh", "dsh-pro"]):
        r = run_engine(e)
        print(f"[{e}] pass={r['passed']}/{r['passed']+r['fails']} files={r['files']} wall={r['wall_s']}s "
              f"cost=${r['est_cost_usd']} fails={r['errors'][:3]}", flush=True)
