#!/usr/bin/env python3
"""check_style_th.py — ดักคำฟุ่มเฟือย/คำเปรียบเทียบลอยในงานเขียนภาษาไทย (ตาม guides/WRITE_TH.md)
ทำงานคู่กับ check_output.py (ตรวจตัวเลข) ไม่ได้แทนกัน
usage: python3 bin/check_style_th.py --file guides/x.md
       python3 bin/check_style_th.py "ข้อความ"
exit 0 = ไม่พบ · 1 = พบ (พิมพ์บรรทัดที่พบ + คำที่ควรใช้แทน)
ข้าม: บรรทัดตาราง (|…), โค้ดใน backtick, และไฟล์ใน guides/ ที่ยกตัวอย่างว่าห้ามใช้
"""
import argparse, pathlib, re, sys

BANNED = [
    ("ทำการ", "ตัดออก ใช้กริยาตรง"),
    ("ดำเนินการ", "ใช้ ทำ"),
    ("อย่างมีประสิทธิภาพ", "ระบุผลที่วัดได้"),
    ("ในปัจจุบันนี้", "ตัดทิ้ง"),
    ("ณ ปัจจุบัน", "ตัดทิ้ง"),
    ("ถือได้ว่า", "ตัดทิ้งแล้วบอกข้อเท็จจริง"),
    ("นับได้ว่า", "ตัดทิ้งแล้วบอกข้อเท็จจริง"),
    ("ไม่มีปัญหา", "ระบุจำนวน เช่น ผ่าน 67/67"),
    ("ไม่มีปัญหาใด", "ระบุจำนวน"),
    ("ขออภัยเป็นอย่างสูง", "บอกว่าจะแก้อะไร เมื่อไร"),
    ("โซลูชัน", "บอกว่ามันทำอะไร"),
    ("นวัตกรรม", "บอกว่ามันทำอะไร"),
]
SUPER = ["ที่สุด", "ดีกว่า", "เร็วขึ้น", "การันตี", "รับประกันผล", "อย่างมาก", "อย่างยิ่ง"]


def scan(path=None, text=""):
    lines = (pathlib.Path(path).read_text(encoding="utf-8", errors="replace").splitlines()
             if path else text.splitlines())
    hits = []
    for i, raw in enumerate(lines, 1):
        s = raw.strip()
        if (not s or s.startswith("|") or s.startswith("```") or "❌" in s or "✅" in s
                or "ห้ามใช้คำ" in s or s.startswith("- ห้าม")
                or s.startswith("#") and "ทำไม" in s or s.endswith("?")):   # ข้อห้าม/หัวข้อคำถาม ไม่ใช่ข้อความยืนยัน
            continue                      # ตาราง/โค้ด = บริบทตัวอย่าง ไม่ใช่ข้อความส่งงาน
        clean = re.sub(r"`[^`]*`|“[^”]*”|\"[^\"]*\"", "", raw)   # คำในเครื่องหมายคำพูด = ตัวอย่าง ไม่ใช่ข้อความส่งงาน
        for word, fix in BANNED:
            if word in clean:
                hits.append((i, word, fix))
        for word in SUPER:
            if word in clean and not re.search(r"\d", clean):
                hits.append((i, word, "มีตัวเลขกำกับหรือตัดประโยคทิ้ง"))
    return hits


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("text", nargs="*")
    ap.add_argument("--file", default="")
    ap.add_argument("--quiet", action="store_true", help="พิมพ์แค่สรุป")
    a = ap.parse_args()
    if not a.file and not a.text:
        print("FAIL: no text (use TEXT or --file PATH)")
        return 2
    hits = scan(a.file or None, " ".join(a.text))
    if not a.quiet:
        for ln, word, fix in hits[:20]:
            print(f"  บรรทัด {ln}: “{word}” → {fix}")
    print(f"style: {'FAIL ' + str(len(hits)) + ' จุด' if hits else 'PASS'}")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
