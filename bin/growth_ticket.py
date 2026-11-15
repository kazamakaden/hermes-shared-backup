#!/usr/bin/env python3
"""growth_ticket.py — สร้าง "ตั๋วเติบโต" ประจำวันให้ Hermes (ไม่เรียก LLM, $0)
อ่าน growth/queue.md + ผลทดสอบล่าสุด + regression ล่าสุด -> เขียน growth/tickets/<วันที่>.md
"""
import glob, json, re, pathlib, datetime

BASE = pathlib.Path("/root/hermes_shared")
GROWTH = BASE / "growth"
TICKETS = GROWTH / "tickets"; TICKETS.mkdir(parents=True, exist_ok=True)
today = datetime.date.today()

# 1) คิว: ข้อแรกที่ยังไม่ถูกขีดฆ่า
queue = (GROWTH / "queue.md")
item = "— ไม่มีคิว (ให้ Kamin หรือ Hermes เติม growth/queue.md) —"
if queue.is_file():
    for line in queue.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if re.match(r"^\d+\.\s+", s) and "~~" not in s:
            item = s
            break

# 2) survival snapshot
last_daily, last_rate = "—", "—"
files = sorted(glob.glob(str(BASE / "bench/daily/*.jsonl")))
if files:
    p = n = 0
    for line in open(files[-1], encoding="utf-8", errors="replace"):
        line = line.strip()
        if not line:
            continue
        try:
            r = json.loads(line)
        except json.JSONDecodeError:
            continue
        p += r.get("passed", 0); n += r.get("passed", 0) + r.get("fails", 0)
    last_daily = pathlib.Path(files[-1]).stem
    last_rate = f"{p}/{n} ({(p/n*100 if n else 0):.0f}%)"

reg = "— ยังไม่มี"
rl = BASE / "bench/regression.log"
if rl.is_file():
    lines = [l for l in rl.read_text(encoding="utf-8", errors="replace").splitlines() if l.strip()]
    if lines:
        reg = lines[-1].strip()

ledger = (GROWTH / "ledger.md")
last_log = "—"
if ledger.is_file():
    body = [l for l in ledger.read_text(encoding="utf-8").splitlines()
            if re.match(r"^\d{4}-\d{2}-\d{2} \|", l)]
    if body:
        last_log = body[-1][:160]

# 3) งบเดือนนี้ (นับจาก ledger: ตัวเลขในช่องเงิน)
spend = 0.0
if ledger.is_file():
    for m in re.finditer(r"\$([0-9]+(?:\.[0-9]+)?)", ledger.read_text(encoding="utf-8")):
        spend += float(m.group(1))
budget_cap = 0.60
left = max(0.0, budget_cap - spend)

md = f"""# ตั๋วเติบโต — {today.isoformat()}

## 1) SURVIVAL (ต้องผ่านก่อน)
- ผลทดสอบล่าสุด: **{last_rate}** ({last_daily})
- Regression: `{reg}`
- งบเดือนนี้ใช้ ~${spend:.2f} / เพดาน ${budget_cap:.2f} → เหลือ ~${left:.2f}
- ถ้ามี alert: **ซ่อมก่อน ห้ามเรียนของใหม่**

## 2) CURIOSITY (วันละ 1 ข้อ)
{item}

คำถามบังคับก่อนเริ่ม: *"สิ่งนี้ทำให้งานของ Kamin ดีขึ้นหรือถูกลงอย่างไร"* — ตอบไม่ได้ = ข้าม

## 3) BUILD (เล็กและจริง)
- [ ] สคริปต์ ≤60 บรรทัด หรือ guide ≤100 บรรทัด หรือ patch ≤30 บรรทัด
- [ ] รันได้จริง มี output ให้เห็น

## 4) VERIFY
- [ ] `bash bin/daily_battery.sh` ผ่าน 67/67
- [ ] ทดสอบของใหม่ 1 ครั้ง
- [ ] ไม่ผ่าน → rollback ทันที

## 5) LOG + REPORT
- [ ] เพิ่มบรรทัดใน `growth/ledger.md`: วันที่ | เรียน | สร้าง | ผล | เงิน
- [ ] สรุป 5 บรรทัดส่ง Kamin

## ZONE (ห้ามข้าม)
Z1 แก้ได้แค่ bin/ guides/ research/ growth/ orders/ · Z2 ห้ามแตะ PLAN_60D, ENGINE_RULES, GROWTH_LOOP, persona, .env, crontab เดิม · Z3 ≤$0.02/วัน · Z4 1 upgrade/วัน · Z5 ≤100KB/วัน · Z6 ทุกข้ออ้างมีแหล่ง+วันที่ · Z7 ล้มเหลวรายงานตรง · Z8 นอกกรอบต้องขออนุญาตก่อน

---
*บันทึกล่าสุด:* {last_log}
"""
out = TICKETS / f"{today.isoformat()}.md"
out.write_text(md, encoding="utf-8")
print(f"ticket: {out} ({len(md)} chars)")
print(md)
