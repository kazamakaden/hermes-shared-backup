#!/usr/bin/env python3
"""imagen.py — free text-to-image for the team (no key required for the default path).

usage:
  imagen.py "prompt" [outfile] [width] [height] [model]

Default backend: Pollinations (free, no signup, adds a pollinations.ai watermark).
Clean backend: set CF_ACCOUNT_ID + CF_API_TOKEN and pass model="cloudflare" to use
Cloudflare Workers AI `@cf/black-forest-labs/flux-1-schnell` (free plan: 10,000 Neurons/day).
"""
import base64
import json
import os
import pathlib
import subprocess
import sys
import urllib.parse


def curl(url, out=None, headers=(), data=None, timeout=120):
    cmd = ["curl", "-sSL", "--max-time", str(timeout)]
    for h in headers:
        cmd += ["-H", h]
    if data is not None:
        cmd += ["-d", data]
    if out:
        cmd += ["-o", str(out)]
    return subprocess.run(cmd + [url], capture_output=True, text=True)


def fix_ext(path):
    """Pollinations serves JPEG even for a .png name; rename to what the bytes are."""
    head = path.read_bytes()[:8]
    kind = "PNG" if head.startswith(b"\x89PNG") else ("JPEG" if head.startswith(b"\xff\xd8") else "UNKNOWN")
    if kind == "JPEG" and path.suffix.lower() not in (".jpg", ".jpeg"):
        fixed = path.with_suffix(".jpg")
        path.rename(fixed)
        path = fixed
    elif kind == "PNG" and path.suffix.lower() != ".png":
        fixed = path.with_suffix(".png")
        path.rename(fixed)
        path = fixed
    return path, kind


def pollinations(prompt, out, w, h, model):
    url = ("https://image.pollinations.ai/prompt/" + urllib.parse.quote(prompt)
           + f"?width={w}&height={h}&model={model}&nologo=true")
    proc = curl(url, out=out)
    if proc.returncode != 0 or not out.is_file() or out.stat().st_size < 5000:
        raise SystemExit(f"pollinations failed rc={proc.returncode} {proc.stderr[:200]}")
    out, kind = fix_ext(out)
    return f"{out} ({out.stat().st_size} bytes, {kind}) backend=pollinations model={model} {w}x{h} watermark=yes"


def cloudflare(prompt, out, w, h):
    account = os.environ.get("CF_ACCOUNT_ID", "").strip()
    token = os.environ.get("CF_API_TOKEN", "").strip()
    if not account or not token:
        raise SystemExit("CF_ACCOUNT_ID / CF_API_TOKEN not set (Workers AI token)")
    body = json.dumps({"prompt": prompt})
    proc = curl(f"https://api.cloudflare.com/client/v4/accounts/{account}/ai/run/@cf/black-forest-labs/flux-1-schnell",
                headers=[f"Authorization: Bearer {token}", "Content-Type: application/json"], data=body)
    try:
        payload = json.loads(proc.stdout)
    except json.JSONDecodeError:
        raise SystemExit("cloudflare: non-json response " + proc.stdout[:200])
    data = (payload.get("result") or {}).get("image")
    if not data:
        raise SystemExit("cloudflare error: " + json.dumps(payload)[:300])
    out.write_bytes(base64.b64decode(data))
    out, kind = fix_ext(out)
    return f"{out} ({out.stat().st_size} bytes, {kind}) backend=cloudflare flux-1-schnell watermark=no"


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    prompt = sys.argv[1]
    out = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else "/root/hermes_shared/images/out.png")
    w = sys.argv[3] if len(sys.argv) > 3 else "768"
    h = sys.argv[4] if len(sys.argv) > 4 else "768"
    model = sys.argv[5] if len(sys.argv) > 5 else "flux"
    out.parent.mkdir(parents=True, exist_ok=True)
    if model == "cloudflare":
        print(cloudflare(prompt, out, w, h))
    else:
        print(pollinations(prompt, out, w, h, model))


if __name__ == "__main__":
    main()
