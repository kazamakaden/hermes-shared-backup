#!/usr/bin/env python3
"""ds_battery.py — รันชุดทดสอบ 5 ตัวกับ DeepSeek API ตรง ๆ (model deepseek-flash = 1214)
score ด้วย scorer เดิมของทีม (import fight_test*.py) เพื่อเทียบกับ baseline groq 67/67
usage: python3 ds_battery.py [--only parse] [--model deepseek-flash]
"""
import argparse, importlib.util, json, pathlib, re, sys, time, urllib.request

SH = pathlib.Path("/root/hermes_shared")
SETS = [("fight_test", "fight-parse-duration.md", "parse"),
        ("fight_test2", "fight-settle-rounding.md", "settle"),
        ("fight_test3", "fight-wildcard.md", "wildcard"),
        ("fight_test4", "fight-ttlcache.md", "ttlcache"),
        ("fight_test5", "fight-bank-l3.md", "bank")]

KEY = None
for line in pathlib.Path("/root/.hermes/.env").read_text(encoding="utf-8").splitlines():
    if line.startswith("DEEPSEEK_API_KEY="):
        KEY = line.split("=", 1)[1].strip()

def load(name):
    spec = importlib.util.spec_from_file_location(name, str(SH / "bin" / f"{name}.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

def call(model, prompt, timeout=240):
    body = json.dumps({
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0,
        "max_tokens": 4000,
    }).encode()
    req = urllib.request.Request(
        "https://api.deepseek.com/chat/completions", data=body,
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {KEY}"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        d = json.loads(r.read())
    return d["choices"][0]["message"]["content"], d.get("usage", {})

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="")
    ap.add_argument("--model", default="deepseek-flash")
    a = ap.parse_args()
    rows, tp, tn, tin, tout = [], 0, 0, 0, 0
    for mod_name, order_file, tag in SETS:
        if a.only and a.only != tag:
            continue
        mod = load(mod_name)
        order_text = (SH / "orders" / order_file).read_text(encoding="utf-8")
        prompt = "CODE_TASK:\n" + order_text + "\nไม่มีข้อมูลเพิ่ม\n"
        t0 = time.time()
        try:
            text, usage = call(a.model, prompt)
        except Exception as exc:  # noqa
            print(f"{tag}: ERR {exc}")
            rows.append((tag, 0, 0, round(time.time() - t0, 1), str(exc)[:80]))
            continue
        dur = round(time.time() - t0, 1)
        tin += usage.get("prompt_tokens", 0); tout += usage.get("completion_tokens", 0)
        try:
            if hasattr(mod, "parse_files"):
                passed, fails, errs = mod.score(mod.parse_files(text))
            else:
                passed, fails, errs = mod.score(mod.extract_code(text))
        except Exception as exc:  # noqa
            passed, fails, errs = 0, 0, [f"score error: {type(exc).__name__}: {exc}"]
        total = passed + (fails if isinstance(fails, int) else 0)
        rows.append((tag, passed, total, dur, str(errs[:2])[:120]))
        tp += passed; tn += total
    print(f"{'ชุด':<10}{'ผ่าน':>8}{'เวลา':>8}  หมายเหตุ")
    for tag, passed, total, dur, note in rows:
        print(f"{tag:<10}{passed:>4}/{total:<3}{dur:>6}s  {note if passed < total else ''}")
    print(f"รวม {tp}/{tn}" + (f" ({round(100*tp/tn)}%)" if tn else "") + f"  tokens in={tin} out={tout}  model={a.model}")
    log = SH / "bench" / "ds_battery.jsonl"
    log.parent.mkdir(parents=True, exist_ok=True)
    with log.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"ts": time.strftime("%Y-%m-%dT%H:%M:%S"), "model": a.model,
                            "rows": [dict(zip(("tag", "passed", "total", "sec", "note"), r)) for r in rows],
                            "sum": [tp, tn], "tokens": [tin, tout]}, ensure_ascii=False) + "\n")
    return 0

if __name__ == "__main__":
    sys.exit(main())
