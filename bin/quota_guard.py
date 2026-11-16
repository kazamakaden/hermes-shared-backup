#!/usr/bin/env python3
"""quota_guard.py v2 — คุมโควตารายวัน: เตือนที่ 70% · ตัดที่ 80% · คืนอัตโนมัติเมื่อขึ้นวันใหม่ (ICT)
usage:
  python3 bin/quota_guard.py check <engine>        # exit 0 = ใช้ได้, 3 = ห้ามใช้ (ถึง 80%)
  python3 bin/quota_guard.py add <engine> [usd]    # บันทึกการเรียกจริง 1 ครั้ง (+ ต้นทุนถ้ามี)
  python3 bin/quota_guard.py status                # ตาราง % + สถานะ + สิ่งที่ทำต่อ
  python3 bin/quota_guard.py skipfile              # เขียนรายชื่อ engine ที่ถูกตัด ลง growth/quota/skip.txt
ลิมิต: GEMINI_DAILY_LIMIT=20 · GROQ_DAILY_LIMIT=300 · DEEPSEEK_DAILY_USD=0.50 · BLOCK_AT=0.8 · WARN_AT=0.7
เก็บที่ growth/quota/<YYYY-MM-DD>.json (รีเซ็ตเองเมื่อขึ้นวันใหม่)
"""
import json, os, pathlib, re, sys, datetime

DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")

def _base():
    """เลือกโฟลเดอร์โควตาให้ทั้ง host และ sandbox ชี้ไฟล์เดียวกัน
    - บน host: /root/hermes_shared/growth/quota คือของจริง (host มี /shared เป็นโฟลเดอร์อื่น ห้ามใช้)
    - ใน sandbox: /shared คือ bind mount ของ /root/hermes_shared (ส่วน /root/hermes_shared ใน container เป็นสำเนาเก่า)
    """
    in_container = pathlib.Path("/.dockerenv").exists()  # ห้ามใช้ /workspace: host ก็มีโฟลเดอร์นี้
    if in_container and pathlib.Path("/shared").is_dir():
        return pathlib.Path("/shared/growth/quota")
    live = pathlib.Path("/root/hermes_shared/growth/quota")
    return live if live.parent.is_dir() else pathlib.Path("/shared/growth/quota")


BASE = _base()
QUOTA_ROOT = BASE.parent  # ให้ patch ฝั่ง host อ่านไฟล์เดียวกัน
LIMIT = {
    "gemini": int(os.environ.get("GEMINI_DAILY_LIMIT", "20")),
    "groq": int(os.environ.get("GROQ_DAILY_LIMIT", "300")),
    "deepseek": int(os.environ.get("DEEPSEEK_DAILY_LIMIT", "500")),
    # engine ที่สมัครใหม่: ยังไม่ขึ้น chain จนกว่าจะชนะ matrix — แต่คุมเพดานไว้ล่วงหน้าแล้ว
    "novita": int(os.environ.get("NOVITA_DAILY_LIMIT", "100")),
    "samba": int(os.environ.get("SAMBANOVA_DAILY_LIMIT", "200")),
    "cer": int(os.environ.get("CEREBRAS_DAILY_LIMIT", "100")),
    "cf": int(os.environ.get("CF_DAILY_LIMIT", "200")),
    "dsh-pro": 10 ** 9, "dsh": 10 ** 9,
}
USD_LIMIT = {
    "deepseek": float(os.environ.get("DEEPSEEK_DAILY_USD", "0.50")),
    "novita": float(os.environ.get("NOVITA_DAILY_USD", "0.02")),
    "samba": float(os.environ.get("SAMBANOVA_DAILY_USD", "0.10")),   # HEAD CODING: งานโค้ดใหญ่ ~$0.001-0.008/งาน
}
BLOCK_AT = float(os.environ.get("BLOCK_AT", "0.8"))
WARN_AT = float(os.environ.get("WARN_AT", "0.7"))


def day():
    return (datetime.datetime.now(datetime.UTC) + datetime.timedelta(hours=7)).strftime("%Y-%m-%d")


def path():
    BASE.mkdir(parents=True, exist_ok=True)
    return BASE / f"{day()}.json"


def load():
    p = path()
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def save(d):
    path().write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")


def used(d, eng):
    e = d.get(eng, 0)
    return e if isinstance(e, (int, float)) else 0


def usd(d, eng):
    return d.get(f"{eng}_usd", 0) or 0


def dead_active():
    """คืน (engine ที่ยังตายจริง, บรรทัดที่หมดอายุ) จาก growth/quota/dead.txt
    รูปแบบบรรทัด: <engine>|<YYYY-MM-DD หรือ PERMANENT> <เหตุผล>
    กติกา: มีวันที่ที่ไม่ใช่วันนี้ = หมดอายุ (โควตารายวันคืนสถานะเอง) · ไม่มีวันที่ = ตายถาวรจนสั่งแก้
    """
    dead_f = BASE / "dead.txt"
    if not dead_f.is_file():
        return set(), []
    live, stale = set(), []
    for ln in dead_f.read_text(encoding="utf-8").splitlines():
        ln = ln.strip()
        if not ln or "|" not in ln:
            continue
        eng, rest = ln.split("|", 1)
        m = DATE_RE.search(rest)
        if m and m.group(0) != day():
            stale.append(ln)
            continue
        live.add(eng.strip())
    return live, stale


def pct(eng, d):
    if eng in USD_LIMIT:
        return (usd(d, eng) / USD_LIMIT[eng]) if USD_LIMIT[eng] else 0
    lim = LIMIT.get(eng, 10 ** 9)
    return used(d, eng) / lim if lim else 0


def state(eng, d):
    p = pct(eng, d)
    if p >= BLOCK_AT:
        return "STOP", p
    if p >= WARN_AT:
        return "WARN", p
    return "USE", p


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    cmd = sys.argv[1]
    eng = sys.argv[2] if len(sys.argv) > 2 else None
    d = load()

    if cmd == "check":
        s, p = state(eng, d)
        lim = USD_LIMIT.get(eng)
        detail = f"${usd(d, eng):.4f}/${lim}" if lim else f"{used(d, eng)}/{LIMIT.get(eng, '∞')}"
        print(f"{eng}: {s} ({p*100:.0f}% · {detail})")
        return 0 if s != "STOP" else 3

    if cmd == "add":
        d[eng] = used(d, eng) + 1
        if len(sys.argv) > 3:
            try:
                d[f"{eng}_usd"] = round(usd(d, eng) + float(sys.argv[3]), 6)
            except ValueError:
                pass
        save(d)
        s, p = state(eng, d)
        print(f"{eng}: {used(d, eng)} ครั้ง ({p*100:.0f}%) → {s}")
        return 0 if s != "STOP" else 3

    if cmd == "dead":
        # dead <engine> <เหตุผล> [--permanent] : บันทึกว่า engine ตายวันนี้ (หมดอายุเองเที่ยงคืน ICT)
        reason = " ".join(sys.argv[3:]).strip() or "-"
        tag = "PERMANENT" if "--permanent" in reason else day()
        reason = reason.replace("--permanent", "").strip() or "-"
        dead_f = BASE / "dead.txt"
        old = [ln for ln in (dead_f.read_text(encoding="utf-8").splitlines() if dead_f.is_file() else [])
               if ln.split("|", 1)[0].strip() != eng]
        old.append(f"{eng}|{tag} {reason}")
        dead_f.write_text("\n".join(old) + "\n", encoding="utf-8")
        print(f"dead.txt: {eng} -> {tag} {reason[:60]}")
        return 0

    if cmd == "status":
        print(f"วันนี้ {day()} · เกณฑ์: เตือน {WARN_AT*100:.0f}% · ตัด {BLOCK_AT*100:.0f}%")
        rows = []
        for e in sorted(set(list(LIMIT) + list(USD_LIMIT))):
            s, p = state(e, d)
            lim = USD_LIMIT.get(e)
            detail = f"${usd(d, e):.4f}/${lim:.2f}" if lim else f"{used(d, e)}/{LIMIT[e]}"
            rows.append((p, f"  {e:<9} {detail:<18} {p*100:5.0f}%  {s}"))
        for _, line in sorted(rows, key=lambda x: -x[0]):
            print(line)
        stop = [e for e in set(list(LIMIT) + list(USD_LIMIT)) if state(e, d)[0] == "STOP"]
        print("\nตัดวันนี้:", ", ".join(sorted(stop)) if stop else "ไม่มี")
        print("คืนสถานะอัตโนมัติ: 00:00 ICT (ไฟล์รายวันใหม่)")
        return 0

    if cmd == "skipfile":
        skip = {e for e in set(list(LIMIT) + list(USD_LIMIT)) if state(e, d)[0] == "STOP"}
        # merge dead list (429/ปิดตามสั่ง) — ไม่งั้น research.py จะยิง engine ที่ตายแล้วซ้ำทุกรอบ
        live, stale = dead_active()
        skip |= live
        if stale:
            print("หมดอายุ dead " + str(len(stale)) + " รายการ (คืนสถานะแล้ว): "
                  + ", ".join(x.split("|", 1)[0] for x in stale))
        skip = sorted(skip)
        f = BASE / "skip.txt"
        f.write_text("\n".join(skip) + ("\n" if skip else ""), encoding="utf-8")
        print(f"เขียน {f}: {', '.join(skip) if skip else '(ว่าง)'}")
        return 0

    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
