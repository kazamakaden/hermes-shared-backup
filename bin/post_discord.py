#!/usr/bin/env python3
"""post_discord.py — โพสต์ข้อความเข้า Discord ผ่านบอทใน .env (ใช้เมื่อ connector ไม่ผ่าน)
usage: python3 bin/post_discord.py <channel_id> <file.md> [--dry]
"""
import json, os, pathlib, subprocess, sys

ENVF = pathlib.Path("/root/.hermes/.env")


def env(k, d=""):
    if os.environ.get(k):
        return os.environ[k]
    try:
        found = d
        for line in ENVF.read_text(encoding="utf-8", errors="replace").splitlines():
            if line.startswith(k + "="):
                found = line.split("=", 1)[1].strip().strip('"').strip("'")
        return found
    except FileNotFoundError:
        return d


def main():
    ch = sys.argv[1]
    text = pathlib.Path(sys.argv[2]).read_text(encoding="utf-8")
    token = env("DISCORD_BOT_TOKEN")
    if not token:
        raise SystemExit("DISCORD_BOT_TOKEN missing")
    if "--dry" in sys.argv:
        print(text[:800])
        return 0
    body = pathlib.Path("/tmp/post_msg.json")
    body.write_text(json.dumps({"content": text[:1900], "allowed_mentions": {"parse": []}},
                              ensure_ascii=False), encoding="utf-8")
    r = subprocess.run(["curl", "-sS", "-X", "POST",
                        f"https://discord.com/api/v10/channels/{ch}/messages",
                        "-H", "Authorization: Bot " + token,
                        "-H", "Content-Type: application/json", "-d", "@" + str(body)],
                       capture_output=True, text=True)
    out = (r.stdout or "").strip()
    try:
        d = json.loads(out)
    except Exception:                                       # noqa: BLE001
        print("ERR:", out[:300])
        return 1
    if d.get("id"):
        print(f"posted id={d['id']} channel={ch} len={len(text)}")
        return 0
    print("ERR:", json.dumps(d)[:300])
    return 1


if __name__ == "__main__":
    sys.exit(main())
