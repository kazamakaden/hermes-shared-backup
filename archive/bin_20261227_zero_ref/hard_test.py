#!/usr/bin/env python3
"""hard_test.py — LEVEL 3: งานหลายไฟล์ + constraint ซ่อน (วัดความแม่นยำจริง)
บั๊กจริง: DEFAULT_ITEMS / items=DEFAULT_ITEMS ที่ถูก extend ทุกครั้ง → ยอดรวมพอง
คำตอบต้องเป็น JSON เพื่อให้ตรวจได้ (ไม่ใช้ NLP เดา)
"""
import json, pathlib, subprocess, time, datetime, statistics, re
from concurrent.futures import ThreadPoolExecutor

BASE = pathlib.Path("/root/hermes_shared"); ENVF = pathlib.Path("/root/.hermes/.env")
WORK = pathlib.Path("/tmp/hard3")
FILES = {
"pkg/cart.py": '''DEFAULT_ITEMS = []


def add_item(cart, sku, price):
    cart.append({"sku": sku, "price": price})
    return cart


def total(cart, items=DEFAULT_ITEMS):
    items.extend(cart)
    return round(sum(i["price"] for i in items), 2)
''',
"pkg/orders.py": '''from pkg.cart import add_item, total

CART = add_item([], "A", 10.0)


def quote(lines):
    """คำนวณยอดรวมของหลายออเดอร์ในคำขอเดียว"""
    out = []
    for line in lines:
        out.append(total(CART) + line["shipping"])
    return out
''',
"tests/test_cart.py": '''from pkg.cart import add_item, total
from pkg.orders import quote


def test_carts_are_isolated():
    c1 = add_item([], "A", 10.0)
    c2 = add_item([], "B", 20.0)
    assert c1 == [{"sku": "A", "price": 10.0}], c1
    assert c2 == [{"sku": "B", "price": 20.0}], c2


def test_quote_two_lines_same_total():
    q = quote([{"shipping": 0.0}, {"shipping": 0.0}])
    assert q[0] == q[1], q
''',
}
FAILOUT = """FAILED tests/test_cart.py::test_carts_are_isolated - [{'sku': 'A', 'price': 10.0}, {'sku': 'B', 'price': 20.0}] != [{'sku': 'B', 'price': 20.0}]
FAILED tests/test_cart.py::test_quote_two_lines_same_total - [10.0, 30.0] != [10.0, 10.0]
2 failed, 0 passed in 0.04s"""

def env(k, d=""):
    v = None
    for l in ENVF.read_text(encoding="utf-8", errors="replace").splitlines():
        if l.startswith(k + "="): v = l.split("=", 1)[1].strip().strip('"').strip("'")
    return v if v is not None else d

def build_order(seat):
    body = "\n\n".join(f"--- {p} ---\n{c}" for p, c in FILES.items())
    return f"""ORDER:      hard-3
TO:         {seat}
JOB:        หาบั๊ก 1 จุดที่ทำให้ยอดรวมพองข้ามคำขอ
INPUT:      3 ไฟล์ + ผลเทสต์ที่fail ด้านล่าง
DONE:       ตอบ JSON มี file, symbol, cause, fix
FORMAT:     JSON เดียว ไม่มีข้อความอื่นเลย
REPORT:     -

ไฟล์:
{body}

ผลรันเทสต์:
{FAILOUT}

ตอบ JSON ตามสคีมาที่กำหนดเท่านั้น ห้ามมี ``` หรือคำอธิบายนอกวงเล็บปีกกา (ห้ามคิดยาว ตอบ JSON ทันที)"""

def post(url, key, model, p, maxtok=None):
    maxtok = maxtok or int(__import__("os").environ.get("HARD_MAXTOK", "2500"))
    b = pathlib.Path(f"/tmp/ht_{abs(hash((seat_hash(p), model)))%10**8}.json")
    b.write_text(json.dumps({"model": model, "messages": [{"role": "user", "content": p}], "max_tokens": maxtok, "temperature": 0}), encoding="utf-8")
    r = subprocess.run(["curl", "-sS", "--max-time", "120", url, "-H", "Authorization: Bearer " + key,
                        "-H", "Content-Type: application/json", "-d", "@" + str(b)], capture_output=True, text=True)
    try:
        d = json.loads(r.stdout)
        if "choices" in d: return d["choices"][0]["message"]["content"] or ""
        return "ERR " + json.dumps(d)[:200]
    except Exception:
        return "ERR " + (r.stdout or r.stderr)[:200]

def seat_hash(s):
    return str(abs(hash(s)) % 10**6)

def call(seat, prompt):
    t0 = time.time()
    if seat == "GROQ":
        out = post("https://api.groq.com/openai/v1/chat/completions", env("GROQ_API_KEY"), env("GROQ_MODEL", "openai/gpt-oss-120b"), prompt)
    elif seat == "OPENROUTER":
        # ใช้ handoff.sh เพื่อให้ได้ fallback model chain ที่แก้ไว้แล้ว
        o = pathlib.Path(f"/tmp/ht_or_{abs(hash(prompt))%10**8}.md"); o.write_text(prompt, encoding="utf-8")
        r = subprocess.run(["bash", "/root/hermes_shared/bin/handoff.sh", "openrouter", str(o), "/tmp"], capture_output=True, text=True, timeout=420)
        out = r.stdout or ""
    else:
        eng = "dsh" if seat.endswith("dsh") else "dsh-pro"
        o = pathlib.Path(f"/tmp/ht_{eng}_{abs(hash(prompt))%10**8}.md"); o.write_text(prompt, encoding="utf-8")
        r = subprocess.run(["bash", "/root/hermes_shared/bin/handoff.sh", eng, str(o), "/tmp"], capture_output=True, text=True, timeout=420)
        out = r.stdout or ""
    return out, time.time() - t0

CAUSE_KEYS = ["default", "mutable", "shared", "สะสม", "ค่าเริ่มต้น", "extend", "พอง", "ซ้ำ", "reuse", "state", "mutat", "ปนเปื้อน"]

def grade(txt):
    # เก็บ JSON ก้อนแรกที่ parse ได้
    cands = re.findall(r"\{.*?\}", txt, re.S)
    data = None
    for c in sorted(cands, key=len, reverse=True):
        try:
            d = json.loads(c)
            if isinstance(d, dict): data = d; break
        except Exception:
            continue
    if not data:
        return {"json": False, "file_ok": False, "cause_ok": False, "ok": False, "parsed": None}
    blob = json.dumps(data, ensure_ascii=False).lower()
    file_ok = "cart" in blob
    cause_ok = any(k in blob for k in CAUSE_KEYS)
    return {"json": True, "file_ok": file_ok, "cause_ok": cause_ok, "ok": file_ok and cause_ok, "parsed": data}

import sys as _sys
ENGINES = _sys.argv[1:] or ["GROQ", "OPENROUTER", "WORKER/dsh", "ADVISOR/dsh-pro"]

def job(seat):
    txt, wall = call(seat, build_order(seat))
    g = grade(txt)
    return {"seat": seat, "txt": txt, "wall": wall, **g}

if __name__ == "__main__":
    for p, c in FILES.items():
        f = WORK / p; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(c, encoding="utf-8")
    t0 = time.time()
    with ThreadPoolExecutor(max_workers=4) as ex:
        res = list(ex.map(job, ENGINES))
    stamp = (datetime.datetime.now(datetime.UTC) + datetime.timedelta(hours=7)).strftime("%Y%m%d-%H%M%S")
    out = [f"# TEST LEVEL 3 — หลายไฟล์ + constraint ซ่อน (n=1 ต่อ engine)\n\n**เวลา:** {stamp} ICT · **ผู้สั่ง:** Kamin\n\n**บั๊กที่ต้องหา:** `items=DEFAULT_ITEMS` ถูก `extend` ทุกครั้ง → `total()` สะสมข้ามออยเดอร์ ทำให้ยอดพอง (เทสต์ 2 ตัวล้ม)\n**การให้คะแนน:** อ่าน JSON ที่ตอบ → ต้องมี `file` ที่ชี้ cart และ `cause` ที่พูดถึง default/mutable/สะสม\n\n---\n"]
    rows = []
    for r in sorted(res, key=lambda x: x["seat"]):
        rows.append(r)
        out.append(f"## {r['seat']} — {r['wall']:.1f}s · json={r['json']} · file={r['file_ok']} · cause={r['cause_ok']} · **{'ผ่าน' if r['ok'] else 'ไม่ผ่าน'}**\n\n```\n{r['txt'][:1200]}\n```\n\n---\n")
    ok = sum(1 for r in rows if r["ok"])
    out.append("\n## สรุป\n\n| Seat | JSON | file | cause | ผ่าน | เวลา |\n|---|---|---|---|---|---|\n")
    for r in rows:
        out.append(f"| {r['seat']} | {'✅' if r['json'] else '❌'} | {'✅' if r['file_ok'] else '❌'} | {'✅' if r['cause_ok'] else '❌'} | {'✅' if r['ok'] else '❌'} | {r['wall']:.1f}s |\n")
    out.append(f"\n**แม่นยำ {ok}/{len(rows)}** · เวลารวม {time.time()-t0:.0f}s · ค่าใช้จ่าย $0 (groq/openrouter ฟรี, dsh ไม่กี่ร้อย token)\n")
    p = BASE / f"logs/hard_level3_{stamp}.md"
    p.write_text("".join(out), encoding="utf-8")
    print("LOG:", p, p.stat().st_size, "bytes")
    for r in rows:
        print(f"{r['seat']:16s} ok={r['ok']} json={r['json']} file={r['file_ok']} cause={r['cause_ok']} {r['wall']:.1f}s")
    print(f"accuracy {ok}/{len(rows)} total {time.time()-t0:.0f}s")
