#!/usr/bin/env python3
"""cerebras_engine.py — Cerebras Inference (OpenAI-compatible)
usage: python3 bin/cerebras_engine.py <order.md>
"""
import json, pathlib, subprocess, sys

ENVF = pathlib.Path("/root/.hermes/.env")

def env(k, d=""):
    v = None
    for line in ENVF.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith(k + "="):
            v = line.split("=", 1)[1].strip().strip('"').strip("'")
    return v if v is not None else d

KEY = env("CEREBRAS_API_KEY")
URL = "https://api.cerebras.ai/v1/chat/completions"
MODELS = ["gpt-oss-120b", "llama-3.3-70b", "qwen-3-32b", "llama3.1-8b"]

def call(model, prompt, maxtok=3000):
    body = {"model": model, "messages": [{"role": "user", "content": prompt}],
            "max_tokens": maxtok, "temperature": 0}
    p = pathlib.Path(f"/tmp/cb_{abs(hash((model, prompt)))%10**8}.json")
    p.write_text(json.dumps(body), encoding="utf-8")
    r = subprocess.run(["curl", "-sS", "--max-time", "150", URL,
        "-H", f"Authorization: Bearer {KEY}", "-H", "Content-Type: application/json",
        "-d", "@" + str(p)], capture_output=True, text=True)
    try:
        d = json.loads(r.stdout)
    except Exception:
        return "", "bad-json " + (r.stdout or r.stderr)[:160]
    if "choices" in d:
        return (d["choices"][0]["message"].get("content") or "").strip(), "ok"
    return "", json.dumps(d.get("error", d))[:160]

def main():
    prompt = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8")
    for m in MODELS:
        txt, why = call(m, prompt)
        if txt:
            print(txt)
            print(f"--- cerebras model={m}", file=sys.stderr)
            return 0
        print(f"cerebras: {m} -> {why}", file=sys.stderr)
    print("cerebras: ไม่มีโมเดลที่ตอบ", file=sys.stderr)
    return 5

if __name__ == "__main__":
    sys.exit(main())
