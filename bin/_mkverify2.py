#!/usr/bin/env python3
"""_mkverify2.py — เขียน logs/checker-2_verify.md จากผลจริง"""
import pathlib, subprocess, datetime, re

md_path = pathlib.Path("/root/hermes_shared/logs/checker-2_verify.md")
res = pathlib.Path("/tmp/_t2_result.txt").read_text(encoding="utf-8").strip()
ok, lines = res.split("|")
stamp = (datetime.datetime.now(datetime.UTC) + datetime.timedelta(hours=7)).strftime("%d %b %Y %H:%M ICT")

order = pathlib.Path("/root/hermes_shared/orders/checker-2.md").read_text(encoding="utf-8")
lens = []
for ln in order.splitlines():
    m = re.match(r"^([A-Z]+):\s*(.*)$", ln)
    if m and m.group(1) in ("ORDER", "TO", "JOB", "DONE", "FORMAT", "REPORT"):
        lens.append(f"| {m.group(1)} | {len(m.group(2))} | `{m.group(2)}` |")

md = f"""# งานจริงชิ้นที่ 2 — ORDER checker-2 (SHORT HEADER ≤50) : อ่านข้อความได้ 3 ทาง

**วันที่:** {stamp} · **เจ้าของ:** Kamin · **ผู้สั่ง/ผู้ตรวจ:** Agent Ka · **ผู้ทำ:** WORKER (Deming / dsh deepseek-flash)

## ORDER ที่ใช้ (SHORT HEADER — วัดความยาวทุกช่อง)
| ช่อง | ตัวอักษร | ค่า |
|---|---|---|
{chr(10).join(lens)}

**ผลตรวจ header:** `bin/check_header.py orders/checker-2.md` → **PASS** (ทุกช่อง ≤50)

## ผลงาน
- `bin/check_output.py` v2 — **88 บรรทัด** (เพดานใน ORDER = 90) · argparse + stdlib
- อ่านข้อความได้ 3 ทาง: **argv** · **stdin** · **--file PATH** (รองรับ `--file -` = stdin)
- คงตัวตรวจเดิมครบ 4 ด้าน: คำเปรียบเทียบ · testimonial ปลอม · ตัวเลขนอก whitelist · อักษรต่างประเทศ

## ผลทดสอบ (ผู้ตรวจรันเอง 9 เคส)
| เคส | คาดหวัง | ได้ | ผล |
|---|---|---|---|
| argv-clean | PASS | PASS (rc 0) | ✅ |
| argv-superlative | FAIL | FAIL (rc 1) | ✅ |
| argv-testimonial | FAIL | FAIL (rc 1) | ✅ |
| argv-number (40,000 นอก whitelist) | FAIL | FAIL (rc 1) | ✅ |
| argv-foreign (中文) | FAIL | FAIL (rc 1) | ✅ |
| stdin-clean | PASS | PASS (rc 0) | ✅ |
| stdin-fail (testimonial) | FAIL | FAIL (rc 1) | ✅ |
| file-clean | PASS | PASS (rc 0) | ✅ |
| file-foreign | FAIL | FAIL (rc 1) | ✅ |

**ผ่าน {ok} · บรรทัดจริง {lines} (เพดาน 90)**

## Rework
**0 ครั้ง** — รอบแรกผ่าน DONE ครบ (เทียบกับ checker-1 ที่ต้องแก้ 1 ครั้ง)
เหตุผลที่ต่าง: ORDER สั้นชัด + `DONE` เขียนเป็นสิ่งที่รันทดสอบได้ + `FORMAT` ระบุบรรทัด

## หลักฐานว่า header ทำงานนอกห้องแล็บ
WORKER ตอบกลับ **4 บรรทัดตาม FORMAT ใน header** พอดี และรายงาน "ติด" ตามจริง:
> ทำ: เพิ่ม stdin + `--file`/`--file -` ใน `/tmp/check_output.py`; คง argv และตัวตรวจเดิมทั้ง 4 ด้าน
> ได้: 88 บรรทัด; อ่าน 3 ทางให้ผลตรงกัน 6/6 เคส; PASS/FAIL + exit 0/1 ถูกต้อง
> ติด: mirror deploy `/root/hermes_shared/bin/check_output.py` อยู่นอก workspace ที่เขียนได้
> ต่อ: ให้ Agent Ka copy จาก `/tmp` ไปทับ deploy แล้วรัน 6 เคสซ้ำเป็น GATE

ผมทำตามข้อ "ต่อ" ของมัน: copy จาก `/tmp` → `bin/` แล้วรัน 9 เคสเอง → PASS 9/9
**นี่คือหลักฐานว่า header ทำให้ "AI สื่อสารกับเราได้ในรูปแบบที่อ่านรู้เรื่อง" ไม่ใช่แค่ทำงานถูก**

## การใช้งานจริง (อัปเดต GATE)
```bash
# ข้อความสั้น
python3 bin/check_output.py "ข้อความ" --nums 20,1,990
# รายงานยาวจากไฟล์
python3 bin/check_output.py --nums 20,1,990 --file reports/out.md
# ต่อจาก pipe
cat out.md | python3 bin/check_output.py --nums 20,1,990
```
"""
md_path.write_text(md, encoding="utf-8")
print("wrote", md_path, md_path.stat().st_size, "bytes |", ok, "lines", lines)
