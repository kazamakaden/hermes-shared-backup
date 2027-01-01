#!/usr/bin/env python3
"""Activity QR check-in server (stdlib only, SQLite storage).

Run: python3 server.py [port]  (default 8801)
Served behind nginx at /checkin/ (proxy_pass strips /checkin/ -> /).
Endpoints:
  GET  /            -> student check-in page
  GET  /screen      -> rotating QR screen page
  GET  /api/screen?ev=EV1&pin=2468  -> JSON for screen
  POST /api/checkin -> JSON check-in
"""
import hashlib
import hmac
import json
import re
import sqlite3
import sys
import time
import calendar
import subprocess
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

BASE = Path(__file__).resolve().parent
DB = BASE / "data.sqlite"
TZ_OFFSET = 7 * 3600  # Asia/Bangkok


def now_ms():
    return int(time.time() * 1000)


def fmt(ms):
    t = time.gmtime(ms / 1000 + TZ_OFFSET)
    return time.strftime("%Y-%m-%d %H:%M:%S", t)


def db():
    con = sqlite3.connect(DB, timeout=15)
    con.row_factory = sqlite3.Row
    try:
        con.execute("PRAGMA busy_timeout=15000")
        con.execute("PRAGMA synchronous=NORMAL")
    except sqlite3.OperationalError:
        pass
    return con


def init_db():
    con = db()
    con.executescript(
        """
        CREATE TABLE IF NOT EXISTS config (k TEXT PRIMARY KEY, v TEXT);
        CREATE TABLE IF NOT EXISTS events (
            id TEXT PRIMARY KEY, name TEXT, start_ms INTEGER, end_ms INTEGER,
            active INTEGER DEFAULT 1, lat REAL DEFAULT 0, lng REAL DEFAULT 0, radius_m REAL DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS students (
            token TEXT PRIMARY KEY, student_id TEXT UNIQUE, name TEXT, branch TEXT,
            created_at INTEGER, device TEXT
        );
        CREATE TABLE IF NOT EXISTS roster (
            student_id TEXT PRIMARY KEY, name TEXT, branch TEXT
        );
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT, ts_ms INTEGER, activity_id TEXT, activity_name TEXT,
            student_id TEXT, name TEXT, branch TEXT, device TEXT, slot TEXT, status TEXT, distance_m TEXT
        );
        """
    )
    for k, v in [("screen_pin", "2468"), ("admin_pin", "1357"), ("base_url", "https://162-35-23-55.sslip.io/checkin/")]:
        if not con.execute("SELECT 1 FROM config WHERE k=?", (k,)).fetchone():
            con.execute("INSERT INTO config(k,v) VALUES(?,?)", (k, v))
    if not con.execute("SELECT 1 FROM config WHERE k='secret'").fetchone():
        con.execute("INSERT INTO config(k,v) VALUES('secret',?)", (hashlib.sha256(str(time.time()).encode()).hexdigest(),))
    if not con.execute("SELECT 1 FROM events").fetchone():
        con.execute(
            "INSERT INTO events(id,name,start_ms,end_ms,active) VALUES(?,?,?,?,1)",
            ("EV1", "กิจกรรมตัวอย่าง", now_ms() - 3600_000, now_ms() + 6 * 3600_000),
        )
    try:
        con.execute("PRAGMA journal_mode=WAL")
    except sqlite3.OperationalError:
        pass
    con.executescript(
        """
        CREATE INDEX IF NOT EXISTS idx_att_ev_stu ON attendance(activity_id, student_id);
        CREATE INDEX IF NOT EXISTS idx_att_ev_dev ON attendance(activity_id, device);
        CREATE INDEX IF NOT EXISTS idx_att_ts ON attendance(ts_ms);
        """
    )
    con.commit()
    con.close()


def cfg(key):
    con = db()
    r = con.execute("SELECT v FROM config WHERE k=?", (key,)).fetchone()
    con.close()
    return r["v"] if r else ""


def code_for(ev, slot):
    secret = cfg("secret").encode()
    raw = hmac.new(secret, f"{ev}:{slot}".encode(), hashlib.sha256).hexdigest()
    return raw[:10]


def qr_ttl():
    try:
        v = int(cfg("qr_ttl") or 60)
    except (TypeError, ValueError):
        v = 60
    return v if 15 <= v <= 3600 else 60


def slot_of(ms):
    return ms // (qr_ttl() * 1000)


def get_event(ev_id):
    con = db()
    r = con.execute("SELECT * FROM events WHERE id=?", (str(ev_id),)).fetchone()
    con.close()
    return dict(r) if r else None


def dist_m(lat1, lng1, lat2, lng2):
    import math

    R = 6371000.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lng2 - lng1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * R * math.asin(math.sqrt(a))


def api_screen(ev_id, pin):
    want = cfg("screen_pin")
    if want and str(pin) != want:
        return {"ok": False, "error": "PIN ไม่ถูกต้อง", "need_pin": True}
    ev = get_event(ev_id)
    if not ev:
        return {"ok": False, "error": f"ไม่พบกิจกรรม {ev_id}"}
    now = now_ms()
    slot = slot_of(now)
    code = code_for(ev["id"], slot)
    url = cfg("base_url") + "?ev=" + urllib.parse.quote(ev["id"]) + "&code=" + code
    return {
        "ok": True, "evId": ev["id"], "evName": ev["name"], "slot": slot, "code": code,
        "url": url, "serverTime": now, "open": ev["start_ms"] <= now <= ev["end_ms"], "ttl": qr_ttl(),
    }


_TITLE = ("เด็กชาย", "เด็กหญิง", "นางสาว", "นาย", "นาง", "ด.ช.", "ด.ญ.")


GSYNC = "/root/hermes_shared/bin/checkin_gsync.sh"


_gsync_last = [0.0]


def kick_gsync(ev_id, wait=False):
    import os
    try:
        if wait:
            p = subprocess.run(["bash", GSYNC, ev_id], capture_output=True, text=True, timeout=90)
            return p.stdout.strip()[:2000] or p.stderr.strip()[:500]
        now = time.time()
        if now - _gsync_last[0] < 10:   # throttle: at most one background sync / 10 s
            return "throttled"
        _gsync_last[0] = now
        subprocess.Popen(["bash", GSYNC, ev_id], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                         start_new_session=True)
        return "queued"
    except Exception as e:  # noqa: BLE001
        return f"sync error: {e}"


def _norm(s):
    t = "".join(str(s).split()).replace("\u200b", "").lower()
    for pre in _TITLE:
        if t.startswith(pre):
            t = t[len(pre):]
            break
    return t


def api_checkin(p):
    now = now_ms()
    ev = get_event(p.get("ev"))
    if not ev:
        return {"ok": False, "error": "ไม่พบกิจกรรมนี้"}
    if not ev["active"]:
        return {"ok": False, "error": "กิจกรรมนี้ปิดรับแล้ว"}
    if now < ev["start_ms"] or now > ev["end_ms"]:
        return {"ok": False, "error": f"อยู่นอกเวลากิจกรรม (เปิด {fmt(ev['start_ms'])} - {fmt(ev['end_ms'])})"}
    s_now = slot_of(now)
    code = str(p.get("code") or "")
    if code not in (code_for(ev["id"], s_now), code_for(ev["id"], s_now - 1)):
        return {"ok": False, "error": "QR หมดอายุ กรุณาสแกน QR ใหม่บนจอ", "expired": True}

    distance = ""
    if ev["radius_m"] and ev["radius_m"] > 0 and ev["lat"] and ev["lng"]:
        ge = str(p.get("geoerr") or "")
        if ge == "1" or ge == "denied":
            return {"ok": False, "error": "เบราว์เซอร์ถูกปฏิเสธสิทธิ์ตำแหน่ง — กดไอคอนกุญแจ/แม่กุญแจข้าง URL → อนุญาต Location แล้วสแกนใหม่"}
        if ge in ("2", "3", "unsupported"):
            return {"ok": False, "error": "อ่านพิกัดไม่สำเร็จ — เปิด GPS (Location) ในมือถือ ลองออกที่โล่ง/ใกล้หน้าต่าง แล้วสแกน QR ใหม่อีกครั้ง"}
        try:
            lat, lng = float(p.get("lat")), float(p.get("lng"))
        except (TypeError, ValueError):
            return {"ok": False, "error": "กิจกรรมนี้ต้องเปิดตำแหน่ง (GPS) บนมือถือก่อนเช็กอิน"}
        acc = float(p.get("acc") or 0)
        if not lat or not lng:
            return {"ok": False, "error": "กิจกรรมนี้ต้องเปิดตำแหน่ง (GPS) บนมือถือก่อนเช็กอิน"}
        d = dist_m(lat, lng, ev["lat"], ev["lng"])
        distance = str(round(d))
        if d > ev["radius_m"] + acc:
            return {"ok": False, "error": f"คุณอยู่นอกพื้นที่กิจกรรม (ห่าง {distance} ม. / อนุญาต {int(ev['radius_m'])} ม.)"}

    con = db()
    try:
        sid_in = str(p.get("sid") or p.get("student_id") or "").strip()
        stu = None
        if p.get("token"):
            stu = con.execute("SELECT * FROM students WHERE token=?", (str(p["token"]),)).fetchone()
            if not stu and not sid_in:
                return {"ok": False, "need_register": True, "error": "บัตรในเครื่องนี้ใช้ไม่ได้แล้ว กรุณากรอกชื่อ-รหัสอีกครั้ง"}
        if not stu and sid_in:
            stu = con.execute("SELECT * FROM students WHERE student_id=?", (sid_in,)).fetchone()
        # roster check: if a roster is loaded, the id must exist and the name must match
        roster_branch = ""
        if sid_in:
            n = con.execute("SELECT COUNT(*) c FROM roster").fetchone()["c"]
            if n > 0:
                r = con.execute("SELECT name, branch FROM roster WHERE student_id=?", (sid_in,)).fetchone()
                if not r:
                    return {"ok": False, "error": f"ไม่พบรหัสนักศึกษา {sid_in} ในทะเบียน"}
                if p.get("name"):
                    a, b = _norm(p["name"]), _norm(r["name"])
                    if a != b:
                        return {"ok": False, "error": f"ชื่อ-สกุลไม่ตรงกับทะเบียนของรหัส {sid_in} — กรุณาพิมพ์ชื่อ-สกุลภาษาไทยให้ตรงทะเบียน (ไม่ต้องใส่คำนำหน้าก็ได้)"}
                roster_branch = r["branch"] or ""
        if not stu:
            if not (p.get("name") and sid_in and (p.get("branch") or roster_branch)):
                return {"ok": False, "error": "กรุณากรอกชื่อ รหัสนักศึกษา และสาขา"}
            token = hashlib.sha256(f"{sid_in}:{now}:{p.get('device','')}".encode()).hexdigest()[:32]
            br = roster_branch or str(p["branch"])
            con.execute(
                "INSERT INTO students(token,student_id,name,branch,created_at,device) VALUES(?,?,?,?,?,?)",
                (token, sid_in, str(p["name"]), br, now, str(p.get("device", ""))),
            )
            con.commit()
            stu = con.execute("SELECT * FROM students WHERE token=?", (token,)).fetchone()
        else:
            if p.get("name") and _norm(p["name"]) != _norm(stu["name"]):
                return {"ok": False, "error": f"อุปกรณ์นี้ผูกกับบัตรของ {stu['name']} แล้ว"}

        token, sid, name, branch = stu["token"], stu["student_id"], stu["name"], stu["branch"]
        dup = con.execute(
            "SELECT ts_ms FROM attendance WHERE activity_id=? AND student_id=?", (ev["id"], sid)
        ).fetchone()
        if dup:
            return {"ok": True, "already": True, "name": name, "sid": sid, "branch": branch, "evName": ev["name"],
                    "at": fmt(dup["ts_ms"]), "serverTime": now, "token": token}
        dev = str(p.get("device") or "")
        if dev:
            clash = con.execute(
                "SELECT student_id FROM attendance WHERE activity_id=? AND device=? AND student_id<>?",
                (ev["id"], dev, sid),
            ).fetchone()
            if clash:
                return {"ok": False, "error": "อุปกรณ์นี้ใช้เช็กอินให้นักเรียนคนอื่นในกิจกรรมนี้แล้ว"}
        con.execute(
            "INSERT INTO attendance(ts_ms,activity_id,activity_name,student_id,name,branch,device,slot,status,distance_m) VALUES(?,?,?,?,?,?,?,?,?,?)",
            (now, ev["id"], ev["name"], sid, name, branch, dev, code, "auto", distance),
        )
        con.commit()
        kick_gsync(ev["id"])
        # anomaly flags (stored in status when suspicious)
        flags = []
        other = con.execute(
            "SELECT COUNT(DISTINCT student_id) c FROM attendance WHERE device=? AND student_id<>?",
            (dev, sid)).fetchone()["c"] if dev else 0
        if other:
            flags.append("device_used_by_other_student")
        return {"ok": True, "name": name, "sid": sid, "branch": branch, "evName": ev["name"], "at": fmt(now),
                "serverTime": now, "token": token, "flags": flags}
    finally:
        con.close()




def parse_local_ms(txt):
    """'YYYY-MM-DD HH:MM' Asia/Bangkok -> ms"""
    try:
        t = time.strptime(str(txt).strip(), "%Y-%m-%d %H:%M")
    except ValueError:
        return None
    return (calendar.timegm(t) - 7 * 3600) * 1000


def admin_ok(pin):
    return str(pin) == cfg("admin_pin")


def api_admin_events(pin):
    if not admin_ok(pin):
        return {"ok": False, "error": "PIN แอดมินไม่ถูกต้อง"}
    con = db()
    evs = []
    for r in con.execute("SELECT * FROM events ORDER BY start_ms DESC, id DESC"):
        cnt = con.execute("SELECT COUNT(*) c FROM attendance WHERE activity_id=?", (r["id"],)).fetchone()["c"]
        evs.append({"id": r["id"], "name": r["name"], "start": fmt(r["start_ms"]), "end": fmt(r["end_ms"]),
                    "active": bool(r["active"]), "lat": r["lat"], "lng": r["lng"], "radius_m": r["radius_m"], "count": cnt})
    con.close()
    return {"ok": True, "events": evs, "qr_ttl": qr_ttl()}


def next_ev_id(con):
    """Return the next free EVn id (max numeric suffix among EV<n> + 1)."""
    mx = 0
    for r in con.execute("SELECT id FROM events"):
        m = re.match(r"^EV(\d+)$", str(r["id"]).strip(), re.I)
        if m:
            mx = max(mx, int(m.group(1)))
    n = mx + 1
    while con.execute("SELECT 1 FROM events WHERE id=?", (f"EV{n}",)).fetchone():
        n += 1
    return f"EV{n}"


def api_admin_save_event(pin, p):
    if not admin_ok(pin):
        return {"ok": False, "error": "PIN แอดมินไม่ถูกต้อง"}
    ev_id = str(p.get("id") or "").strip()
    name = str(p.get("name") or "").strip()
    st = parse_local_ms(p.get("start"))
    en = parse_local_ms(p.get("end"))
    if not name or st is None or en is None:
        return {"ok": False, "error": "กรอกชื่อกิจกรรม, เวลาเริ่ม/สิ้นสุด (YYYY-MM-DD HH:MM) — ไม่ต้องใส่ ID ก็ได้ ระบบตั้ง EV<เลขถัดไป> ให้เอง"}
    if en <= st:
        return {"ok": False, "error": "เวลาสิ้นสุดต้องหลังเวลาเริ่ม"}
    try:
        lat = float(p.get("lat") or 0); lng = float(p.get("lng") or 0); rad = float(p.get("radius_m") or 0)
    except (TypeError, ValueError):
        return {"ok": False, "error": "lat/lng/radius ต้องเป็นตัวเลข"}
    active = 1 if p.get("active", True) not in (False, "false", 0, "0") else 0
    con = db()
    if not ev_id:
        ev_id = next_ev_id(con)
    con.execute("""INSERT INTO events(id,name,start_ms,end_ms,active,lat,lng,radius_m) VALUES(?,?,?,?,?,?,?,?)
                   ON CONFLICT(id) DO UPDATE SET name=excluded.name, start_ms=excluded.start_ms, end_ms=excluded.end_ms,
                   active=excluded.active, lat=excluded.lat, lng=excluded.lng, radius_m=excluded.radius_m""",
                (ev_id, name, st, en, active, lat, lng, rad))
    con.commit(); con.close()
    return {"ok": True, "message": f"บันทึก {ev_id} แล้ว"}


def api_admin_evdel(pin, p):
    """Delete an event and its attendance rows. Requires confirm text 'ลบกิจกรรม'."""
    if not admin_ok(pin):
        return {"ok": False, "error": "PIN แอดมินไม่ถูกต้อง"}
    ev = str(p.get("ev") or "").strip()
    if str(p.get("confirm") or "").strip() != "ลบกิจกรรม":
        return {"ok": False, "error": "ต้องพิมพ์คำยืนยันให้ตรง: ลบกิจกรรม"}
    con = db()
    if not con.execute("SELECT 1 FROM events WHERE id=?", (ev,)).fetchone():
        con.close(); return {"ok": False, "error": "ไม่พบกิจกรรม " + ev}
    n = con.execute("DELETE FROM attendance WHERE activity_id=?", (ev,)).rowcount
    con.execute("DELETE FROM events WHERE id=?", (ev,))
    con.commit(); con.close()
    return {"ok": True, "message": f"ลบกิจกรรม {ev} แล้ว (ลบรายชื่อเช็กอิน {n} แถว)"}


def api_admin_setting(pin, p):
    """Set QR code rotation TTL in seconds (15-1800)."""
    if not admin_ok(pin):
        return {"ok": False, "error": "PIN แอดมินไม่ถูกต้อง"}
    try:
        ttl = int(p.get("qr_ttl"))
    except (TypeError, ValueError):
        return {"ok": False, "error": "qr_ttl ต้องเป็นตัวเลขวินาที"}
    if not (15 <= ttl <= 1800):
        return {"ok": False, "error": "อายุรหัส QR ตั้งได้ 15-1800 วินาที"}
    con = db()
    con.execute("INSERT INTO config(k,v) VALUES('qr_ttl',?) ON CONFLICT(k) DO UPDATE SET v=excluded.v", (str(ttl),))
    con.commit(); con.close()
    return {"ok": True, "message": f"ตั้งอายุรหัส QR = {ttl} วินาทีแล้ว", "qr_ttl": ttl}


def api_admin_evend(pin, p):
    """Admin quick control: close QR now (action=close) or shift end by minutes (action=add, minutes=N).
    Also action=set with end='YYYY-MM-DD HH:MM'."""
    if not admin_ok(pin):
        return {"ok": False, "error": "PIN แอดมินไม่ถูกต้อง"}
    ev = str(p.get("ev") or "").strip()
    action = str(p.get("action") or "close")
    con = db()
    row = con.execute("SELECT end_ms FROM events WHERE id=?", (ev,)).fetchone()
    if not row:
        con.close(); return {"ok": False, "error": "ไม่พบกิจกรรม " + ev}
    now = int(time.time() * 1000)
    if action == "close":
        new_end = now
    elif action == "add":
        try:
            mins = int(p.get("minutes") or 30)
        except (TypeError, ValueError):
            con.close(); return {"ok": False, "error": "minutes ต้องเป็นตัวเลข"}
        new_end = max(row["end_ms"], now) + mins * 60000
    elif action == "set":
        new_end = parse_local_ms(p.get("end"))
        if new_end is None:
            con.close(); return {"ok": False, "error": "รูปแบบเวลา YYYY-MM-DD HH:MM"}
    else:
        con.close(); return {"ok": False, "error": "action ต้องเป็น close/add/set"}
    con.execute("UPDATE events SET end_ms=? WHERE id=?", (new_end, ev))
    con.commit(); con.close()
    return {"ok": True, "message": "อัปเดตเวลาปิด QR เป็น " + fmt(new_end), "end": fmt(new_end)}


def api_admin_att(pin, ev):
    if not admin_ok(pin):
        return {"ok": False, "error": "PIN แอดมินไม่ถูกต้อง"}
    con = db()
    rows = con.execute("SELECT * FROM attendance WHERE activity_id=? ORDER BY ts_ms DESC LIMIT 300", (ev,)).fetchall()
    out = [{"at": fmt(r["ts_ms"]), "sid": r["student_id"], "name": r["name"], "branch": r["branch"],
            "device": r["device"], "distance": r["distance_m"]} for r in rows]
    con.close()
    return {"ok": True, "rows": out}


class Handler(BaseHTTPRequestHandler):
    server_version = "checkin/1.0"

    def log_message(self, *a):
        pass

    def _send(self, code, ctype, body: bytes):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _json(self, obj, code=200):
        self._send(code, "application/json; charset=utf-8", json.dumps(obj, ensure_ascii=False).encode())

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        q = urllib.parse.parse_qs(u.query)
        if u.path in ("/", ""):
            return self._send(200, "text/html; charset=utf-8", (BASE / "index.html").read_bytes())
        if u.path == "/screen":
            return self._send(200, "text/html; charset=utf-8", (BASE / "screen.html").read_bytes())
        if u.path == "/animateicons-lucide.js":
            import gzip as _gz
            fp = BASE / "animateicons-lucide.js.gz"
            gz = _gz.compress(fp.read_bytes(), 9) if not fp.exists() else fp.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/javascript; charset=utf-8")
            self.send_header("Content-Encoding", "gzip")
            self.send_header("Cache-Control", "public, max-age=86400")
            self.send_header("Content-Length", str(len(gz)))
            self.end_headers()
            self.wfile.write(gz)
            return
        if u.path in ("/logo.png", "/favicon.png"):
            fp = BASE / u.path.lstrip("/")
            if not fp.exists():
                return self._send(404, "text/plain; charset=utf-8", b"no logo")
            return self._send(200, "image/png", fp.read_bytes())
        if u.path == "/api/screen":
            return self._json(api_screen(q.get("ev", ["EV1"])[0], q.get("pin", [""])[0]))
        if u.path == "/admin":
            return self._send(200, "text/html; charset=utf-8", (BASE / "admin.html").read_bytes())
        if u.path == "/api/admin/events":
            return self._json(api_admin_events(q.get("pin", [""])[0]))
        if u.path == "/api/admin/att":
            return self._json(api_admin_att(q.get("pin", [""])[0], q.get("ev", [""])[0]))
        if u.path == "/api/admin/export":
            pin = q.get("pin", [""])[0]
            ev = q.get("ev", [""])[0]
            if not admin_ok(pin):
                return self._send(403, "text/plain; charset=utf-8", b"bad pin")
            con = db()
            rows = con.execute("SELECT * FROM attendance WHERE activity_id=? ORDER BY ts_ms", (ev,)).fetchall()
            con.close()
            lines = ["เวลา,รหัส,ชื่อ,สาขา,กิจกรรม,device,ระยะ_m"]
            for r in rows:
                lines.append(",".join('"' + str(x).replace('"', '""') + '"' for x in
                                      [fmt(r["ts_ms"]), r["student_id"], r["name"], r["branch"], r["activity_name"], r["device"], r["distance_m"]]))
            body = ("\ufeff" + "\n".join(lines)).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/csv; charset=utf-8")
            self.send_header("Content-Disposition", f'attachment; filename="att_{ev}.csv"')
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            return self.wfile.write(body)
        if u.path == "/api/branches":
            con = db()
            brs = [r[0] for r in con.execute("SELECT DISTINCT branch FROM roster WHERE branch<>'' ORDER BY branch")]
            con.close()
            return self._json({"ok": True, "branches": brs})
        if u.path == "/api/time":
            return self._json({"serverTime": now_ms()})
        return self._send(404, "text/plain; charset=utf-8", b"not found")

    def do_POST(self):
        u = urllib.parse.urlparse(self.path)
        try:
            n = int(self.headers.get("Content-Length") or 0)
            p = json.loads(self.rfile.read(min(n, 65536)).decode("utf-8"))
        except Exception:  # noqa: BLE001
            return self._json({"ok": False, "error": "bad json"}, 400)
        try:
            if u.path == "/api/checkin":
                return self._json(api_checkin(p))
            if u.path == "/api/admin/event":
                return self._json(api_admin_save_event(p.get("pin", ""), p))
            if u.path == "/api/admin/evdel":
                return self._json(api_admin_evdel(p.get("pin", ""), p))
            if u.path == "/api/admin/setting":
                return self._json(api_admin_setting(p.get("pin", ""), p))
            if u.path == "/api/admin/evend":
                return self._json(api_admin_evend(p.get("pin", ""), p))
            if u.path == "/api/admin/sync":
                if not admin_ok(p.get("pin", "")):
                    return self._json({"ok": False, "error": "PIN แอดมินไม่ถูกต้อง"})
                out = kick_gsync(str(p.get("ev") or "EV1"), wait=True)
                try:
                    return self._json(json.loads(out))
                except Exception:  # noqa: BLE001
                    return self._json({"ok": False, "error": out})
        except Exception as e:  # noqa: BLE001
            return self._json({"ok": False, "error": f"server error: {e}"}, 500)
        return self._send(404, "text/plain; charset=utf-8", b"not found")


class Server(ThreadingHTTPServer):
    request_queue_size = 512
    daemon_threads = True
    allow_reuse_address = True


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8801
    init_db()
    srv = Server(("127.0.0.1", port), Handler)
    print(f"checkin server on 127.0.0.1:{port} db={DB}", flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()
