#!/usr/bin/env python3
"""inbox_router.py — Inbox เดียว /root/sync/document/Inbox
- รูปภาพ (jpg/png) -> ย้ายเข้า Slips (slip_ocr จะอ่านต่อ)
- PDF/text -> เรียก file_index index (ค้นได้ทันที)
usage: inbox_router.py | inbox_router.py undo"""
import os, sys
sys.path[:] = [p for p in sys.path if os.path.realpath(p or ".") != os.path.dirname(os.path.abspath(__file__))]
import json, os, pathlib, shutil, subprocess, sys, time

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
INBOX = pathlib.Path("/root/sync/document/Inbox")
SLIPS = pathlib.Path("/root/sync/document/Slips")
ST = SH / "growth" / "inbox_state.json"
ENVF = pathlib.Path("/root/.hermes/.env")
CH = os.environ.get("INBOX_CHANNEL", "1571003475179868270")


def env(k, d=""):
    v = os.environ.get(k, "")
    try:
        for l in ENVF.read_text(errors="replace").splitlines():
            if l.startswith(k + "="): v = l.split("=", 1)[1].strip().strip('"').strip("'")
    except OSError: pass
    return v or d


def post(msg):
    try:
        import requests
        requests.post(f"https://discord.com/api/v10/channels/{CH}/messages",
                      headers={"Authorization": "Bot " + env("DISCORD_BOT_TOKEN")},
                      json={"content": msg[:1900], "allowed_mentions": {"parse": []}}, timeout=15)
    except Exception:
        pass


def main():
    a = sys.argv[1:]
    st = json.loads(ST.read_text()) if ST.exists() else {"done": {}, "last": None}
    if a and a[0] == "undo" and st.get("last"):
        last = st["last"]
        src = pathlib.Path(last["to"])
        if src.exists():
            shutil.move(str(src), last["from"])
            st["done"].pop(last["file"], None)
            st["last"] = None
            ST.write_text(json.dumps(st, ensure_ascii=False))
            print("undo ok:", last["file"])
            return 0
        print("undo failed: not found"); return 1
    INBOX.mkdir(parents=True, exist_ok=True)
    files = [p for p in INBOX.iterdir() if p.is_file() and p.name not in st["done"] and not p.name.startswith(".")]
    if not files:
        print("silent: inbox empty"); return 0
    msgs, need_index = [], False
    for p in files:
        ext = p.suffix.lower()
        if ext in (".jpg", ".jpeg", ".png"):
            SLIPS.mkdir(parents=True, exist_ok=True)
            dst = SLIPS / p.name
            shutil.move(str(p), str(dst))
            st["last"] = {"file": p.name, "from": str(INBOX), "to": str(dst), "ts": int(time.time())}
            st["done"][p.name] = {"kind": "image", "to": str(dst), "ts": int(time.time())}
            msgs.append(f"🖼 {p.name} → Slips")
        else:
            st["done"][p.name] = {"kind": "file", "ts": int(time.time())}
            msgs.append(f"📄 {p.name} → index")
            need_index = True
    if need_index:
        subprocess.run(["python3", str(SH / "bin" / "file_index.py"), "index"], capture_output=True, timeout=180)
    ST.write_text(json.dumps(st, ensure_ascii=False))
    msg = "📥 **Inbox**\n" + "\n".join(msgs) + "\nundo: inbox_router.py undo"
    post(msg); print(msg.replace("**", ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
