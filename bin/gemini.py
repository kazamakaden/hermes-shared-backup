#!/usr/bin/env python3
"""gemini.py — REST wrapper สำหรับ Gemini (เลี่ยง streaming/503 ของ CLI)
usage:
  gemini.py text  "prompt" [model]
  gemini.py image "prompt" [model] [outfile]
"""
import base64, json, os, subprocess, sys, time

ENV = "/root/.hermes/.env"
BASE = "https://generativelanguage.googleapis.com/v1beta/models"

def key():
    env_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if env_key:
        return env_key
    with open(ENV, encoding="utf-8") as fh:
        for line in fh:
            if line.startswith("GEMINI_API_KEY="):
                return line.split("=", 1)[1].strip()
    raise SystemExit("GEMINI_API_KEY not found in " + ENV)

def call(model, body, timeout=120):
    # ใช้ curl: urllib บน VPS นี้ค้างที่ IPv6 handshake (curl fallback ได้)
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
    try:
        return json.loads(proc.stdout)
    except json.JSONDecodeError:
        raise SystemExit("bad json: " + proc.stdout[:300])

def _cost(script, provider, model, u, secs, status="ok"):
    try:
        subprocess.run(["python3", os.path.join(os.path.dirname(os.path.abspath(__file__)), "cost_log.py"), "log",
                        "--script", script, "--provider", provider, "--model", model,
                        "--in", str((u or {}).get("promptTokenCount", 0)),
                        "--out", str((u or {}).get("candidatesTokenCount", 0)),
                        "--ms", str(int(secs * 1000)), "--status", status], capture_output=True, timeout=10)
    except Exception:
        pass

def _cb(*args):
    try:
        return subprocess.run(["python3", os.path.join(os.path.dirname(os.path.abspath(__file__)), "cb.py")] + list(args),
                              capture_output=True, timeout=15).returncode
    except Exception:
        return 0

def text(prompt, model="gemini-helium"):
    data = None
    t0 = time.time()
    if _cb("check", "gemini") == 2:
        raise SystemExit("gemini in cooldown (cb) — ใช้ engine อื่นต่อ")
    for attempt in (1, 2, 3):
        data = call(model, {"contents": [{"parts": [{"text": prompt}]}]})
        err = data.get("error", {})
        # 503 UNAVAILABLE = ชั่วคราว (demand spike) -> รอแล้วลองใหม่
        if err.get("code") in (429, 500, 503) and attempt < 3:
            time.sleep(6 * attempt)
            continue
        break
    if "candidates" not in data:
        err = data.get("error", {})
        _cost("gemini.py", "gemini", model, data.get("usageMetadata", {}), time.time() - t0, "err")
        _cb("fail", "gemini", str(err.get("code", "err")))
        raise SystemExit(f"gemini error {err.get('code','?')} {err.get('status','?')}: "
                         f"{err.get('message', json.dumps(data)[:200])}")
    _cb("ok", "gemini")
    _cost("gemini.py", "gemini", model, data.get("usageMetadata", {}), time.time() - t0)
    if os.environ.get("GEMINI_USAGE") == "1":
        u = data.get("usageMetadata", {})
        sys.stderr.write(f"USAGE in={u.get('promptTokenCount',0)} out={u.get('candidatesTokenCount',0)}\n")
    parts = data["candidates"][0]["content"]["parts"]
    return "".join(p.get("text", "") for p in parts).strip()

def image(prompt, model="gemini-3.1-flash-image", out="out.png"):
    data = call(model, {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseModalities": ["IMAGE"]},
    }, timeout=180)
    for part in data["candidates"][0]["content"]["parts"]:
        inline = part.get("inlineData") or part.get("inline_data")
        if inline:
            raw = base64.b64decode(inline["data"])
            with open(out, "wb") as fh:
                fh.write(raw)
            return f"{out} ({len(raw)} bytes, {inline.get('mimeType','?')})"
    return "NO_IMAGE: " + json.dumps(data)[:500]

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "text"
    prompt = sys.argv[2] if len(sys.argv) > 2 else ""
    if mode == "text":
        print(text(prompt, sys.argv[3] if len(sys.argv) > 3 else "gemini-helium"))
    elif mode == "image":
        print(image(prompt,
                     sys.argv[3] if len(sys.argv) > 3 else "gemini-3.1-flash-image",
                     sys.argv[4] if len(sys.argv) > 4 else "out.png"))
    else:
        raise SystemExit("mode: text|image")
