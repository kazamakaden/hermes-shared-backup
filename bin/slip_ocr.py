#!/usr/bin/env python3
"""slip_ocr.py — OCR สลิป/ใบเสร็จใน /root/sync/document/Slips -> money.db -> Discord
usage: slip_ocr.py [--dry]"""
import os, sys
sys.path[:] = [p for p in sys.path if os.path.realpath(p or ".") != os.path.dirname(os.path.realpath(__file__))]
import base64, hashlib, json, os, pathlib, re, sqlite3, subprocess, sys, time
from datetime import datetime, timezone, timedelta

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
SLIPS = pathlib.Path("/root/sync/document/Slips")
DB = SH / "growth" / "money.db"
SEENF = SH / "growth" / "slips_seen.json"
ENVF = pathlib.Path("/root/.hermes/.env")
TZ = timezone(timedelta(hours=7))
CH_OUT, CH_IN, CH_SUM = "1570363223134183505", "1570363192813821992", "1570362780207554590"
MODEL = os.environ.get("GEMINI_VISION_MODEL", "gemini-helium")
PROMPT = ("อ่านภาพสลิป/ใบเสร็จนี้ ตอบเป็น JSON เท่านั้น ห้ามมีข้อความอื่น: "
          '{"amount": number|null, "date": "YYYY-MM-DD"|null, "merchant": string|null, "direction": "in"|"out"|null}')


def env(k, d=""):
    v = os.environ.get(k, "")
    try:
        for l in ENVF.read_text(errors="replace").splitlines():
            if l.startswith(k + "="): v = l.split("=", 1)[1].strip().strip('"').strip("'")
    except OSError: pass
    return v or d


def cost(model, u, secs, status="ok"):
    try:
        subprocess.run(["python3", str(SH / "bin" / "cost_log.py"), "log", "--script", "slip_ocr.py", "--provider", "gemini",
                        "--model", model, "--in", str((u or {}).get("promptTokenCount", 0)),
                        "--out", str((u or {}).get("candidatesTokenCount", 0)),
                        "--ms", str(int(secs * 1000)), "--status", status], capture_output=True, timeout=10)
    except Exception:
        pass


def vision(prompt, p):
    b64 = base64.b64encode(p.read_bytes()).decode()
    mime = "image/png" if p.suffix.lower() == ".png" else "image/jpeg"
    body = {"contents": [{"parts": [{"text": prompt}, {"inline_data": {"mime_type": mime, "data": b64}}]}]}
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
    t0 = time.time()
    if subprocess.run(["python3", str(SH / "bin" / "cb.py"), "check", "gemini"], capture_output=True).returncode == 2:
        return "ERR cb: gemini อยู่ cooldown"
    for attempt in (1, 2, 3, 4):
        r = subprocess.run(["curl", "-sS", "--max-time", "150", "-H", "x-goog-api-key: " + env("GEMINI_API_KEY"),
                            "-H", "Content-Type: application/json", "-d", json.dumps(body), url],
                           capture_output=True, text=True)
        try:
            d = json.loads(r.stdout)
            if d.get("error", {}).get("code") in (429, 500, 503) and attempt < 4:
                time.sleep(8 * attempt); continue
            cost(MODEL, d.get("usageMetadata", {}), time.time() - t0,
                 "err" if d.get("error") else "ok")
            if d.get("error"):
                subprocess.run(["python3", str(SH / "bin" / "cb.py"), "fail", "gemini", str(d["error"].get("code", "err"))], capture_output=True)
                return "ERR " + str(d["error"].get("message", ""))[:200]
            subprocess.run(["python3", str(SH / "bin" / "cb.py"), "ok", "gemini"], capture_output=True)
            return "".join(x.get("text", "") for x in d["candidates"][0]["content"]["parts"]).strip()
        except Exception:
            time.sleep(5 * attempt)
    subprocess.run(["python3", str(SH / "bin" / "cb.py"), "fail", "gemini", "err"], capture_output=True)
    return "ERR " + (r.stdout or r.stderr)[:200]


def post(ch, msg):
    try:
        import requests
        r = requests.post(f"https://discord.com/api/v10/channels/{ch}/messages",
                          headers={"Authorization": "Bot " + env("DISCORD_BOT_TOKEN")},
                          json={"content": msg[:1900], "allowed_mentions": {"parse": []}}, timeout=15)
        return r.status_code
    except Exception as e:
        print("post fail:", type(e).__name__, e); return 0


def main():
    dry = "--dry" in sys.argv
    SLIPS.mkdir(parents=True, exist_ok=True)
    seen = json.loads(SEENF.read_text()) if SEENF.exists() else {}
    files = [p for p in SLIPS.iterdir() if p.is_file() and p.suffix.lower() in (".jpg", ".jpeg", ".png")
             and p.name not in seen]
    if not files:
        print("silent: no new slip"); return 0
    for p in files:
        txt = vision(PROMPT, p)
        m = re.search(r"\{.*\}", txt, re.S)
        rec = None
        try: rec = json.loads(m.group(0)) if m else None
        except Exception: rec = None
        print(p.name, "->", (txt[:160]).replace("\n", " "))
        if txt.startswith("ERR"):
            print("  (error — จะลองใหม่รอบหน้า)"); continue
        if not rec or not rec.get("amount"):
            seen[p.name] = {"hash": hashlib.md5(p.read_bytes()).hexdigest(), "ts": int(time.time()), "status": "no_amount"}
        else:
            amt = float(rec["amount"]); d = rec.get("direction") or "out"
            if d not in ("in", "out"): d = "out"
            ts = int(time.time())
            if rec.get("date"):
                try: ts = int(datetime.strptime(rec["date"], "%Y-%m-%d").replace(hour=12, tzinfo=TZ).timestamp())
                except Exception: pass
            note = (rec.get("merchant") or "")[:40] + " | slip:" + p.name
            low_conf = not rec.get("merchant") or not rec.get("date")
            if low_conf: note = "[NEED_CHECK] " + note
            if dry:
                print("  DRY would insert:", amt, d, note); continue
            c = sqlite3.connect(DB)
            c.execute("CREATE TABLE IF NOT EXISTS txns(id INTEGER PRIMARY KEY, msg_id TEXT UNIQUE, ts INTEGER, amount REAL, direction TEXT, ref TEXT, note TEXT)")
            mid = "slip:" + hashlib.md5(p.read_bytes()).hexdigest()[:16]
            dup = c.execute("SELECT id FROM txns WHERE direction=? AND abs(amount-?)<0.01 AND abs(ts-?)<=900", (d, amt, ts)).fetchone()
            if dup:
                c.execute("UPDATE txns SET note = note || ' | slip:' || ? WHERE id=? AND note NOT LIKE '%| slip:%'", (p.name, dup[0]))
            else:
                c.execute("INSERT OR IGNORE INTO txns(msg_id,ts,amount,direction,ref,note) VALUES(?,?,?,?,?,?)", (mid, ts, amt, d, "slip", note[:60]))
            c.commit(); c.close()
            seen[p.name] = {"hash": mid, "ts": int(time.time()), "status": "dup" if dup else "ok"}
            if not dup:
                when = datetime.now(TZ).strftime("%d/%m %H:%M")
                if d == "out":
                    post(CH_OUT, f"🧾 **จ่าย (สลิป)** {amt:,.2f} บาท\n→ {rec.get('merchant') or '-'}\n🕒 {when}")
                else:
                    post(CH_IN, f"🧾 **รับเงิน (สลิป)** {amt:,.2f} บาท\n← {rec.get('merchant') or '-'}\n🕒 {when}")
                c = sqlite3.connect(DB)
                tot = c.execute("SELECT coalesce(sum(amount),0) FROM txns WHERE direction=? AND ts>=?",
                                (d, int(datetime.now(TZ).replace(hour=0, minute=0, second=0, microsecond=0).timestamp()))).fetchone()[0]
                c.close()
                post(CH_SUM, f"📊 **สรุป** {'ออก' if d=='out' else 'เข้า'} {amt:,.2f} (สลิป) · วันนี้ {'ออก' if d=='out' else 'เข้า'} {tot:,.2f}")
                if low_conf:
                    post(CH_SUM, f"❓ **ตรวจสอบ** สลิป {p.name}: อ่านได้ {amt:,.2f} ({d}) แต่ข้อมูลไม่ครบ (merchant/วันที่) — ช่วยยืนยัน")
    SEENF.write_text(json.dumps(seen, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
