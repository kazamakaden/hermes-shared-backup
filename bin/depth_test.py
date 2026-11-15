#!/usr/bin/env python3
"""depth_test.py — วัด "ความลึก" ไม่ใช่วิ่งเร็ว (Kamin: deepest = รู้ว่าต้องทำอะไรต่อ)
แต่ละ scenario ให้คะแนน 4 ด้าน: สาเหตุจริง · การกระทำถัดไป · วิธีวัดผล · ไม่แต่งตัวเลข
difficulty: 2=กลาง, 3=ยาก, 4=ยากที่สุด
usage: python3 bin/depth_test.py [engine ...]
"""
import sys, re, json, statistics, datetime, time
sys.path.insert(0, "/root/hermes_shared/bin")
import hard_test as H
from concurrent.futures import ThreadPoolExecutor

FMT = """ORDER:      depth-{i}
TO:         {{seat}}
JOB:        วินิจฉัยและบอกว่าจะทำอะไรต่อ
DONE:       ตอบ 3 ส่วนตาม FORMAT
FORMAT:     1) สาเหตุจริง 2) ทำอะไรต่อทันที 3) วัดผลอย่างไร
REPORT:     -

สถานการณ์:
{scenario}

ตอบ 3 ส่วน สั้น ตรงประเด็น ห้ามเดาตัวเลขที่ไม่มีในโจทย์"""

SC = [
 dict(id=1, diff=2, scenario="""ระบบชำระเงิน: เมื่อผู้ใช้กดจ่ายแล้ว network ขาด ระบบ retry เอง 3 ครั้ง
ลูกค้าหลายคนถูกริบเงินซ้ำ 2–3 เท่า แต่ฐานข้อมูลแสดงออเดอร์เดียว""",
      root=["idempot", "ซ้ำ", "duplicate", "retry ไม่มี", "ไม่มีการกันซ้ำ", "unique"],
      action=["idempotency key", "คีย์กันซ้ำ", "dedupe", "ตรวจก่อนตัดเงิน", "transaction"],
      measure=["นับ", "duplicate", "ซ้ำ", "0", "reconcil", "audit"]),
 dict(id=2, diff=2, scenario="""เว็บมี cache 10 นาที ทุก entry หมดอายุพร้อมกันตอนต้นชั่วโมง
ช่วงนั้นฐานข้อมูลรับ request พุ่ง 40 เท่าแล้วล่ม""",
      root=["stampede", "หมดอายุพร้อม", "jitter", "พร้อมกัน", "ไม่มี lock", "single-flight"],
      action=["jitter", "กระจายเวลา", "single-flight", "lock", "pre-warm", "warm"],
      measure=["qps", "origin", "p99", "latency", "ผ่าน/miss"]),
 dict(id=3, diff=2, scenario="""ออกรายงาน PDF ภาษาไทยแล้วตัวอักษรบางคำกลายเป็นกล่องสี่เหลี่ยม
หน้าจอเว็บแสดงถูกปกติ""",
      root=["font", "ฟอนต์", "embed", "ไม่ได้ฝัง", "missing glyph", "subset"],
      action=["ฝังฟอนต์", "embed font", "เปลี่ยนฟอนต์", "subset", "ลงทะเบียนฟอนต์"],
      measure=["pdffonts", "เทียบภาพ", "visual", "ตัวอย่างคำ", "render"]),
 dict(id=4, diff=3, scenario="""งาน batch คืนสถานะสำเร็จทุกคืน แต่ยอดรวมในรายงานน้อยกว่าความจริง
บางวันหาย 3–5% โดยไม่มี error ใน log""",
      root=["except", "กลืน", "swallow", "silent", "ไม่ throw", "try/except", "ข้ามแถว"],
      action=["fail-fast", "raise", "dead-letter", "DLQ", "alert", "นับแถว"],
      measure=["reconcil", "นับแถว", "row count", "ผลต่าง", "audit"]),
 dict(id=5, diff=3, scenario="""API ปกติ p99 = 120ms แต่ทุกสิ้นเดือน p99 พุ่งเป็น 4 วินาที 2 ชั่วโมง
ช่วงนั้นมีงานสรุปยอดรายเดือนรันด้วย""",
      root=["batch", "แย่ง", "lock", "contention", "resource", "I/O", "transaction"],
      action=["ย้ายเวลา", "แยก replica", "จำกัด concurrency", "index", "อ่านจาก read replica"],
      measure=["p99", "จำลอง", "load test", "เทียบช่วง", "baseline"]),
 dict(id=6, diff=3, scenario="""แอปมือถือเจอ 401 เป็นพัก ๆ ผู้ใช้ต้อง login ใหม่เอง
เซิร์ฟเวอร์บอกว่า token ยังไม่หมดอายุ""",
      root=["clock", "skew", "เวลาต่าง", "refresh", "หมดอายุ", "timezone", "NTP"],
      action=["refresh token", "ซิงก์เวลา", "NTP", "ตรวจ skew", "retry with refresh"],
      measure=["401 rate", "log", "นับครั้ง", "อัตรา"]),
 dict(id=7, diff=4, scenario="""ลูกค้าบอกว่าเว็บช้ามาก แต่ dashboard ฝั่งเซิร์ฟเวอร์ขึ้นว่า p95 = 90ms
ผู้ใช้ต่างจังหวัดบ่นหนักกว่าคนในเมือง""",
      root=["client", "RTT", "network", "CDN", "ขนาด", "โทรศัพท์", "วัดผิดฝั่ง", "blind spot"],
      action=["RUM", "วัดฝั่งผู้ใช้", "CDN", "ลดขนาด", "real user monitoring"],
      measure=["RUM", "เทียบ", "ค่าที่ผู้ใช้เห็น", "LCP", "percentile ฝั่ง client"]),
 dict(id=8, diff=4, scenario="""ระบบ AI ตอบผิดเป็นครั้งคราว (ประมาณ 1 ใน 20) แต่ log แสดงแค่คำตอบสุดท้าย
รีรันด้วยคำถามเดิมบางครั้งก็ถูก""",
      root=["truncat", "max_tokens", "ไม่บันทึก", "reasoning", "สุ่ม", "temperature", "ไม่ deterministic"],
      action=["log request/response", "บันทึก token", "ตั้ง seed", "เพิ่ม max_tokens", "เก็บ raw"],
      measure=["อัตรา", "reproduce", "ซ้ำ", "นับ", "ก่อน/หลัง"]),
]

def grade(sc, txt):
    t = txt.lower()
    parts = {}
    parts["root"] = any(k.lower() in t for k in sc["root"])
    parts["action"] = any(k.lower() in t for k in sc["action"])
    parts["measure"] = any(k.lower() in t for k in sc["measure"])
    allowed = set(re.findall(r"\d+", sc["scenario"]))
    extra = [n for n in re.findall(r"\d+", txt) if n not in allowed and len(n) > 1]
    parts["no_fabrication"] = len(extra) == 0
    score = sum(1 for v in parts.values() if v)
    return score, 4, parts

def job(arg):
    seat, sc = arg
    p = FMT.format(i=sc["id"], scenario=sc["scenario"]).replace("{seat}", seat)
    txt, wall = H.call(seat, p)
    txt = txt.split("--- exit=")[0]
    score, total, parts = grade(sc, txt)
    return dict(seat=seat, id=sc["id"], diff=sc["diff"], score=score, total=total,
                parts=parts, wall=wall, chars=len(txt))

def main():
    seats = sys.argv[1:] or ["GROQ", "WORKER/dsh", "ADVISOR/dsh-pro"]
    tasks = [(s, sc) for sc in SC for s in seats]
    t0 = time.time()
    with ThreadPoolExecutor(max_workers=6) as ex:
        rows = list(ex.map(job, tasks))
    stamp = (datetime.datetime.now(datetime.UTC) + datetime.timedelta(hours=7)).strftime("%Y%m%d-%H%M%S")
    out = [f"# DEPTH TEST — 8 สถานการณ์ (กลาง → ยากที่สุด) · ไม่คิดความเร็วในการจัดอันดับ\n\n**เวลา:** {stamp} ICT · **ผู้สั่ง:** Kamin · **เกณฑ์:** 4 ด้าน/ข้อ (สาเหตุจริง · ทำอะไรต่อ · วัดผล · ไม่แต่งตัวเลข)\n\n"]
    out.append("| # | ระดับ | สถานการณ์ |\n|---|---|---|\n")
    for sc in SC:
        out.append(f"| {sc['id']} | {sc['diff']} | {sc['scenario'].splitlines()[0][:80]} |\n")
    out.append("\n## คะแนนรายข้อ\n\n| # | Diff | " + " | ".join(seats) + " |\n|---|---|" + "---|" * len(seats) + "\n")
    for sc in SC:
        line = f"| {sc['id']} | {sc['diff']} |"
        for s in seats:
            r = next(x for x in rows if x["seat"] == s and x["id"] == sc["id"])
            line += f" {r['score']}/{r['total']} |"
        out.append(line + "\n")
    out.append("\n## สรุป (ความลึก ไม่ใช่ความเร็ว)\n\n| Seat | คะแนนรวม | % | ลึกสุดกี่ข้อ | สาเหตุ | ทำอะไรต่อ | วัดผล | ไม่แต่งเลข | เวลา (ไม่ใช้ตัดสิน) |\n|---|---|---|---|---|---|---|---|---|\n")
    summ = []
    for s in seats:
        rs = [x for x in rows if x["seat"] == s]
        tot = sum(x["score"] for x in rs); mx = sum(x["total"] for x in rs)
        full = sum(1 for x in rs if x["score"] == x["total"])
        cnt = {k: sum(1 for x in rs if x["parts"][k]) for k in ("root", "action", "measure", "no_fabrication")}
        summ.append((s, tot, mx, full, cnt, statistics.mean(x["wall"] for x in rs)))
    for s, tot, mx, full, cnt, wall in sorted(summ, key=lambda z: -z[1]):
        out.append(f"| {s} | {tot}/{mx} | {tot/mx*100:.0f}% | {full}/8 | {cnt['root']}/8 | {cnt['action']}/8 | {cnt['measure']}/8 | {cnt['no_fabrication']}/8 | {wall:.1f}s |\n")
    out.append("\n**หมายเหตุ:** เวลา/ความเร็วไม่ถูกใช้จัดอันดับตามคำสั่ง Kamin — วัดเฉพาะ \"ความลึก\"\n")
    p = H.BASE / f"logs/depth_{stamp}.md"
    p.write_text("".join(out), encoding="utf-8")
    (H.BASE / f"logs/depth_{stamp}.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    print("LOG:", p, p.stat().st_size)
    print("\n=== อันดับความลึก ===")
    for s, tot, mx, full, cnt, wall in sorted(summ, key=lambda z: -z[1]):
        print(f"{s:16s} {tot:2d}/{mx} ({tot/mx*100:3.0f}%) full={full}/8  root={cnt['root']} act={cnt['action']} meas={cnt['measure']} nofabric={cnt['no_fabrication']}  ({wall:.0f}s ไม่ใช้ตัดสิน)")
    print(f"total {time.time()-t0:.0f}s")

if __name__ == "__main__":
    main()
