#!/usr/bin/env python3
"""voice_action.py — ข้อความ/เสียง -> action: เงินออก/เข้า · เตือนความจำ · บันทึกไอเดีย
usage: voice_action.py <audio-file> | voice_action.py --text "ข้อความ" """
import os, sys
sys.path[:] = [p for p in sys.path if os.path.realpath(p or ".") != os.path.dirname(os.path.realpath(__file__))]
import hashlib, json, os, pathlib, re, sqlite3, subprocess, sys, time
from datetime import datetime, timezone, timedelta

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
G = str(SH / "bin" / "g.sh")
DB = SH / "growth" / "money.db"
NOTES = pathlib.Path("/root/sync/document/notes.md")
ENVF = pathlib.Path("/root/.hermes/.env")
TZ = timezone(timedelta(hours=7))
CH_OUT, CH_IN, CH_SUM = "1570363223134183505", "1570363192813821992", "1570362780207554590"


def env(k, d=""):
    v = os.environ.get(k, "")
    try:
        for l in ENVF.read_text(errors="replace").splitlines():
            if l.startswith(k + "="): v = l.split("=", 1)[1].strip().strip('"').strip("'")
    except OSError: pass
    return v or d


def gemini_audio(path):
    """ถอด صوتด้วย Gemini (fallback เมื่อ Groq 401) — ส่งไฟล์เสียงเป็น inline_data"""
    import base64
    p = pathlib.Path(path)
    suf = p.suffix.lower()
    mime = {"mp3": "audio/mpeg", "wav": "audio/wav", "ogg": "audio/ogg", "oga": "audio/ogg",
            "opus": "audio/ogg", "m4a": "audio/mp4", "mp4": "audio/mp4", "aac": "audio/aac",
            "flac": "audio/flac"}.get(suf.lstrip("."), "audio/ogg")
    body = {"contents": [{"parts": [
        {"text": "ถอดเสียงนี้เป็นข้อความภาษาไทย ตอบเฉพาะข้อความที่ได้ยิน ห้ามอธิบายเพิ่ม"},
        {"inline_data": {"mime_type": mime, "data": base64.b64encode(p.read_bytes()).decode()}}]}]}
    url = "https://generativelanguage.googleapis.com/v1beta/models/" + os.environ.get("GEMINI_AUDIO_MODEL", "gemini-helium") + ":generateContent"
    t0 = time.time()
    if subprocess.run(["python3", str(SH / "bin" / "cb.py"), "check", "gemini"], capture_output=True).returncode == 2:
        print("gemini cooldown (cb)", file=sys.stderr); return ""
    for attempt in (1, 2, 3):
        r = subprocess.run(["curl", "-sS", "--max-time", "150", "-H", "x-goog-api-key: " + env("GEMINI_API_KEY"),
                            "-H", "Content-Type: application/json", "-d", json.dumps(body), url],
                           capture_output=True, text=True)
        try:
            d = json.loads(r.stdout)
            if d.get("error", {}).get("code") in (429, 500, 503) and attempt < 3:
                time.sleep(8 * attempt); continue
            try:
                u = d.get("usageMetadata", {})
                subprocess.run(["python3", str(SH / "bin" / "cost_log.py"), "log", "--script", "voice_action.py",
                                "--provider", "gemini", "--model", os.environ.get("GEMINI_AUDIO_MODEL", "gemini-helium"),
                                "--in", str(u.get("promptTokenCount", 0)), "--out", str(u.get("candidatesTokenCount", 0)),
                                "--ms", str(int((time.time() - t0) * 1000)), "--status", "ok"], capture_output=True, timeout=10)
            except Exception:
                pass
            if d.get("error"):
                subprocess.run(["python3", str(SH / "bin" / "cb.py"), "fail", "gemini", str(d["error"].get("code", "err"))], capture_output=True)
                return ""
            subprocess.run(["python3", str(SH / "bin" / "cb.py"), "ok", "gemini"], capture_output=True)
            return "".join(x.get("text", "") for x in d["candidates"][0]["content"]["parts"]).strip()
        except Exception:
            time.sleep(5 * attempt)
    subprocess.run(["python3", str(SH / "bin" / "cb.py"), "fail", "gemini", "err"], capture_output=True)
    return ""


def transcribe(path):
    p = subprocess.run(["curl", "-sS", "--max-time", "120", "https://api.groq.com/openai/v1/audio/transcriptions",
                        "-H", "Authorization: Bearer " + env("GROQ_API_KEY"), "-F", "file=@" + str(path),
                        "-F", "model=whisper-large-v3-turbo", "-F", "language=th"], capture_output=True, text=True)
    try:
        t = json.loads(p.stdout).get("text", "").strip()
        if t: return t
    except Exception:
        pass
    t = gemini_audio(path)
    if t: print("(transcribed by gemini fallback)", file=sys.stderr)
    return t


def post(ch, msg):
    try:
        import requests
        requests.post(f"https://discord.com/api/v10/channels/{ch}/messages",
                      headers={"Authorization": "Bot " + env("DISCORD_BOT_TOKEN")},
                      json={"content": msg[:1900], "allowed_mentions": {"parse": []}}, timeout=15)
    except Exception as e:
        print("post fail:", type(e).__name__, e)


def main():
    a = sys.argv[1:]
    if not a: print(__doc__ or "usage"); return 1
    text = " ".join(a[a.index("--text") + 1:]) if "--text" in a else transcribe(a[0])
    print("heard:", text)
    if not text: print("no text"); return 1
    now = datetime.now(TZ)
    mnum = re.search(r"([0-9][0-9,]*(?:\.\d+)?)\s*(?:บาท|baht|฿)", text, re.I) or re.search(r"฿\s*([0-9][0-9,]*(?:\.\d+)?)", text)
    if mnum:
        amt = float(mnum.group(1).replace(",", ""))
        d = "in" if re.search(r"ได้|รับ|เงินเข้า|received|got", text, re.I) else "out"
        ts = int(now.timestamp()); mid = "voice:" + hashlib.md5(text.encode()).hexdigest()[:16]
        c = sqlite3.connect(DB)
        c.execute("CREATE TABLE IF NOT EXISTS txns(id INTEGER PRIMARY KEY, msg_id TEXT UNIQUE, ts INTEGER, amount REAL, direction TEXT, ref TEXT, note TEXT)")
        dup = c.execute("SELECT 1 FROM txns WHERE direction=? AND abs(amount-?)<0.01 AND abs(ts-?)<=1800", (d, amt, ts)).fetchone()
        if not dup:
            c.execute("INSERT OR IGNORE INTO txns(msg_id,ts,amount,direction,ref,note) VALUES(?,?,?,?,?,?)", (mid, ts, amt, d, "voice", text[:60]))
        c.commit(); c.close()
        if dup: print("dup", amt, d); return 0
        if d == "out": post(CH_OUT, f"🗣️ **จ่าย (เสียง)** {amt:,.2f} บาท\n→ {text[:80]}\n🕒 {now.strftime('%d/%m %H:%M')}")
        else: post(CH_IN, f"🗣️ **รับเงิน (เสียง)** {amt:,.2f} บาท\n← {text[:80]}\n🕒 {now.strftime('%d/%m %H:%M')}")
        post(CH_SUM, f"📊 **สรุป** {'ออก' if d=='out' else 'เข้า'} {amt:,.2f} (จากเสียง)")
        print("money:", d, amt); return 0
    if re.search(r"เตือน| remind|อย่าลืม", text, re.I):
        start = (now + timedelta(hours=1)).replace(minute=0, second=0, microsecond=0)
        end = start + timedelta(minutes=30)
        r = subprocess.run(["bash", G, "calendar", "create", "--summary", text[:120], "--start", start.isoformat(),
                            "--end", end.isoformat(), "--description", "จาก voice_action.py"], capture_output=True, text=True, timeout=60)
        print("reminder:", start.strftime("%d/%m %H:%M"), r.returncode)
        return 0
    mtr = re.search(r"(?:ทดลองใช้|trial)\s+(.+?)\s+(\d+)\s*(?:วัน|days?)", text, re.I)
    if mtr:
        r = subprocess.run(["python3", str(SH / "bin" / "life_vault.py"), "trial", mtr.group(1).strip(), mtr.group(2)], capture_output=True, text=True)
        print("trial:", r.stdout.strip()); return 0
    mcr = re.search(r"(?:ติดตาม|follow[\s-]?up)\s+(.+?)\s+(\d{4}-\d{2}-\d{2})", text, re.I)
    if mcr:
        r = subprocess.run(["python3", str(SH / "bin" / "crm_lite.py"), "add", mcr.group(1).strip(), "--note", text[:120], "--followup", mcr.group(2)], capture_output=True, text=True)
        print("crm:", r.stdout.strip()); return 0
    NOTES.parent.mkdir(parents=True, exist_ok=True)
    with open(NOTES, "a", encoding="utf-8") as f:
        f.write(f"- [{now.strftime('%d/%m %H:%M')}] {text}\n")
    print("note appended:", NOTES); return 0


if __name__ == "__main__":
    sys.exit(main())
