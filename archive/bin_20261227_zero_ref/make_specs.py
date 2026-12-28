#!/usr/bin/env python3
"""make_specs.py — ให้ทีมเขียน "คัมภีร์ภาษา" (.md) ทีละภาษา โดยใช้ engine ฟรีเท่านั้น
usage: python3 bin/make_specs.py [--langs python,javascript,...] [--outdir spec] [--force]
เอาต์พุต: spec/<LANG>_STACK.md พร้อมตรวจว่ามีครบ 7 หัวข้อ
"""
import argparse, json, pathlib, re, subprocess, sys, time

SH = pathlib.Path("/shared") if pathlib.Path("/shared").is_dir() else pathlib.Path("/root/hermes_shared")
HOST_SH = "/root/hermes_shared"
HOST = "root@172.17.0.1"

LANGS = {
    "python": "Python 3.13", "javascript": "JavaScript (ES2024, Node 22+)",
    "typescript": "TypeScript 5.x (strict)", "java": "Java 21 LTS",
    "sql": "SQL (PostgreSQL 16 + SQLite)", "php": "PHP 8.4",
    "cpp": "C++20", "csharp": "C# 12 (.NET 8)", "golang": "Go 1.23", "rust": "Rust 1.85 (edition 2021)",
}

SECTIONS = ["## 1)", "## 2)", "## 3)", "## 4)", "## 5)", "## 6)", "## 7)"]

BRIEF = """CODE_TASK:
เขียน "คัมภีร์มาตรฐานการเขียนโค้ด" ภาษา {name} เป็น markdown ภาษาไทย (ไม่ต้องมีโค้ดรัน) ครบ 7 หัวข้อนี้เท่านั้น:
## 1) เวอร์ชันที่ล็อก — ระบุเวอร์ชันและเครื่องมือมาตรฐาน (build/test/lint)
## 2) กติกาบังคับ — 5-8 ข้อ ที่ห้าม/ต้องทำ (เช่น ห้ามใช้ pattern ที่ผิด, จัดการ error อย่างไร)
## 3) โครงสร้างโปรเจกต์ — โฟลเดอร์/ไฟล์มาตรฐาน พร้อมหน้าที่สั้น ๆ
## 4) การจัดการข้อผิดพลาด — วิธีที่ถูกของภาษานี้ 1 วิธีหลัก + ตัวอย่างรูปแบบ (pseudo หรือสั้น)
## 5) เทสต์ — เฟรมเวิร์กที่ใช้ + ข้อกำหนดขั้นต่ำ (จำนวนเคส/สิ่งที่ต้องครอบ)
## 6) คุณภาพโค้ด — lint/format/type-check ที่ต้องผ่านก่อน merge
## 7) เช็กลิสต์ก่อนส่งงาน — 6 ข้อ เป็น checkbox
ห้ามอธิบายนำ ห้ามใส่ประวัติภาษา เริ่มที่หัวข้อ 1 ทันที
"""


def call(brief_text, out_name, timeout=600):
    (SH / "tmp" / "spec.brief.md").write_text(brief_text, encoding="utf-8")
    (SH / "tmp" / "spec.digest.md").write_text("ไม่มีข้อมูลเพิ่ม ใช้ความรู้เรื่องภาษานี้\n", encoding="utf-8")
    payload = json.dumps({"op": "run", "args": {"script": "research.py",
                                                "argv": [f"{HOST_SH}/tmp/spec.brief.md", f"{HOST_SH}/tmp/spec.digest.md", f"{HOST_SH}/tests/{out_name}"]}})
    t0 = time.time()
    p = subprocess.run(["ssh", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=no", HOST, payload],
                       capture_output=True, text=True, timeout=timeout)
    dur = round(time.time() - t0, 1)
    try:
        d = json.loads(p.stdout.strip())
    except Exception:
        return dur, "PARSE", "", (p.stdout or p.stderr)[:120]
    eng = (d.get("out") or "").split("engine=")[1].split(",")[0] if "engine=" in (d.get("out") or "") else "ERR"
    f = SH / "tests" / out_name
    return dur, eng, (f.read_text(encoding="utf-8") if f.is_file() else ""), d.get("err", "")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--langs", default=",".join(LANGS))
    ap.add_argument("--outdir", default="spec")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--sleep", type=float, default=0.0, help="หน่วงระหว่างภาษา (วินาที) กัน rate limit")
    a = ap.parse_args()

    outdir = SH / a.outdir
    outdir.mkdir(parents=True, exist_ok=True)
    rows = []
    for code in [x.strip() for x in a.langs.split(",") if x.strip()]:
        name = LANGS.get(code, code)
        dest = outdir / f"{code.upper()}_STACK.md"
        if dest.is_file() and not a.force:
            rows.append((code, "SKIP", 0, dest.stat().st_size, "-"))
            print(f"{code:<11} SKIP (มีไฟล์แล้ว)")
            continue
        if a.sleep:
            time.sleep(a.sleep)
        dur, eng, body, err = call(BRIEF.format(name=name), f"spec_{code}.md")
        if not body.strip():
            rows.append((code, eng, dur, 0, "ว่าง: " + (err or "")[:50]))
            print(f"{code:<11} FAIL {dur}s {eng} {(err or '')[:60]}")
            continue
        have = [s for s in SECTIONS if s in body]
        header = f"# {name} — มาตรฐานการเขียนโค้ด (ทีม Agent Ka)\n\n> สร้างโดย engine `{eng}` · {time.strftime('%Y-%m-%d %H:%M')} · ใช้กับ bin/gen_code.py\n\n"
        dest.write_text(header + body.strip() + "\n", encoding="utf-8")
        ok = "OK" if len(have) == 7 else f"ขาด {7-len(have)} หัวข้อ"
        rows.append((code, eng, dur, len(body), ok))
        print(f"{code:<11} {eng:<8} {dur:>5}s {len(body):>6} chars หัวข้อ {len(have)}/7 {ok}")

    okc = sum(1 for r in rows if r[4] in ("OK", "-"))
    print(f"\nสรุป: {okc}/{len(rows)} ไฟล์พร้อม · โฟลเดอร์ {outdir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
