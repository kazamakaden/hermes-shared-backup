#!/usr/bin/env python3
"""ds_vs.py — เทียบ DeepSeek V4.1-Flash 1017 (เก่า) vs 1214 (ใหม่) บนชุดทดสอบเดิม 67 เคส
ทั้งคู่ผ่าน OpenRouter (มีทั้ง 1017 และ 1214 → provider เดียวกัน เทียบยุติธรรม; CF ฟรีไม่รองรับ deepseek)
score ด้วย scorer เดิมของทีม + บันทึก token usage ถ้า API คืนมา
"""
import importlib.util, json, pathlib, sys, time, urllib.request

SH = pathlib.Path("/root/hermes_shared")
ENVF = pathlib.Path("/root/.hermes/.env")
SETS = [("fight_test", "fight-parse-duration.md", "parse"),
        ("fight_test2", "fight-settle-rounding.md", "settle"),
        ("fight_test3", "fight-wildcard.md", "wildcard"),
        ("fight_test4", "fight-ttlcache.md", "ttlcache"),
        ("fight_test5", "fight-bank-l3.md", "bank")]
MODELS = {"old_1017": "deepseek/deepseek-v4.1-flash-1017",
          "new_1214": "deepseek/deepseek-v4.1-flash-1214"}

env = {}
for line in ENVF.read_text(encoding="utf-8", errors="replace").splitlines():
    if "=" in line and not line.startswith("#"):
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip().strip('"').strip("'")
TOK = env.get("OPENROUTER_API_KEY", "")

def load(name):
    spec = importlib.util.spec_from_file_location(name, str(SH / "bin" / f"{name}.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

def call(model, prompt, maxtok=8000, timeout=240):
    global MAXTOK
    maxtok = MAXTOK or maxtok
    body = json.dumps({"model": model, "messages": [{"role": "user", "content": prompt}],
                       "max_tokens": maxtok, "temperature": 0,
                       "usage": {"include": True}}).encode()
    req = urllib.request.Request(
        "https://openrouter.ai/api/v1/chat/completions",
        data=body, headers={"Authorization": f"Bearer {TOK}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        d = json.loads(r.read())
    if "error" in d:
        raise RuntimeError(str(d["error"])[:200])
    ch = d["choices"][0]
    txt = ch["message"].get("content") or ""
    us = d.get("usage") or {}
    us["_finish"] = ch.get("finish_reason", "?")
    return txt, us

MAXTOK = 0

def main():
    global MAXTOK, MODELS
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument("--maxtok", type=int, default=0); ap.add_argument("--only", default="")
    a = ap.parse_args(); MAXTOK = a.maxtok
    if a.only:
        MODELS = {a.only: MODELS[a.only]}
    out = {}
    for label, model in MODELS.items():
        rows, tp, tn, secs, tin, tout, cost = [], 0, 0, 0.0, 0, 0, 0.0
        for mod_name, order_file, tag in SETS:
            mod = load(mod_name)
            order = (SH / "orders" / order_file).read_text(encoding="utf-8")
            prompt = "CODE_TASK:\n" + order + "\nไม่มีข้อมูลเพิ่ม\n"
            t0 = time.time()
            try:
                text, usage = call(model, prompt)
            except Exception as exc:  # noqa
                rows.append((tag, 0, 0, 0.0, f"ERR {str(exc)[:80]}")); print(f"  {label} {tag} ERR {str(exc)[:120]}"); continue
            dur = round(time.time() - t0, 1); secs += dur
            tin += usage.get("prompt_tokens", 0) or 0
            tout += usage.get("completion_tokens", 0) or 0
            cost += usage.get("cost", 0) or 0
            try:
                if hasattr(mod, "parse_files"):
                    passed, fails, errs = mod.score(mod.parse_files(text))
                else:
                    passed, fails, errs = mod.score(mod.extract_code(text))
            except Exception as exc:  # noqa
                passed, fails, errs = 0, 0, [f"score error: {exc}"]
            total = passed + (fails if isinstance(fails, int) else 0)
            tp += passed; tn += total
            rows.append((tag, passed, total, dur, str(errs[:1])[:60] + " fin=" + str(usage.get("_finish", "?")) + " len=" + str(len(text))))
        out[label] = {"sum": [tp, tn], "secs": round(secs, 1), "in": tin, "out": tout, "cost": round(cost, 5), "rows": rows}

    print(f"{'suite':<10}" + "".join(f"{k:>12}" for k in out.keys()))
    keys = list(out.keys())
    for i, (_, _, tag) in enumerate(SETS):
        cells = "".join(f"{str(out[k]['rows'][i][1])+'/'+str(out[k]['rows'][i][2]):>12}" for k in keys)
        times = " vs ".join(f"{out[k]['rows'][i][3]}s" for k in keys)
        print(f"{tag:<10}{cells}   ({times})")
    for k in list(out.keys()):
        o = out[k]
        print(f"{k}: total {o['sum'][0]}/{o['sum'][1]}  time {o['secs']}s  tokens in={o['in']} out={o['out']}  cost=${o['cost']}")
    log = SH / "bench" / "ds_vs.jsonl"
    log.parent.mkdir(parents=True, exist_ok=True)
    log.write_text(json.dumps({"ts": time.strftime("%Y-%m-%dT%H:%M:%S"), **out}, ensure_ascii=False) + "\n", encoding="utf-8")

if __name__ == "__main__":
    sys.exit(main())
