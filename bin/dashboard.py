#!/usr/bin/env python3
"""dashboard.py — แผงควบคุมส่วนตัว (bind 127.0.0.1:8898 · ต้องมี ?k=TOKEN · ไม่เปิด public)
แสดง: เงินวันนี้/เดือนนี้ · cb status · tasks · cost วันนี้ · ค้นหาไฟล์ (files.db)
"""
import html, json, os, pathlib, secrets, sqlite3, sys, urllib.parse
sys.path[:] = [p for p in sys.path if os.path.realpath(p or ".") != os.path.dirname(os.path.realpath(__file__))]
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from datetime import datetime, timedelta, timezone

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
TOKF = SH / ".dash_token"
TZ = timezone(timedelta(hours=7))


def tok():
    if not TOKF.exists(): TOKF.write_text(secrets.token_hex(16)); TOKF.chmod(0o600)
    return TOKF.read_text().strip()


def q(db, sql, args=()):
    try:
        c = sqlite3.connect(SH / "growth" / db); r = c.execute(sql, args).fetchall(); c.close(); return r
    except Exception:
        return []


def search_docs(word):
    db = SH / "growth" / "files.db"
    if not db.exists() or not word: return []
    c = sqlite3.connect(db)
    try:
        rows = c.execute("SELECT path, substr(text,1,160) FROM docs_fts WHERE text LIKE ? LIMIT 8", (f"%{word}%",)).fetchall()
    except Exception:
        rows = []
    c.close(); return rows


def page(k, word=""):
    now = datetime.now(TZ)
    day0 = int(now.replace(hour=0, minute=0, second=0, microsecond=0).timestamp())
    mon0 = int(now.replace(day=1, hour=0, minute=0, second=0, microsecond=0).timestamp())
    dout = q("money.db", "SELECT coalesce(sum(amount),0) FROM txns WHERE direction='out' AND ts>=?", (day0,))
    din = q("money.db", "SELECT coalesce(sum(amount),0) FROM txns WHERE direction='in' AND ts>=?", (day0,))
    mout = q("money.db", "SELECT coalesce(sum(amount),0) FROM txns WHERE direction='out' AND ts>=?", (mon0,))
    last = q("money.db", "SELECT ts,amount,direction,note FROM txns ORDER BY id DESC LIMIT 6")
    cbs = q("cb.db", "SELECT name,state,cooldown_until,last_status FROM health ORDER BY name")
    tks = q("tasks.db", "SELECT id,goal,current,steps,status FROM tasks ORDER BY id DESC LIMIT 8")
    cost = q("cost.db", "SELECT count(*), coalesce(sum(usd),0) FROM calls WHERE ts>=?", (day0,))
    rows = []
    for ts, amt, d, note in last:
        t = datetime.fromtimestamp(ts, TZ).strftime("%d/%m %H:%M")
        rows.append(f"<tr><td>{t}</td><td>{'เข้า' if d=='in' else 'ออก'}</td><td>{amt:,.2f}</td><td>{html.escape(str(note or '')[:40])}</td></tr>")
    cb_rows = "".join(f"<tr><td>{n}</td><td>{s}</td><td>{ls}</td></tr>" for n, s, cu, ls in cbs) or "<tr><td colspan=3>—</td></tr>"
    tk_rows = "".join(f"<tr><td>#{i}</td><td>{html.escape(g[:50])}</td><td>{c}/{len(json.loads(j))}</td><td>{st}</td></tr>" for i, g, c, j, st in tks) or "<tr><td colspan=4>—</td></tr>"
    sr = "".join(f"<li><b>{html.escape(p.split('/')[-1])}</b> — {html.escape((s or '')[:90])}</li>" for p, s in search_docs(word))
    return f"""<html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>
<style>body{{font-family:sans-serif;max-width:760px;margin:auto;padding:12px;background:#f8fafc;color:#111827}}
h2{{color:#0e7c86;margin:18px 0 6px}}table{{width:100%;border-collapse:collapse;background:#fff}}
td,th{{border:1px solid #e5e7eb;padding:5px 7px;font-size:13px;text-align:left}}.big{{font-size:20px;font-weight:bold}}
form{{display:flex;gap:6px;margin-top:6px}}input[type=text]{{flex:1;padding:8px}}</style></head><body>
<h1>Agent Ka · Dashboard <small style="color:#6b7280;font-size:12px">{now.strftime('%d/%m %H:%M')}</small></h1>
<h2>💰 เงินวันนี้</h2><p class="big">ออก {dout[0][0]:,.2f} · เข้า {din[0][0]:,.2f} · เดือนนี้จ่าย {mout[0][0]:,.2f}</p>
<table><tr><th>เวลา</th><th>ทิศ</th><th>ยอด</th><th>หมายเหตุ</th></tr>{''.join(rows)}</table>
<h2>⚙️ Engine (cb)</h2><table><tr><th>engine</th><th>state</th><th>last</th></tr>{cb_rows}</table>
<h2>📋 Tasks</h2><table><tr><th>#</th><th>goal</th><th>step</th><th>status</th></tr>{tk_rows}</table>
<h2>💵 API วันนี้</h2><p>{cost[0][0]} calls · ${cost[0][1]:.4f}</p>
<h2>🔍 ค้นหาไฟล์</h2><form method=get action="/"><input type=hidden name=k value="{k}">
<input type=text name=q value="{html.escape(word)}" placeholder="คำค้น"><button>ค้นหา</button></form><ul>{sr}</ul>
</body></html>"""


class H(BaseHTTPRequestHandler):
    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        qs = urllib.parse.parse_qs(u.query)
        if (qs.get("k") or [""])[0] != tok():
            self.send_response(403); self.end_headers(); self.wfile.write(b"forbidden"); return
        body = page(tok(), (qs.get("q") or [""])[0]).encode()
        self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)

    def log_message(self, *a): pass


if __name__ == "__main__":
    print("dashboard on 127.0.0.1:8898 token:", tok(), flush=True)
    ThreadingHTTPServer(("127.0.0.1", 8898), H).serve_forever()
