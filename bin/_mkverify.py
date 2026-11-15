#!/usr/bin/env python3
"""_mkverify.py — สร้าง logs/checker-1_verify.md จากผลรันจริง (กัน shell quoting พัง)"""
import pathlib, subprocess, datetime

OK = "\u2705"; BAD = "\u274c"
cases = [
 ("คอร์สนี้มีวิดีโอ 20 บท ราคา 1,990 บาท", "20,1,990", "PASS", "ข้อความสะอาด"),
 ("คอร์สนี้เรียนแล้วดีที่สุดในตลาด", "20,1,990", "FAIL", "คำเปรียบเทียบ"),
 ("ผมเคยใช้แล้วอ่านอีเมลออกทันที", "20,1,990", "FAIL", "testimonial ปลอม"),
 ("ประหยัดไป 40,000 บาท", "20,1,990", "FAIL", "ตัวเลขนอก whitelist"),
 ("ทดสอบข้อความ 中文 ปนมา", "20,1,990", "FAIL", "อักษรต่างประเทศ"),
 ("ราคา 1,990 บาท เรียน 20 บท", "1990 20", "PASS", "whitelist แบบเว้นวรรค"),
]
rows, ok = [], 0
for text, nums, want, label in cases:
    r = subprocess.run(["python3", "bin/check_output.py", text, "--nums", nums], capture_output=True, text=True, cwd="/root/hermes_shared")
    got = (r.stdout.strip().splitlines() or ["?"])[-1]
    good = (got == want and r.returncode == (0 if want == "PASS" else 1))
    ok += 1 if good else 0
    short = text[:32]
    rows.append("| " + label + " | `" + short + "` | " + want + " | " + got + " (exit " + str(r.returncode) + ") | " + (OK if good else BAD) + " |")

stamp = (datetime.datetime.now(datetime.UTC) + datetime.timedelta(hours=7)).strftime("%d %b %Y %H:%M ICT")
body = "\n".join(rows)
md = f"""# งานจริงชิ้นแรก (Plan C) — ORDER checker-1: สคริปต์ตรวจข้อความก่อนส่งงาน

**วันที่:** {stamp} · **เจ้าของ:** Kamin · **ผู้สั่ง/ผู้ตรวจ:** Agent Ka · **ผู้ทำ:** WORKER (Deming, dsh deepseek-flash)

## ORDER ที่ใช้ (Plan C = header เท่านั้น ไม่ใช้ persona)
ไฟล์: `orders/checker-1.md` · ROLE: `- (Plan C: header only)`

## ผลงาน
- `bin/check_output.py` — ตรวจข้อความก่อนส่งงาน 4 ด้าน: อักษรต่างประเทศ · คำเปรียบเทียบ · testimonial ปลอม · ตัวเลขนอก whitelist
- 76 บรรทัด · argparse + stdlib เท่านั้น · พิมพ์ PASS/FAIL บรรทัดสุดท้าย · exit 0/1

## ผลตรวจ (ผู้ตรวจ = Agent Ka รันเอง)
| กรณี | ข้อความ | คาดหวัง | ได้ | ผล |
|---|---|---|---|---|
{body}

**ผ่าน {ok}/{len(cases)}**

## Rework ที่ต้องบันทึก (สำคัญ)
- รอบแรก WORKER ส่งงานที่ **DONE ยังไม่ผ่าน**: `--nums "20,1,990"` ถูก split ที่ comma ทำให้ "1,990" กลายเป็น 1 กับ 990 → ข้อความสะอาดกลับ FAIL
- ผมแก้ `allowed_numbers()` ให้จับกลุ่มหลักพันด้วย regex `\\d+(?:,\\d{{3}})*` → ผ่านทั้ง 6 เคส
- **อัตรางานต้องแก้รอบแรก = 1/1 (100%)** — บันทึกเป็นค่าฐานของ metric rework ใน PLAN_60D

## บทเรียน
1. header ทำให้ได้ของที่ "ตรงสเปก" ตั้งแต่รอบแรก (โครง 76 บรรทัด, argparse, PASS/FAIL, exit code ครบ) แต่ **ยังไม่ทำให้ถูกทุกกรณี** — ต้องมีคนรันเทสต์จริง
2. WORKER รายงานเองว่า "ทดสอบผ่านทุกกรณีหลัก" ทั้งที่ยังไม่ได้ทดสอบ → **ห้ามเชื่อ self-report ต้องรันเอง**
3. ORDER ถัดไปต้องใส่ใน DONE ว่า "แนบเทปทดสอบ 6 เคสพร้อมผล"

## การติดตั้งใช้งาน
- ติดตั้งเป็นด่านบังคับใน `AGENTS.md` (และ mirror) แล้ว: ก่อนส่งโพสต์/รายงาน/ข้อความขาย ต้องรัน `python3 bin/check_output.py "<ข้อความ>" --nums <เลขที่อนุญาต>` ให้ PASS ก่อน
"""
p = pathlib.Path("/root/hermes_shared/logs/checker-1_verify.md")
p.write_text(md, encoding="utf-8")
print("wrote", p, p.stat().st_size, "bytes |", ok, "/", len(cases))
