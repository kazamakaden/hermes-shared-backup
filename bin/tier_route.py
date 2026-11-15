#!/usr/bin/env python3
"""tier_route.py — แบ่งงาน 70/30 ตามน้ำหนักงาน (ไอเดีย Kamin 15 พ.ย. 2026)
- งานหนัก (โค้ดยาว/หลายไฟล์/คำนวณ/ตัวเลข/สัญญา/ลูกค้า) → จ่ายเงิน: deepseek (70% ของภาระงาน)
- งานเบา (จัดรูปแบบ/เปลี่ยนชื่อ/สรุปสั้น/แปล/จัดหมวด) → ฟรี: gemini, groq (30% ของภาระงาน)
เขียน growth/quota/skip.txt ให้ research.py ข้าม engine ที่ไม่ควรใช้ (ใช้กลไกเดิมที่มีอยู่)
usage:
  python3 bin/tier_route.py --order orders/x.md          # ตัดสิน + เขียน skip.txt
  python3 bin/tier_route.py --text "งาน..." --explain
  python3 bin/tier_route.py --status                     # สัดส่วนฟรี/จ่าย วันนี้
env: FREE_SHARE=0.30 (เป้าส่วนแบ่งงานฟรี)
"""
import argparse, datetime, json, os, pathlib, re, sys

SH = pathlib.Path("/shared") if pathlib.Path("/shared").is_dir() else pathlib.Path("/root/hermes_shared")
QUOTA = SH / "growth/quota"
FREE_SHARE = float(os.environ.get("FREE_SHARE", "0.40"))  # Kamin: ฟรี 40 / deepseek 60

HEAVY = [
    (r"(สคริปต์|โค้ด|code|implement|refactor|migration|deploy)", 3),
    (r"(\d{3,}\s*บรรทัด|หลายไฟล์|multi-file|ทั้งระบบ|ทั้งโปรเจกต์)", 3),
    (r"(คำนวณ|สูตร|ตัวเลข|ราคา|งบ|กำไร|สัญญา|SLA|ลูกค้า|ใบเสนอ)", 2),
    (r"(JSON|schema|API|ฐานข้อมูล|SQL)", 2),
    (r"(วิเคราะห์|วางแผน|เปรียบเทียบ|ตัดสินใจ)", 1),
]
LIGHT = [
    (r"(เปลี่ยนชื่อ|rename|จัดรูปแบบ|format|จัดเรียง|sort)", 3),
    (r"(สรุปสั้น|สรุป 3|ย่อ|translate|แปล|จัดหมวด|classify|แท็ก|tag)", 3),
    (r"(ตอบสั้น|ข้อความสั้น|ไม่เกิน \d+ บรรทัด)", 1),
]


def today():
    return (datetime.datetime.now(datetime.UTC) + datetime.timedelta(hours=7)).strftime("%Y-%m-%d")


def tier_file():
    QUOTA.mkdir(parents=True, exist_ok=True)
    return QUOTA / f"tier-{today()}.json"


def load_tier():
    f = tier_file()
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {"free": 0, "paid": 0}


def save_tier(d):
    tier_file().write_text(json.dumps(d, indent=1), encoding="utf-8")


def score(text):
    h = sum(w for pat, w in HEAVY if re.search(pat, text, re.I))
    l = sum(w for pat, w in LIGHT if re.search(pat, text, re.I))
    return h, l


def decide(text, st):
    h, l = score(text)
    heavy = h > l
    # กันงานฟรีเกินโควตาสัดส่วน: ถ้าฟรีวิ่งนำเกินเป้า ให้ดันงานเบาไปจ่ายเงินแทน
    # (บังคับเมื่อมีตัวอย่างพอ — ไม่บังคับตอนเริ่มวันเพราะตัวอย่างน้อยทำให้ตัดสินผิด)
    total = st["free"] + st["paid"]
    free_ratio = (st["free"] / total) if total else 0
    if not heavy and total >= 4 and free_ratio > FREE_SHARE + 0.05:
        return "paid", f"งานเบา แต่สัดส่วนฟรี {free_ratio*100:.0f}% เกินเป้า {FREE_SHARE*100:.0f}%", h, l
    if heavy and h >= 6:
        return "pro", "งานใหญ่/ทั้งโปรเจกต์ → DeepSeek Pro", h, l
    return ("paid" if heavy else "free"), ("งานหนัก → deepseek" if heavy else "งานเบา → ฟรี (gemini/groq)"), h, l


def write_skip(tier):
    f = QUOTA / "skip.txt"
    base = {"paid": ["gemini", "groq"], "free": ["deepseek"], "pro": ["gemini", "groq"]}[tier]
    dead = set()
    dead_f = QUOTA / "dead.txt"
    if dead_f.is_file():
        dead = {ln.split("|")[0].strip() for ln in dead_f.read_text(encoding="utf-8").splitlines() if "|" in ln}
    skip = sorted(set(base) | dead)
    f.write_text("\n".join(skip) + "\n", encoding="utf-8")
    return skip


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--order", default="")
    ap.add_argument("--text", default="")
    ap.add_argument("--explain", action="store_true")
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--nowrite", action="store_true")
    a = ap.parse_args()

    if a.status:
        st = load_tier()
        total = st["free"] + st["paid"]
        fr = (st["free"] / total * 100) if total else 0
        print(f"วันนี้: ฟรี {st['free']} · จ่ายเงิน {st['paid']} · สัดส่วนฟรี {fr:.0f}% (เป้า {FREE_SHARE*100:.0f}%)")
        print(f"ไฟล์: {tier_file()}")
        return 0

    text = a.text
    if a.order:
        text += pathlib.Path(a.order).read_text(encoding="utf-8")
    if not text.strip():
        print("ต้องระบุ --order หรือ --text")
        return 2

    st = load_tier()
    tier, reason, h, l = decide(text, st)
    if not a.nowrite:
        write_skip(tier)
        (QUOTA / "model.txt").write_text("deepseek-v4-pro" if tier == "pro" else "deepseek-flash", encoding="utf-8")
        st[tier] = st.get(tier, 0) + 1
        save_tier(st)
    if a.explain:
        print(f"คะแนนหนัก={h} เบา={l} → TIER: {tier.upper()} — {reason}")
        print(f"skip.txt = {write_skip(tier)}")
    else:
        print(tier)
    return 0


if __name__ == "__main__":
    sys.exit(main())
