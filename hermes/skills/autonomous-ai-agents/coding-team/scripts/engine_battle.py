#!/usr/bin/env python3
"""engine_battle.py — run ONE order through several engines and score every answer
against a grader YOU wrote (never against tests the model wrote for itself).

usage:
  engine_battle.py --order orders/x.md --symbol solve --grader graders/x.py \\
                   [--engines gemini,groq,dsh,dsh-pro] [--outdir bench/battle] [--timeout 900]

grader module contract (a plain .py file):
    def check(ns) -> list[tuple[str, bool]]:
        '''ns is the namespace after exec() of the model's code block.
        Return [(case_name, passed), ...]; raise nothing yourself - wrap your own calls.'''

Runs on the HOST (needs /root/.hermes/.env + dsh): copy to /root/hermes_shared/bin/ and run over ssh.
Prints one line per engine and appends a JSON row per engine to <outdir>/results.jsonl.
"""
import argparse, importlib.util, json, pathlib, re, subprocess, time

HANDOFF = "/root/hermes_shared/bin/handoff.sh"
# peak list prices per 1M tokens (input, output) — edit when provider pricing changes
PRICE = {"gemini": (1.50, 7.50), "groq": (0.0, 0.0),
         "openrouter": (0.0, 0.0), "dsh": (0.30, 1.20), "dsh-pro": (1.32, 3.96)}


def load_grader(path):
    spec = importlib.util.spec_from_file_location("grader", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def extract(text, symbol):
    """Longest complete fenced block containing `symbol`.
    Reasoning engines draft the answer 2-5 times in one reply; the first block is
    often a truncated draft, so taking the first one reports a false failure."""
    blocks = [b for b in re.findall(r"```(?:python|py)?\n(.*?)```", text, re.S) if symbol in b]
    if blocks:
        return max(blocks, key=len)
    i = text.find(symbol)
    return text[i:] if i >= 0 else ""   # unterminated fence -> likely truncated


def run(engine, order, outdir, timeout):
    wd = outdir / engine
    wd.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    try:
        p = subprocess.run(["bash", HANDOFF, engine, order, str(wd)],
                           capture_output=True, text=True, timeout=timeout)
        out, rc = p.stdout + p.stderr, p.returncode
    except subprocess.TimeoutExpired:
        out, rc = "", 124
    return out, rc, time.time() - t0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--order", required=True)
    ap.add_argument("--symbol", required=True, help="function/class name the block must contain")
    ap.add_argument("--grader", required=True)
    ap.add_argument("--engines", default="gemini,groq,dsh,dsh-pro")
    ap.add_argument("--outdir", default="bench/battle")
    ap.add_argument("--timeout", type=int, default=900)
    a = ap.parse_args()

    order = str(pathlib.Path(a.order).resolve())
    outdir = pathlib.Path(a.outdir); outdir.mkdir(parents=True, exist_ok=True)
    grader = load_grader(a.grader)
    order_chars = len(pathlib.Path(order).read_text(encoding="utf-8"))

    for engine in a.engines.split(","):
        engine = engine.strip()
        if not engine:
            continue
        out, rc, wall = run(engine, order, outdir, a.timeout)
        code = extract(out, a.symbol)
        (outdir / engine / "model.py").write_text(code, encoding="utf-8")
        ns = {}
        try:
            exec(compile(code, "<model>", "exec"), ns)
            cases = grader.check(ns)
        except Exception as e:                                  # exec or grader blew up
            cases = [(f"error: {type(e).__name__}: {e}", False)]
        passed = sum(1 for _, ok in cases if ok)
        failed = [n for n, ok in cases if not ok]
        ci, co = PRICE.get(engine, (0, 0))
        tin, tout = int(order_chars / 3.5), int(len(out) / 3.5)
        row = dict(engine=engine, passed=passed, total=len(cases), fails=failed[:6],
                   wall_s=round(wall, 1), exit=rc, out_chars=len(out), code_chars=len(code),
                   est_cost_usd=round((tin * ci + tout * co) / 1e6, 6))
        with (outdir / "results.jsonl").open("a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
        print(f"[{engine}] pass={passed}/{len(cases)} wall={row['wall_s']}s out={row['out_chars']}c "
              f"code={row['code_chars']}c cost=${row['est_cost_usd']} fails={failed[:3]}", flush=True)

    print(f"\nrows appended to {outdir/'results.jsonl'}")
    print("Reminder: a total sweep of this kind costs cents — quote chars/task next to $/task, "
          "and label any vendor-side model as benchmark-sourced, not measured.")


if __name__ == "__main__":
    main()
