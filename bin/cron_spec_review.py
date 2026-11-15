#!/usr/bin/env python3
"""cron_spec_review.py — ตรวจ spec/HOUSE_RULES.md + *_STACK.md ด้วย engine ฟรี (groq ก่อน)
แทน cron 08:10 เดิม (เดิมรันด้วย deepseek ผ่าน agent) · 0 บาทเมื่อ groq ตอบ
usage: python3 bin/cron_spec_review.py
ผล: พิมพ์ 3 จุดที่ควรแก้ (ถ้า engine ล้ม จะพิมพ์สาเหตุ ไม่เงียบ)
"""
import pathlib, re, subprocess, sys, time

SH = pathlib.Path("/shared") if pathlib.Path("/shared").is_dir() else pathlib.Path("/root/hermes_shared")
BRIEF = SH / "tmp" / "specrev.brief.md"
DIGEST = SH / "tmp" / "specrev.digest.md"
OUT = SH / "tests" / "spec_review_latest.md"

BRIEF_TXT = """งาน: ตรวจความสอดคล้องของสเปกโปรเจกต์ (spec/HOUSE_RULES.md + spec/*_STACK.md)
โฟกัส 2 เรื่องเท่านั้น: (ก) กฎที่ขัดกันระหว่างไฟล์ พร้อมอ้างชื่อไฟล์ (ข) กฎที่ขาดแต่จำเป็น
ทุกข้อความต้องอ้างชื่อไฟล์หรือหัวข้อจาก digest · ห้ามเสนอสิ่งที่ไม่ปรากฏใน digest
"""


def build_digest(limit=14000):
    parts, used = [], 0
    for p in [SH / "spec" / "HOUSE_RULES.md"] + sorted((SH / "spec").glob("*_STACK.md"))[:4]:
        if not p.is_file():
            continue
        t = p.read_text(encoding="utf-8", errors="replace")
        chunk = f"\n\n=== {p.name} ===\n{t}"
        if used + len(chunk) > limit:
            break
        parts.append(chunk)
        used += len(chunk)
    return "".join(parts)


def main():
    dg = build_digest()
    if len(dg.strip()) < 200:
        print(f"spec review: ข้อมูล spec ไม่พอ ({len(dg)} chars) — ข้ามรอบนี้")
        return 0
    BRIEF.parent.mkdir(parents=True, exist_ok=True)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    BRIEF.write_text(BRIEF_TXT, encoding="utf-8")
    DIGEST.write_text(dg, encoding="utf-8")
    t0 = time.time()
    r = subprocess.run([sys.executable, str(SH / "bin" / "research.py"),
                        str(BRIEF), str(DIGEST), str(OUT)],
                       capture_output=True, text=True, timeout=600)
    dur = round(time.time() - t0, 1)
    eng = "?"
    for ln in (r.stdout or "").splitlines():
        if "engine=" in ln:
            eng = ln.split("engine=")[1].split(",")[0]
    if not OUT.is_file() or r.returncode != 0:
        err = ((r.stderr or "") + (r.stdout or "")).strip().splitlines()
        print(f"spec review ล้มเหลว ({dur}s) — engine ตอบไม่ได้: {err[-1][:180] if err else 'ไม่มีข้อความ'}")
        return 0
    body = OUT.read_text(encoding="utf-8").splitlines()
    print(f"spec review · {time.strftime('%Y-%m-%d %H:%M')} · engine={eng} · {dur}s · {len(body)} บรรทัด")
    # เอาเฉพาะส่วน "ข้อขัดแย้ง (4)" + "คำแนะนำ (5)" — INSTR ของ research.py สร้าง 6 ส่วนตายตัว
    keep, on = [], False
    for ln in body:
        m = re.match(r"^\s*#{0,4}\s*\**\s*([0-9])\)", ln)
        if m:
            n = m.group(1)
            if n == "4":
                on = True
            elif n == "6" and on:
                break
        if on:
            keep.append(ln.rstrip())
    text = "\n".join(keep).strip() if keep else "\n".join(body[:14])
    print(text[:1600])
    print(f"ไฟล์เต็ม: {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
