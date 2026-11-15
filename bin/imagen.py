#!/usr/bin/env python3
"""imagen.py — สร้างรูปฟรี 2 ทาง
usage: imagen.py "prompt" [outfile] [size] [provider]
  provider: pollinations (ค่าเริ่มต้น, ฟรี ไม่ต้อง key, ติด watermark)
            cf           (Cloudflare Workers AI flux-1-schnell, ไม่มี watermark, ฟรี 10,000 neurons/วัน)
"""
import base64, json, os, pathlib, subprocess, sys, urllib.parse

ENV = "/root/.hermes/.env"

def env(k):
    v = os.environ.get(k)
    if v: return v
    with open(ENV, encoding="utf-8") as fh:
        for line in fh:
            if line.startswith(k + "="): return line.split("=", 1)[1].strip()
    return ""

def save(raw, out):
    head = raw[:3]
    kind = "PNG" if raw[:8].startswith(b"\x89PNG") else ("JPEG" if head == b"\xff\xd8\xff" else "UNKNOWN")
    if kind == "JPEG" and out.suffix.lower() != ".jpg": out = out.with_suffix(".jpg")
    out.parent.mkdir(parents=True, exist_ok=True); out.write_bytes(raw)
    return out, kind, len(raw)

def pollinations(prompt, out, size):
    url = (f"https://image.pollinations.ai/prompt/{urllib.parse.quote(prompt)}"
           f"?width={size}&height={size}&nologo=true")
    p = subprocess.run(["curl","-sSL","--max-time","120","-o",str(out),url], capture_output=True, text=True)
    if p.returncode or not out.is_file(): raise SystemExit("pollinations failed: " + p.stderr[:200])
    return save(out.read_bytes(), out)

def cloudflare(prompt, out, size):
    acc, tok = env("CF_ACCOUNT_ID"), env("CF_API_TOKEN")
    if not (acc and tok): raise SystemExit("CF_ACCOUNT_ID / CF_API_TOKEN missing in " + ENV)
    body = json.dumps({"prompt": prompt, "steps": 6})
    p = subprocess.run(["curl","-sS","--max-time","150","-X","POST",
        f"https://api.cloudflare.com/client/v4/accounts/{acc}/ai/run/@cf/black-forest-labs/flux-1-schnell",
        "-H", f"Authorization: Bearer {tok}", "-H", "Content-Type: application/json",
        "-d", body], capture_output=True, text=True)
    if p.returncode: raise SystemExit("cf curl failed: " + p.stderr[:200])
    try: data = json.loads(p.stdout)
    except Exception: raise SystemExit("cf bad json: " + p.stdout[:200])
    if not data.get("success"): raise SystemExit("cf error: " + json.dumps(data)[:300])
    raw = base64.b64decode(data["result"]["image"])
    return save(raw, out)

def main():
    prompt = sys.argv[1]
    out = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else "/root/hermes_shared/images/out.jpg")
    size = sys.argv[3] if len(sys.argv) > 3 else "768"
    provider = (sys.argv[4] if len(sys.argv) > 4 else "pollinations").lower()
    fn = {"pollinations": pollinations, "cf": cloudflare, "cloudflare": cloudflare}.get(provider)
    if not fn: raise SystemExit("provider: pollinations|cf")
    path, kind, n = fn(prompt, out, size)
    print(f"{path} ({n} bytes, {kind}) provider={provider}")

if __name__ == "__main__":
    main()
