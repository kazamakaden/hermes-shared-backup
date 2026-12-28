#!/usr/bin/env python3
"""slide_study.py — เปลี่ยนสไลด์/PDF/docx/ข้อความเรียน → cheat sheet ไทย + การ์ดคำถามลง study.db
usage: slide_study.py <file.pdf|.docx|.txt|.md> [--cards N]"""
import html, json, os, pathlib, re, sqlite3, subprocess, sys, time, zipfile
sys.path[:] = [p for p in sys.path if os.path.realpath(p or ".") != os.path.dirname(os.path.realpath(__file__))]

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
DB = SH / "growth" / "study.db"
OUT = SH / "out" / "study"


def read_any(p):
    sfx = p.suffix.lower()
    if sfx == ".pdf":
        from pypdf import PdfReader
        r = PdfReader(str(p))
        return "\n".join((pg.extract_text() or "") for pg in r.pages[:40])
    if sfx == ".docx":
        z = zipfile.ZipFile(p)
        s = z.read("word/document.xml").decode("utf-8", "replace")
        return html.unescape(re.sub(r"<[^>]+>", " ", s))
    return p.read_text(encoding="utf-8", errors="replace")


def call_llm(prompt):
    """gemini ก่อน (จำกัด 45 วิ) → ถ้าไม่ตอบ/503 ใช้ groq แทน"""
    r = subprocess.run([sys.executable, str(SH / "bin" / "gemini.py"), "text", prompt],
                       capture_output=True, text=True, timeout=50)
    out = (r.stdout or "").strip()
    if len(out) >= 40:
        return out
    key = ""
    try:
        for l in pathlib.Path("/root/.hermes/.env").read_text(errors="replace").splitlines():
            if l.startswith("GROQ_API_KEY="): key = l.split("=", 1)[1].strip().strip('"').strip("'")
    except OSError:
        pass
    if not key:
        return ""
    import requests
    for model in ("llama-3.3-70b-versatile", "openai/gpt-oss-120b"):
        try:
            resp = requests.post("https://api.groq.com/openai/v1/chat/completions",
                                 headers={"Authorization": "Bearer " + key},
                                 json={"model": model, "messages": [{"role": "user", "content": prompt}], "temperature": 0.2},
                                 timeout=60)
            if resp.status_code == 200:
                return resp.json()["choices"][0]["message"]["content"].strip()
        except Exception:
            continue
    return ""


def main():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    if not a:
        print(__doc__); return 0
    p = pathlib.Path(a[0]); ncards = 8
    if "--cards" in sys.argv: ncards = int(sys.argv[sys.argv.index("--cards") + 1])
    if not p.is_file():
        print("ไม่พบไฟล์:", p); return 1
    txt = read_any(p)[:6000]
    if len(txt.strip()) < 50:
        print("อ่านข้อความจากไฟล์ได้น้อยเกินไป (สแกนภาพ?) — ส่งเป็นรูปให้ gemini image แทน"); return 1
    prompt = ("จากเนื้อหาวิชาต่อไปนี้ ทำ 2 อย่างเป็นภาษาไทย:\n"
              f"1) สรุป 1 หน้า หัวข้อย่อยสั้น กระชับ เพื่อใช้ท่องก่อนสอบ\n"
              f"2) การ์ดคำถาม-ตอบ {ncards} ข้อ แต่ละข้อ formato:\nQ: ...\nA: ...\n\n"
              "เนื้อหา:\n" + txt)
    out = call_llm(prompt)
    if len(out) < 40:
        print("LLM ไม่ตอบทั้ง gemini และ groq"); return 1
    OUT.mkdir(parents=True, exist_ok=True)
    stem = re.sub(r"[^\w\-ก-๙]", "_", p.stem)[:40]
    f = OUT / f"{stem}_cheatsheet.md"
    f.write_text(out, encoding="utf-8")
    pairs = re.findall(r"Q\d*[:.]\s*(.+?)\s*\n+\s*A\d*[:.]\s*(.+?)(?=(?:\n+\s*Q\d*[:.])|\Z)", out.replace("**", ""), re.S | re.I)
    c = sqlite3.connect(DB)
    c.execute("CREATE TABLE IF NOT EXISTS cards(id INTEGER PRIMARY KEY, topic TEXT, q TEXT, a TEXT, created INTEGER, due_ts INTEGER, step INTEGER DEFAULT 0, reps INTEGER DEFAULT 0)")
    now = int(time.time())
    n = 0
    for q, ans in pairs[:ncards]:
        q, ans = q.strip()[:300], ans.strip()[:500]
        if q and ans:
            c.execute("INSERT INTO cards(topic,q,a,created,due_ts) VALUES(?,?,?,?,?)", (stem, q, ans, now, now)); n += 1
    c.commit()
    print(f"cheatsheet: {f}\ncards: {n} · ทั้งหมด {c.execute('SELECT count(*) FROM cards').fetchone()[0]} การ์ด")
    return 0


if __name__ == "__main__":
    sys.exit(main())
