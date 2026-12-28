#!/usr/bin/env python3
"""ctx_api.py — ยิง prompt ยาวผ่าน DeepSeek API ตรง ๆ (เลี่ยงข้อจำกัด arg ของ shell)
usage: ctx_api.py <order.md> <model> [tag]
"""
import json, os, subprocess, sys, time, pathlib

BASE = pathlib.Path("/root/hermes_shared/bench/context"); BASE.mkdir(parents=True, exist_ok=True)
PRICE = {"deepseek-flash": (0.30, 1.20), "deepseek-v4-pro": (1.32, 3.96)}


def key():
    k = os.environ.get("DEEPSEEK_API_KEY", "").strip()
    if k:
        return k
    for line in open("/root/.hermes/.env", encoding="utf-8"):
        if line.startswith("DEEPSEEK_API_KEY="):
            return line.split("=", 1)[1].strip()
    raise SystemExit("DEEPSEEK_API_KEY not found")


def ask(prompt, model, timeout=600):
    body_path = pathlib.Path("/tmp/ctx_body.json")
    body_path.write_text(json.dumps({"model": model, "messages": [{"role": "user", "content": prompt}],
                                     "temperature": 0, "max_tokens": 1500}), encoding="utf-8")
    t0 = time.time()
    p = subprocess.run(["curl", "-sS", "--max-time", str(timeout),
                        "https://api.deepseek.com/chat/completions",
                        "-H", "Authorization: Bearer " + key(),
                        "-H", "Content-Type: application/json",
                        "-d", "@" + str(body_path)], capture_output=True, text=True)
    wall = time.time() - t0
    try:
        d = json.loads(p.stdout)
    except json.JSONDecodeError:
        return "", {}, wall, p.stdout[:300]
    if "choices" not in d:
        return "", {}, wall, json.dumps(d)[:300]
    return d["choices"][0]["message"]["content"], d.get("usage", {}), wall, ""


if __name__ == "__main__":
    order, model = sys.argv[1], sys.argv[2]
    tag = sys.argv[3] if len(sys.argv) > 3 else pathlib.Path(order).stem
    prompt = open(order, encoding="utf-8").read()
    sys.path.insert(0, "/root/hermes_shared/bin")
    from context_rot import grade
    out, usage, wall, err = ask(prompt, model)
    wd = BASE / tag; wd.mkdir(exist_ok=True)
    (wd / "raw.txt").write_text(out or err, encoding="utf-8")
    ok, errs = grade(out)
    tin = usage.get("prompt_tokens", int(len(prompt) / 3.5))
    tout = usage.get("completion_tokens", int(len(out) / 3.5))
    ci, co = PRICE.get(model, (0, 0))
    cost = round((tin * ci + tout * co) / 1e6, 6)
    row = dict(test="context-rot-api", engine=model, tag=tag, passed=ok, total=3,
               wall_s=round(wall, 1), in_tok=tin, out_tok=tout, est_cost_usd=cost,
               errors=errs[:3] + ([err] if err else []))
    with (BASE / "results.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"[{tag}] {ok}/3 wall={row['wall_s']}s in={tin} out={tout} cost=${cost} errs={row['errors'][:2]}")
