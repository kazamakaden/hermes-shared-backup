#!/usr/bin/env python3
"""zai_engine.py — Z.ai GLM (ฟรี ไม่ต้องบัตร) · OpenAI-compatible
usage: python3 bin/zai_engine.py <order.md>
"""
import json, pathlib, subprocess, sys

ENVF = pathlib.Path("/root/.hermes/.env")

def env(k, d=""):
    v = None
    for line in ENVF.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith(k + "="):
            v = line.split("=", 1)[1].strip().strip('"').strip("'")
    return v if v is not None else d

KEY = env("ZAI_API_KEY")
MODELS = ["glm-4.5-flash"]
URL = "https://api.z.ai/api/paas/v4/chat/completions"

def call(model, prompt, maxtok=3000):
    body = {"model": model, "messages": [{"role": "user", "content": prompt}],
            "max_tokens": maxtok, "temperature": 0}
    p = pathlib.Path(f"/tmp/zai_{abs(hash((model, prompt)))%10**8}.json")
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
    err = d.get("error", {})
    return "", f"{err.get('code', d.get('code'))}: {str(err.get('message', d))[:140]}"

def main():
    prompt = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8")
    for m in MODELS:
        txt, why = call(m, prompt)
        if txt:
            print(txt)
            print(f"--- zai model={m}", file=sys.stderr)
            return 0
        print(f"zai: {m} -> {why}", file=sys.stderr)
    print("zai: ไม่มีโมเดลที่ตอบ", file=sys.stderr)
    return 5

if __name__ == "__main__":
    sys.exit(main())
