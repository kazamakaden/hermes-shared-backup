#!/usr/bin/env python3
"""notify_hook.py — รับ Android notification webhook -> logs/notify.jsonl (+ bank -> money.db -> Discord)
listen 127.0.0.1:8799  POST /hook/notify?k=TOKEN  body JSON {app,title,text,ts}"""
import hashlib, json, os, pathlib, re, sqlite3, sys, time
sys.path[:] = [p for p in sys.path if os.path.realpath(p or ".") != os.path.dirname(os.path.realpath(__file__))]
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs
from datetime import datetime, timezone, timedelta
import requests

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
TOKEN = (SH / ".notify_token").read_text().strip()
DB = SH / "growth" / "money.db"
LOG = SH / "logs" / "notify.jsonl"
ENVF = pathlib.Path("/root/.hermes/.env")
TZ = timezone(timedelta(hours=7))
CH_OUT, CH_IN, CH_SUM = "1570363223134183505", "1570363192813821992", "1570362780207554590"
BANK_HINT = ("krungthai", "กรุงไทย", "kbank", "scb", "ออมสิน", "กรุงศรี", "ttb", "ธนาคาร")


def env(k, d=""):
    v = os.environ.get(k, "")
    try:
        for l in ENVF.read_text(errors="replace").splitlines():
            if l.startswith(k + "="): v = l.split("=", 1)[1].strip().strip('"').strip("'")
    except OSError: pass
    return v or d


def post(ch, msg):
    try:
        r = requests.post(f"https://discord.com/api/v10/channels/{ch}/messages",
                          headers={"Authorization": "Bot " + env("DISCORD_BOT_TOKEN")},
                          json={"content": msg[:1900], "allowed_mentions": {"parse": []}}, timeout=15)
        return r.status_code
    except Exception:                                               # noqa: BLE001
        return 0


def parse(text):
    m = re.search(r"([\d,]+(?:\.\d{2})?)\s*บาท", text)
    if not m: return None
    try: amt = float(m.group(1).replace(",", ""))
    except ValueError: return None
    if any(k in text for k in ("เข้า", "ฝาก", "รับ", "ได้รับ")): d = "in"
    elif any(k in text for k in ("ออก", "โอน", "จ่าย", "ชำระ", "ซื้อ", "ถอน")): d = "out"
    else: return None
    note = (re.search(r"ไปยัง\s*([^\n]{0,50})", text) or re.search(r"บัญชี\s*([0-9xX\-]{4,})", text)
            or re.search(r"จาก\s*([^\n]{0,50})", text))
    return amt, d, (note.group(1).strip() if note else text[:60])


def save_bank(app, title, text):
    p = parse(text)
    if not p: return None
    amt, d, note = p
    ts = int(time.time())
    mid = "ntf:" + hashlib.md5((text or "").encode()).hexdigest()[:16]
    DB.parent.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(DB)
    c.execute("CREATE TABLE IF NOT EXISTS txns(id INTEGER PRIMARY KEY, msg_id TEXT UNIQUE, ts INTEGER, amount REAL, direction TEXT, ref TEXT, note TEXT)")
    if c.execute("SELECT 1 FROM txns WHERE msg_id=?", (mid,)).fetchone():
        c.close(); return "dup"
    if c.execute("SELECT 1 FROM txns WHERE direction=? AND abs(amount-?)<0.01 AND abs(ts-?)<=300 AND msg_id NOT LIKE 'ntf:%'", (d, amt, ts)).fetchone():
        c.close(); return "dup_email"
    c.execute("INSERT INTO txns(msg_id,ts,amount,direction,ref,note) VALUES(?,?,?,?,?,?)", (mid, ts, amt, d, "notify", note[:60]))
    c.commit(); c.close()
    when = datetime.fromtimestamp(ts, TZ).strftime("%d/%m %H:%M")
    if d == "out":
        post(CH_OUT, f"💸 **โอนออก** {amt:,.2f} บาท (แจ้งเตือนมือถือ)\n→ {note}\n🕒 {when}")
    else:
        post(CH_IN, f"💰 **เงินเข้า** {amt:,.2f} บาท (แจ้งเตือนมือถือ)\n← {note}\n🕒 {when}")
    c = sqlite3.connect(DB)
    dout = c.execute("SELECT coalesce(sum(amount),0) FROM txns WHERE direction='out' AND ts>=?", (int(datetime.now(TZ).replace(hour=0, minute=0, second=0, microsecond=0).timestamp()),)).fetchone()[0]
    cin = c.execute("SELECT coalesce(sum(amount),0) FROM txns WHERE direction='in' AND ts>=?", (int(datetime.now(TZ).replace(hour=0, minute=0, second=0, microsecond=0).timestamp()),)).fetchone()[0]
    c.close()
    post(CH_SUM, f"📊 **สรุป** {'ออก' if d=='out' else 'เข้า'} {amt:,.2f} · วันนี้ ออก {dout:,.2f} · เข้า {cin:,.2f}")
    return "ok"


class H(BaseHTTPRequestHandler):
    def _send(self, code, obj):
        b = json.dumps(obj).encode()
        self.send_response(code); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)

    def do_POST(self):
        u = urlparse(self.path)
        if u.path.rstrip("/") != "/hook/notify":
            return self._send(404, {"err": "not found"})
        if (parse_qs(u.query).get("k") or [""])[0] != TOKEN:
            return self._send(403, {"err": "bad token"})
        try:
            ln = int(self.headers.get("Content-Length", "0"))
            data = json.loads(self.rfile.read(min(ln, 65536)) or b"{}")
        except Exception:                                           # noqa: BLE001
            return self._send(400, {"err": "bad json"})
        if isinstance(data, str): data = {"text": data}
        app, title, text = str(data.get("app", "")), str(data.get("title", "")), str(data.get("text", ""))
        LOG.parent.mkdir(parents=True, exist_ok=True)
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps({"ts": int(time.time()), "app": app, "title": title, "text": text}, ensure_ascii=False) + "\n")
        blob = f"{app} {title} {text}"
        res = "logged"
        if any(k in blob.lower() for k in BANK_HINT):
            try: res = save_bank(app, title, text) or "logged"
            except Exception as e: res = "parse_err:" + type(e).__name__
        return self._send(200, {"ok": True, "result": res})

    def do_GET(self):
        if urlparse(self.path).path == "/hook/ping":
            return self._send(200, {"ok": True})
        return self._send(404, {"err": "not found"})

    def log_message(self, *a): pass


if __name__ == "__main__":
    print("notify_hook on 127.0.0.1:8799", flush=True)
    ThreadingHTTPServer(("127.0.0.1", 8799), H).serve_forever()
