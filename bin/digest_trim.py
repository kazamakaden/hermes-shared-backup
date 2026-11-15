#!/usr/bin/env python3
"""digest_trim.py — ลด token ขาเข้าโดยตัด digest ให้เหลือเฉพาะช่วงที่เกี่ยวกับคำถาม
หลักการ: token ขาเข้า = ตัวกินเงินหลัก (digest 50k chars ≈ 14k tokens ต่องาน)
        ตัดบรรทัดที่ไม่เกี่ยว/ซ้ำ/เป็นเมนู แล้วคง URL ไว้ครบ
usage: python3 bin/digest_trim.py --digest FILE --q "คำถาม" [--cap 12000] [--out FILE]
"""
import argparse, pathlib, re, sys

STOP = re.compile(r"(?i)^(home|menu|login|sign up|subscribe|cookie|privacy|terms|share|advertisement|หน้าหลัก|เข้าสู่ระบบ|สมัคร)")


def blocks(text):
    """แบ่งเป็นบล็อกตามบรรทัดว่าง/หัวข้อ เพื่อให้ตัดได้เป็นหน่วยที่มีความหมาย"""
    parts, buf = [], []
    for line in text.splitlines():
        if not line.strip():
            if buf:
                parts.append("\n".join(buf)); buf = []
        else:
            buf.append(line)
    if buf:
        parts.append("\n".join(buf))
    return parts


def score_block(b, terms):
    """คะแนน: คำค้นที่ปรากฏ + มีตัวเลข + มี URL + ความยาวพอเหมาะ"""
    low = b.lower()
    s = sum(3 for t in terms if t and t in low)
    s += 2 if re.search(r"\d", b) else 0
    s += 3 if re.search(r"https?://", b) else 0
    s += 1 if 80 <= len(b) <= 2000 else 0
    s -= 4 if STOP.search(b.strip()) else 0
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--digest", required=True)
    ap.add_argument("--q", default="")
    ap.add_argument("--cap", type=int, default=12000, help="จำนวนตัวอักษรสูงสุดของ digest ที่ส่ง")
    ap.add_argument("--out", default="")
    a = ap.parse_args()

    src = pathlib.Path(a.digest)
    text = src.read_text(encoding="utf-8", errors="replace")
    terms = [t.lower() for t in re.findall(r"[A-Za-zก-๙]{4,}", a.q) if len(t) >= 4][:20]

    bl = blocks(text)
    scored = sorted(((score_block(b, terms), i, b) for i, b in enumerate(bl)), key=lambda x: (-x[0], x[1]))
    kept, total = [], 0
    for s, i, b in scored:
        if s <= 0 and total > a.cap * 0.5:
            continue
        if total + len(b) + 2 > a.cap:
            continue
        kept.append((i, b)); total += len(b) + 2
    kept.sort()
    body = "\n\n".join(b for _, b in kept)

    urls = sorted(set(re.findall(r"https?://[^\s\)\]\"']+", text)))
    tail = "\n\n=== URL ทั้งหมดในแหล่ง ===\n" + "\n".join(urls)
    out_text = body + tail

    out = pathlib.Path(a.out) if a.out else src.with_suffix(".trim.md")
    out.write_text(out_text, encoding="utf-8")

    tk_before, tk_after = int(len(text) / 3.5), int(len(out_text) / 3.5)
    print(f"digest เดิม: {len(text):,} chars ≈ {tk_before:,} tokens")
    print(f"หลังตัด:    {len(out_text):,} chars ≈ {tk_after:,} tokens (เหลือ {tk_after/tk_before*100:.0f}%)")
    print(f"ประหยัด:    {tk_before-tk_after:,} tokens/งาน ≈ ${(tk_before-tk_after)*0.15/1e6:.5f}/งาน (input)")
    print(f"URL ครบ:    {len(urls)} แหล่ง · บล็อกที่เก็บ: {len(kept)}/{len(bl)}")
    print(f"→ {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
