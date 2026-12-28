#!/usr/bin/env python3
"""discord_bridge.py — คุยกับ Agent Ka จาก Discord: อ่านข้อความใหม่ในช่อง POL แปลงเป็นคำสั่ง
คำสั่ง: done <id> · snooze <id> [3h] · draft <id> · bill <บาท> <due_day> <ชื่อ> · note <ข้อความ> · tags [N] · tag <id> <คำ> · find <คำ>
ไฟล์แนบ (รูป/PDF/xlsx) → ดาวน์โหลดเข้า /shared/inbox/ ให้ file_index/inbox_router ทำงานต่อ
usage: discord_bridge.py [--dry]"""
import json, os, pathlib, re, subprocess, sys, time
sys.path[:] = [p for p in sys.path if os.path.realpath(p or ".") != os.path.dirname(os.path.realpath(__file__))]

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
ST = SH / "growth" / "discord_bridge_state.json"
ENVF = pathlib.Path("/root/.hermes/.env")
CH = os.environ.get("BRIDGE_CHANNEL", "1470423368569327864")
DRY = "--dry" in sys.argv
INBOX = pathlib.Path("/root/sync/document/Inbox") if pathlib.Path("/root/sync/document/Inbox").is_dir() else SH / "inbox"


def env(k, d=""):
    v = os.environ.get(k, "")
    try:
        for l in ENVF.read_text(errors="replace").splitlines():
            if l.startswith(k + "="): v = l.split("=", 1)[1].strip().strip('"').strip("'")
    except OSError: pass
    return v or d


def api(method, path, **kw):
    import requests
    r = requests.request(method, "https://discord.com/api/v10" + path,
                         headers={"Authorization": "Bot " + env("DISCORD_BOT_TOKEN")}, timeout=20, **kw)
    return r


def post(msg):
    if DRY: print("  [post]", msg[:100]); return
    api("POST", f"/channels/{CH}/messages", json={"content": msg[:1900], "allowed_mentions": {"parse": []}})


def run(script, *args, limit=400):
    p = subprocess.run([sys.executable, str(SH / "bin" / script), *args], capture_output=True, text=True, timeout=180)
    return ((p.stdout or "") + (p.stderr or "")).strip()[:limit]


def handle(content, author_id, atts):
    t = content.strip()
    m = re.match(r"^(done|snooze|draft)\s+(\d+)(?:\s+(\S+))?$", t) or re.match(r"^(\d+)\s+(done|draft)$", t)
    if m:
        if m.group(2) and m.group(2).isdigit() is False and m.group(1).isdigit():
            tid, act, extra = m.group(1), m.group(2), None
        elif m.group(1).isdigit():
            tid, act, extra = m.group(1), m.group(2), None
        else:
            tid, act, extra = m.group(2), m.group(1), m.group(3) if m.lastindex and m.lastindex > 2 else None
        args = [tid, act] + ([extra] if extra else [])
        return run("brief_action.py", *args)
    m = re.match(r"^bill\s+([\d.]+)\s+(\d{1,2})\s+(.+)$", t)
    if m:
        import sqlite3
        c = sqlite3.connect(SH / "growth" / "money.db")
        c.execute("CREATE TABLE IF NOT EXISTS bills(id INTEGER PRIMARY KEY, name TEXT, amount REAL, due_day INTEGER, note TEXT)")
        c.execute("INSERT INTO bills(name,amount,due_day,note) VALUES(?,?,?,?)",
                  (m.group(3).strip()[:60], float(m.group(1)), int(m.group(2)), f"from discord {author_id}"))
        c.commit()
        return f"บันทึกบิล: {m.group(3)} {m.group(1)} บาท ครบวันที่ {m.group(2)}"
    m = re.match(r"^grade\s+(\d+)\s+(good|bad)$", t)
    if m:
        return run("study_coach.py", "grade", m.group(1), m.group(2))
    m = re.match(r"^answer\s+(\d+)$", t)
    if m:
        return run("study_coach.py", "answer", m.group(1))
    m = re.match(r"^tag\s+(\d+)\s+(.+)$", t)
    if m:
        return run("money_tag.py", "tag", m.group(1), m.group(2))
    m = re.match(r"^tags?(?:\s+(\d+))?$", t)
    if m:
        args = ["list"] + ([m.group(1)] if m.group(1) else [])
        return run("money_tag.py", *args)
    m = re.match(r"^find\s+(.+)$", t)
    if m:
        out = run("file_index.py", "search", m.group(1), limit=900)
        return "\n".join(out.splitlines()[:6])
    m = re.match(r"^note\s+(.+)$", t, re.S)
    if m:
        p = SH / "notes.md"
        with open(p, "a", encoding="utf-8") as fh:
            fh.write(f"- [{time.strftime('%F %H:%M')}] {m.group(1).strip()}\n")
        return "จดโน้ตแล้ว"
    if atts:
        INBOX.mkdir(parents=True, exist_ok=True)
        got = []
        for a in atts:
            url, fn = a.get("url"), a.get("filename", "file.bin")
            if not url: continue
            safe = re.sub(r"[^\w.\-ก-๙]", "_", fn)[-80:]
            r = api_get(url)
            if r is not None:
                (INBOX / safe).write_bytes(r)
                got.append(safe)
        if got:
            if (SH / "bin" / "inbox_router.py").is_file():
                subprocess.run([sys.executable, str(SH / "bin" / "inbox_router.py")], capture_output=True, timeout=180)
            if (SH / "bin" / "slip_ocr.py").is_file():
                subprocess.run([sys.executable, str(SH / "bin" / "slip_ocr.py")], capture_output=True, timeout=240)
            subprocess.run([sys.executable, str(SH / "bin" / "file_index.py"), "index"], capture_output=True, timeout=180)
            return "รับไฟล์: " + ", ".join(got)
    return ""


def api_get(url):
    try:
        import requests
        r = requests.get(url, timeout=30)
        return r.content if r.status_code == 200 else None
    except Exception:
        return None


def main():
    try:
        st = json.loads(ST.read_text())
    except Exception:
        st = {"last": "0"}
    r = api("GET", f"/channels/{CH}/messages", params={"limit": 20})
    if r.status_code != 200:
        print("discord_bridge: อ่านช่องไม่ได้", r.status_code, r.text[:120]); return 1
    msgs = sorted(r.json(), key=lambda m: int(m["id"]))
    last = st.get("last", "0"); new = []
    for m in msgs:
        if int(m["id"]) <= int(last): continue
        if m.get("author", {}).get("bot"): continue
        new.append(m)
    out = []
    for m in new:
        res = handle(m.get("content", ""), m.get("author", {}).get("id", ""), m.get("attachments") or [])
        if res:
            out.append(res); post(f"🤖 {res}")
    if new:
        st["last"] = new[-1]["id"]; ST.write_text(json.dumps(st))
    print("new:", len(new), "handled:", len(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
