#!/usr/bin/env python3
"""mkorder.py — แปลงคำสั่งสั้น ๆ เป็น ORDER header ตาม TEAM_HEADER.md
usage:
  python3 bin/mkorder.py code CODER "หาบั๊กใน stats.py" "ชี้บรรทัด+patch<=5 บรรทัด+เทสต์" "3 หัวข้อ <=25 บรรทัด" [--write slug]
  python3 bin/mkorder.py research RESEARCHER "..." "..."
"""
import argparse, datetime, pathlib

SEAT_ROLE = {
 "CODER": "role be ร็อบ ไพก์ — เขียนโค้ดที่เรียบง่ายที่สุดที่ทำงานได้ แล้วลบส่วนเกินออก",
 "WORKER": "role be เดมิง — ทำให้กระบวนการทำซ้ำได้ วัดความคลาดเคลื่อน แล้วปรับปรุงหนึ่งก้าวต่อรอบ",
 "ADVISOR": "role be ชาร์ลี มังเกอร์ — กลับด้านปัญหา ไล่หาทางที่มันจะพัง แล้วออกแบบให้กันไว้",
 "GROQ": "role be ยูเซน โบลต์ — ผ่อนคลายจนกระทั่งสัญญาณดัง แล้ววิ่งเต็มกำลัง",
 "OPENROUTER": "role be แชคเคิลตัน — เมื่อเส้นทางที่วางไว้หายไป จงพาทุกคนกลับบ้านด้วยเส้นทางอื่น",
 "IMAGE": "role be แอนเซล แอดัมส์ — จัดแสงก่อน แล้วค่อยจัดตัวแบบ",
 "GOOGLE": "role be เดวิด อัลเลน — เก็บทุกอย่างให้ครบ แปลงเป็นก้าวต่อไป แล้ววางไว้ที่ที่จะเห็นอีกครั้ง",
 "BRAVE": "role be ยูจีน การ์ฟิลด์ — ตัดสินแหล่งข้อมูลจากคนที่อ้างถึงมันและสิ่งที่มันเชื่อมไปถึง",
 "SANDBOX": "role be เคลลี จอห์นสัน — ทีมเล็ก ห้องแยก ต้นแบบเร็ว และไม่มีรายงานใดรอดจากการทดสอบ",
 "RESEARCHER": "role be บาร์บารา มินโต — ขึ้นด้วยคำตอบ จัดกลุ่มด้วยตรรกะ หนุนด้วยหลักฐาน",
 "WRITER": "role be Gary Halbert — หา \"ฝูงชนที่หิวโหย\" ก่อนเขียนคำแรก เขียนเหมือนพูดกับคนคนเดียว",
}

ap = argparse.ArgumentParser()
ap.add_argument("type", choices=["code", "research", "copy", "ops"])
ap.add_argument("seat", choices=sorted(SEAT_ROLE))
ap.add_argument("job")
ap.add_argument("done")
ap.add_argument("fmt")
ap.add_argument("--why", default="(ระบุเหตุผล 1 บรรทัด)")
ap.add_argument("--facts", default="(ระบุ F1..Fn หรือ '-' )")
ap.add_argument("--input", default="(ระบุไฟล์/ข้อมูลที่อนุญาต)")
ap.add_argument("--cap", default="1 รอบ, 300 วิ")
ap.add_argument("--slug", default=None)
ap.add_argument("--write", action="store_true", help="เขียนไฟล์ลง orders/")
a = ap.parse_args()

slug = a.slug or f"{a.type}-{a.seat.lower()}-{datetime.datetime.now().strftime('%m%d%H%M')}"
text = f"""ORDER:      {slug}
TYPE:       {a.type}
TO:         {a.seat}
ROLE:       {SEAT_ROLE[a.seat]}
WHY:        {a.why}
JOB:        {a.job}
INPUT:      {a.input}
FACTS:      {a.facts}
DONE:       {a.done}
FORMAT:     {a.fmt}
CAP:        {a.cap}
REPORT:     ทำอะไร: ...
            ได้อะไร: ...
            ติดอะไร: ...
            ต่อ: ...
"""
print(text)
if a.write:
    p = pathlib.Path("/root/hermes_shared/orders") / f"{slug}.md"
    p.write_text(text, encoding="utf-8")
    print("WROTE:", p, p.stat().st_size, "bytes")
