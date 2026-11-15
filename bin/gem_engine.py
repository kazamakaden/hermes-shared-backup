#!/usr/bin/env python3
"""gem_engine.py — Gemma 4 31B (free) ผ่าน OpenRouter
usage: python3 bin/gem_engine.py <order.md>
"""
import json, os, pathlib, subprocess, sys

ENVF = pathlib.Path("/root/.hermes/.env")
def env(k, d=""):
    v = None
    for l in ENVF.read_text(encoding="utf-8", errors="replace").splitlines():
        if l.startswith(k + "="):
            v = l.split("=", 1)[1].strip().strip('"').strip("'")
    return v if v is not None else d

KEY = env("OPENROUTER_API_KEY")
MODEL = env("GEMMA_MODEL", "google/gemma-4-31b-it:free")
URL = "https://openrouter.ai/api/v1/chat/completions"

def call(prompt, maxtok=3000):
    body = {"model": MODEL, "messages": [{"role": "user", "content": prompt}],
            "max_tokens": maxtok, "temperature": 0}
    p = pathlib.Path(f"/tmp/gem_{abs(hash(prompt))%10**8}.json")
    p.write_text(json.dumps(body), encoding="utf-8")
    r = subprocess.run(["curl", "-sS", "--max-time", "150", URL,
        "-H", f"Authorization: Bearer {KEY}", "-H", "Content-Type: application/json",
        "-d", "@" + str(p)], capture_output=True, text=True)
    try:
        d = json.loads(r.stdout)
    except Exception:
        return "", "bad-json " + (r.stdout or r.stderr)[:140]
    if "choices" in d:
        return (d["choices"][0]["message"].get("content") or "").strip(), "ok"
    return "", json.dumps(d.get("error", d))[:140]

def main():
    prompt = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8")
    txt, why = call(prompt)
    if txt:
        print(txt)
        print(f"--- gem model={MODEL}", file=sys.stderr)
        return 0
    print(f"gem: {why}", file=sys.stderr)
    return 5

if __name__ == "__main__":
    sys.exit(main())
