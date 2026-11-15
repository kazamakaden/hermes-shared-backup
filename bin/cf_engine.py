#!/usr/bin/env python3
"""cf_engine.py — Cloudflare Workers AI (engine ที่ 6) · ฟรี 10,000 neurons/วัน
usage: python3 bin/cf_engine.py <order.md>
ลองโมเดลตามลำดับ (Llama 3.3 70B → Qwen → gpt-oss-120b) และพิมพ์ข้อความตอบกลับ
"""
import json, os, subprocess, sys, pathlib

ENVF = pathlib.Path("/root/.hermes/.env")

def env(k, d=""):
    v = None
    for line in ENVF.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith(k + "="):
            v = line.split("=", 1)[1].strip().strip('"').strip("'")
    return v if v is not None else d

ACCT = env("CF_ACCOUNT_ID")
TOKEN = env("CF_API_TOKEN")
MODELS = [
    "@cf/meta/llama-3.3-70b-instruct-fp8-fast",
    "@cf/qwen/qwen2.5-coder-32b-instruct",
    "@cf/openai/gpt-oss-120b",
    "@cf/meta/llama-3.1-8b-instruct",
]

def call(model, prompt, maxtok=1500):
    body = {"messages": [{"role": "user", "content": prompt}], "max_tokens": maxtok}
    p = pathlib.Path(f"/tmp/cf_{abs(hash((model, prompt)))%10**8}.json")
    p.write_text(json.dumps(body), encoding="utf-8")
    r = subprocess.run(["curl", "-sS", "--max-time", "120",
        f"https://api.cloudflare.com/client/v4/accounts/{ACCT}/ai/run/{model}",
        "-H", f"Authorization: Bearer {TOKEN}",
        "-H", "Content-Type: application/json",
        "-d", "@" + str(p)], capture_output=True, text=True)
    try:
        d = json.loads(r.stdout)
    except Exception:
        return "", "bad-json: " + (r.stdout or r.stderr)[:200]
    if d.get("success") is False:
        msg = json.dumps(d.get("errors", d))[:180]
        return "", msg
    res = d.get("result", {})
    txt = res.get("response") or res.get("text") or ""
    if not txt and isinstance(res, dict):
        txt = json.dumps(res)[:400]
    return (txt or "").strip(), "ok"

def main():
    order = pathlib.Path(sys.argv[1])
    prompt = order.read_text(encoding="utf-8")
    for m in MODELS:
        txt, why = call(m, prompt)
        if txt:
            print(txt)
            print(f"--- cf model={m}", file=sys.stderr)
            return 0
        print(f"cf: {m} -> {why}", file=sys.stderr)
    print("cf: ทุกโมเดลไม่ตอบ", file=sys.stderr)
    return 5

if __name__ == "__main__":
    sys.exit(main())
