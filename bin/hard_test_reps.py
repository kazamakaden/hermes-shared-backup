#!/usr/bin/env python3
"""hard_test_reps.py — Level 3 หลายรอบต่อ engine (วัดความแม่นยำที่เชื่อถือได้)
usage: python3 bin/hard_test_reps.py [reps] [engine ...]
default: reps=3, engines=GROQ WORKER/dsh ADVISOR/dsh-pro (ไม่แตะ Gemini, openrouter ถูกด่านตัด)
"""
import sys, time, datetime, statistics
sys.path.insert(0, "/root/hermes_shared/bin")
import hard_test as H

args = sys.argv[1:]
reps = 3
if args and args[0].isdigit():
    reps = int(args[0]); args = args[1:]
engines = args or ["GROQ", "WORKER/dsh", "ADVISOR/dsh-pro"]

rows = []
t0 = time.time()
for seat in engines:
    prompt = H.build_order(seat)
    for i in range(reps):
        txt, wall = H.call(seat, prompt)
        g = H.grade(txt)
        rows.append({"seat": seat, "rep": i + 1, "wall": wall, "chars": len(txt), **g})
        mark = "PASS" if g["ok"] else "FAIL"
        print(f"{seat:16s} rep{i+1} {mark} json={g['json']} file={g['file_ok']} cause={g['cause_ok']} {wall:5.1f}s {len(txt):5d}ch")

print("\n=== สรุปต่อ engine ===")
summary = []
for seat in engines:
    rs = [r for r in rows if r["seat"] == seat]
    acc = sum(1 for r in rs if r["ok"]) / len(rs) * 100
    summary.append({"seat": seat, "acc": acc, "wall": statistics.mean(r["wall"] for r in rs),
                    "chars": statistics.mean(r["chars"] for r in rs), "n": len(rs)})
    print(f"{seat:16s} แม่นยำ {sum(1 for r in rs if r['ok'])}/{len(rs)} ({acc:.0f}%) · เฉลี่ย {summary[-1]['wall']:.1f}s · {summary[-1]['chars']:.0f}ch")

stamp = (datetime.datetime.now(datetime.UTC) + datetime.timedelta(hours=7)).strftime("%Y%m%d-%H%M%S")
out = [f"# Level 3 × {reps} รอบ/engine — วัดความแม่นยำ (งานหลายไฟล์ + constraint ซ่อน)\n\n**เวลา:** {stamp} ICT · **ผู้สั่ง:** Kamin · **ค่าใช้จ่าย:** $0\n\n**โจทย์:** 3 ไฟล์ (`pkg/cart.py`, `pkg/orders.py`, `tests/test_cart.py`) + เทสต์ล้ม 2 ตัว · บั๊กซ่อน = `items=DEFAULT_ITEMS` ถูก `extend` ทุกครั้ง\n**เกณฑ์:** คำตอบต้องเป็น JSON ที่ parse ได้ + ชี้ไฟล์ cart + อธิบายสาเหตุเรื่อง default/mutable (ตรวจด้วยโค้ด ไม่ใช่สายตามนุษย์)\n\n---\n\n## ผลรายรอบ\n\n| Seat | รอบ | JSON | ไฟล์ถูก | สาเหตุถูก | ผล | เวลา | chars |\n|---|---|---|---|---|---|---|---|\n"]
for r in rows:
    out.append(f"| {r['seat']} | {r['rep']} | {'✅' if r['json'] else '❌'} | {'✅' if r['file_ok'] else '❌'} | {'✅' if r['cause_ok'] else '❌'} | {'✅' if r['ok'] else '❌'} | {r['wall']:.1f}s | {r['chars']} |\n")
out.append("\n## สรุป\n\n| Seat | แม่นยำ | เฉลี่ย/รอบ | chars |\n|---|---|---|---|\n")
for s in summary:
    out.append(f"| {s['seat']} | {s['acc']:.0f}% (n={s['n']}) | {s['wall']:.1f}s | {s['chars']:.0f} |\n")
out.append(f"\n**รวมเวลา:** {time.time()-t0:.0f}s\n\n**หมายเหตุ:** OPENROUTER ถูกตัดออก — ด่าน `OPENROUTER_MAX_CHARS=1500` ข้ามงานยาวอัตโนมัติ (พิสูจน์แล้วว่า exit 6)\n")

p = H.BASE / f"logs/hard_level3_reps_{stamp}.md"
p.write_text("".join(out), encoding="utf-8")
print("LOG:", p, p.stat().st_size, "bytes")
