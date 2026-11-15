#!/usr/bin/env python3
"""score_cmp.py — ให้คะแนนผลงานแบบวัดได้ (ใช้เทียบสองโมเดล/สองทีม บนแหล่งข้อมูลเดียวกัน)
usage: python3 bin/score_cmp.py <answer.md> --digest <digest.md>
วัด: จำนวนส่วนครบ 5 · ตัวเลขที่ไม่มีในแหล่ง (invented) · URL ที่อ้างและมีจริงในแหล่ง · ความยาว · ภาษาเพี้ยน
exit 0 = ผ่าน, 1 = มีตัวเลขเฟื่อนหรือส่วนไม่ครบ
"""
import argparse, pathlib, re, sys

SECTIONS = {
    "1 สรุป": r"(สรุป|บทสรุป)",
    "2 ข้อค้นพบ": r"(ข้อค้นพบ|ค้นพบ)",
    "3 ตัวเลข/ราคา": r"(ตัวเลข|ราคา)",
    "4 ข้อจำกัด": r"(ข้อจำกัด|ขัดแย้ง)",
    "5 แหล่งอ้างอิง": r"(แหล่งอ้างอิง|http)",
}


def nums(text):
    out = set()
    for tok in re.findall(r"\d+(?:[.,]\d+)*", text):
        t = tok.replace(",", "")
        out.add(t)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("answer")
    ap.add_argument("--digest", required=True)
    a = ap.parse_args()
    ans = pathlib.Path(a.answer).read_text(encoding="utf-8")
    dig = pathlib.Path(a.digest).read_text(encoding="utf-8")

    dn = nums(dig)
    an = nums(ans)
    # ตัวเลขที่ยอมรับได้: อยู่ใน digest หรือเป็นเลขลำดับ 1-9 เดี่ยว ๆ
    invented = sorted(n for n in an if n not in dn and not (len(n) <= 2 and n.isdigit()))
    def urls_in(txt):
        raw = re.findall(r"https?://[^\s\)\]\>]+", txt)
        return {re.sub(r'["\'`,;]+$', "", u).rstrip("/") for u in raw}
    urls = urls_in(ans)
    durls = urls_in(dig)
    cited_real = urls & durls
    secs = [k for k, pat in SECTIONS.items() if re.search(pat, ans)]
    cjk = len(re.findall(r"[\u4e00-\u9fff]", ans))

    print(f"answer: {a.answer}")
    print(f"ความยาว: {len(ans)} ตัวอักษร · {ans.count(chr(10))+1} บรรทัด")
    print(f"ส่วนครบ: {len(secs)}/5 → {', '.join(secs) if secs else '-'}")
    print(f"ตัวเลขที่ใช้: {len(an)} · ไม่มีในแหล่ง: {len(invented)}" + (f" → {invented[:8]}" if invented else ""))
    print(f"URL อ้าง: {len(urls)} · มีจริงในแหล่ง: {len(cited_real)}")
    print(f"อักขระจีน/เพี้ยน: {cjk}")
    ok = not invented and len(secs) >= 4 and cjk < 20
    print("VERDICT:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
