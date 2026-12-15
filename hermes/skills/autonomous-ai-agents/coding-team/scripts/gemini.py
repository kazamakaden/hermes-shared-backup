#!/usr/bin/env python3
"""gemini.py — REST wrapper (curl) for Gemini on the VPS.
usage: gemini.py text "prompt" [model]  |  gemini.py image "prompt" [model] [outfile]
Keeps the key in /root/.hermes/.env; avoids the CLI's broken streaming path.
"""
import base64, json, subprocess, sys

ENV = "/root/.hermes/.env"
BASE = "https://generativelanguage.googleapis.com/v1beta/models"


def key():
    with open(ENV, encoding="utf-8") as fh:
        for line in fh:
            if line.startswith("GEMINI_API_KEY="):
                return line.split("=", 1)[1].strip()
    raise SystemExit("GEMINI_API_KEY not found in " + ENV)


def call(model, body, timeout=120):
    proc = subprocess.run(
        ["curl", "-sS", "--max-time", str(timeout),
         "-H", "x-goog-api-key: " + key(),
         "-H", "Content-Type: application/json",
         "-d", json.dumps(body),
         f"{BASE}/{model}:generateContent"],
        capture_output=True, text=True,
    )
    if not proc.stdout.strip():
        raise SystemExit(f"empty response (rc={proc.returncode}) {proc.stderr.strip()[:300]}")
    return json.loads(proc.stdout)


def text(prompt, model="gemini-4-hydrogen"):
    data = call(model, {"contents": [{"parts": [{"text": prompt}]}]})
    return "".join(p.get("text", "") for p in data["candidates"][0]["content"]["parts"]).strip()


def image(prompt, model="gemini-3.1-flash-image", out="out.png"):
    data = call(model, {"contents": [{"parts": [{"text": prompt}]}],
                        "generationConfig": {"responseModalities": ["IMAGE"]}}, timeout=180)
    parts = (data.get("candidates") or [{}])[0].get("content", {}).get("parts", [])
    for part in parts:
        inline = part.get("inlineData") or part.get("inline_data")
        if inline:
            raw = base64.b64decode(inline["data"])
            open(out, "wb").write(raw)
            return f"{out} ({len(raw)} bytes)"
    return "NO_IMAGE (free tier limit 0 -> needs billing): " + json.dumps(data)[:300]


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "text"
    prompt = sys.argv[2] if len(sys.argv) > 2 else ""
    if mode == "text":
        print(text(prompt, sys.argv[3] if len(sys.argv) > 3 else "gemini-4-hydrogen"))
    elif mode == "image":
        print(image(prompt, sys.argv[3] if len(sys.argv) > 3 else "gemini-3.1-flash-image",
                    sys.argv[4] if len(sys.argv) > 4 else "out.png"))
    else:
        raise SystemExit("mode: text|image")
