#!/usr/bin/env python3
"""cron_spec_review.py — ตรวจ spec/HOUSE_RULES.md + *_STACK.md ด้วย engine ฟรี (groq ก่อน) · 0 บาท
แทน cron 08:10 เดิม (เดิมรันด้วย deepseek ผ่าน agent)
ใช้ ssh bridge (op=run research.py) → ทำงานได้ทั้งบน host และในคอนเทนเนอร์
usage: python3 cron_spec_review.py
"""
import json, pathlib, re, subprocess, sys, time

SH = pathlib.Path("/shared") if pathlib.Path("/shared").is_dir() else pathlib.Path("/root/hermes_shared")
HOST_SH = "/root/hermes_shared"
HOST = "root@172.17.0.1"
BRIEF = SH / "tmp" / "specrev.brief.md"
DIGEST = SH / "tmp" / "specrev.digest.md"
OUT = SH / "tests" / "spec_review_latest.md"

BRIEF_TXT = """งาน: ตรวจความสอดคล้องของสเปกโปรเจกต์ (spec/HOUSE_RULES.md + spec/*_STACK.md)
โฟกัส 2 เรื่องเท่านั้น: (ก) กฎที่ขัดกันระหว่างไฟล์ พร้อมอ้างชื่อไฟล์ (ข) กฎที่ขาดแต่จำเป็น
ทุกข้อความต้องอ้างชื่อไฟล์หรือหัวข้อจาก digest · ห้ามเสนอสิ่งที่ไม่ปรากฏใน digest
ถ้าเห็นเครื่องหมาย [[ตัดเนื้อหา N ตัวอักษร]] ให้รายงานว่า "digest ถูกตัด" เท่านั้น
ห้ามสรุปว่าไฟล์ต้นฉบับขาดหายหรือถูกตัดจบ
"""


sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from textcut import cut_lines as _cut_lines   # ตัดที่ขอบบรรทัด + marker (ใช้ร่วมทุกสคริปต์)


def build_digest(limit=18000, per_file=12000):
    parts, used = [], 0
    for p in [SH / "spec" / "HOUSE_RULES.md"] + sorted((SH / "spec").glob("*_STACK.md"))[:4]:
        if not p.is_file():
            continue
        t = p.read_text(encoding="utf-8", errors="replace")
        chunk = f"\n\n=== {p.name} ===\n{_cut_lines(t, per_file)}"
        if used + len(chunk) > limit:
            break
        parts.append(chunk)
        used += len(chunk)
    return "".join(parts)


def run_on_host():
    payload = json.dumps({"op": "run", "args": {"script": "research.py", "argv": [
        f"{HOST_SH}/tmp/specrev.brief.md",
        f"{HOST_SH}/tmp/specrev.digest.md",
        f"{HOST_SH}/tests/spec_review_latest.md"]}})
    p = subprocess.run(["ssh", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=no", HOST, payload],
                       capture_output=True, text=True, timeout=600)
    try:
        return json.loads((p.stdout or "").strip())
    except Exception:
        return {"ok": False, "code": -1, "out": p.stdout[:300], "err": p.stderr[:300]}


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
    d = run_on_host()
    dur = round(time.time() - t0, 1)
    out_txt = d.get("out") or ""
    eng = out_txt.split("engine=")[1].split(",")[0] if "engine=" in out_txt else "?"
    stale = (not OUT.is_file()) or OUT.stat().st_mtime < t0 - 1
    if not d.get("ok") or stale:
        last = ((d.get("err") or "") + out_txt).strip().splitlines()
        why = "ไฟล์ผลไม่ถูกเขียนใหม่ (ค้างจากรอบก่อน)" if d.get("ok") and stale else (last[-1][:180] if last else "ไม่มีข้อความ")
        print(f"spec review ล้มเหลว ({dur}s) — {why}")
        return 0
    body = OUT.read_text(encoding="utf-8").splitlines()
    print(f"spec review · {time.strftime('%Y-%m-%d %H:%M')} · engine={eng} · {dur}s · {len(body)} บรรทัด")
    keep, on = [], False
    for ln in body:
        head = ln.strip().lstrip("#*").strip()
        if not on and any(k in head for k in ("ขัดแย้ง", "ยังไม่ยืนยัน", "ข้อค้นพบ")) and len(head) < 80:
            on = True
        elif on and "แหล่งอ้างอิง" in head:
            break
        if on:
            keep.append(ln.rstrip())
    text = "\n".join(keep).strip() if keep else "\n".join(body[:14])
    print(text[:1500])
    print(f"ไฟล์เต็ม: {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
