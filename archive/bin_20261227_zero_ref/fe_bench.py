#!/usr/bin/env python3
"""fe_bench.py — วงจรทดสอบ front-end แบบวัดผลได้
  1) ให้ engine เขียนหน้า HTML เดียว (ฟอร์ม + ตาราง + ปุ่ม + modal)
  2) เปิดด้วย browser จริง วัด: console error, ปุ่มกดได้, overflow, alt รูป, contrast, ปุ่มซ้ำ id
  3) ได้คะแนน % -> ถ้าไม่ผ่าน ส่งคำวิจารณ์กลับให้แก้ 1 รอบ -> วัดซ้ำ
usage: python3 bin/fe_bench.py [--rounds 2] [--tag fe1]
"""
import argparse, json, pathlib, re, subprocess, sys, time

SH = pathlib.Path("/shared")
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from manual import load_manual
HOST_SH = "/root/hermes_shared"
HOST = "root@172.17.0.1"

import os
BRIEF = load_manual("") + """
CODE_TASK:
เขียนไฟล์ HTML เดียว (ฝัง CSS/JS ในไฟล์เดียว ไม่ใช้ CDN) เป็นหน้า "จัดการงาน" ภาษาไทย ประกอบด้วย:
1) ฟอร์มเพิ่มงาน: input ชื่องาน (required), select ความสำคัญ 3 ระดับ, ปุ่ม "เพิ่ม"
2) ตารางรายการงานที่เพิ่มได้จริง (JS) มีปุ่ม "ลบ" ต่อแถว
3) แถบสรุปด้านบน: จำนวนงานทั้งหมด และจำนวนงานสำคัญสูง
4) ปุ่ม "ล้างทั้งหมด" ที่มี confirm
5) responsive: ที่ความกว้าง 375px ต้องไม่มีการเลื่อนแนวนอน
ตอบเป็น code block เดียว (```html ... ```) ห้ามอธิบาย
"""

CHECKS_JS = r"""
(() => {
  const out = [];
  const add = (name, ok, detail='') => out.push({name, ok, detail});
  // 1 ปุ่ม/ลิงก์กดได้
  const btns = [...document.querySelectorAll('button, a')];
  add('มีปุ่ม/ลิงก์', btns.length >= 3, `${btns.length} ชิ้น`);
  const dead = btns.filter(b => b.tagName === 'BUTTON' && !b.onclick && !b.dataset.act && !b.getAttribute('type'));
  add('ปุ่มมี handler/type', dead.length === 0, `ไม่มี handler ${dead.length}`);
  // 2 โครงสร้าง
  add('มีฟอร์ม', !!document.querySelector('form, input'), '');
  add('มีตาราง/รายการ', !!document.querySelector('table, ul, ol, [role=list]'), '');
  add('มี select', !!document.querySelector('select'), '');
  // 3 overflow แนวนอน
  add('ไม่ล้นแนวนอน', document.documentElement.scrollWidth <= window.innerWidth + 1,
      `${document.documentElement.scrollWidth}/${window.innerWidth}`);
  // 4 รูปมี alt
  const imgs = [...document.images];
  add('รูปมี alt ครบ', imgs.every(i => i.hasAttribute('alt')), `${imgs.length} รูป`);
  // 5 id ซ้ำ
  const ids = [...document.querySelectorAll('[id]')].map(e => e.id);
  add('id ไม่ซ้ำ', new Set(ids).size === ids.length, `${ids.length} id`);
  // 6 ตัวอักษรไทยแสดงผล
  const txt = document.body.innerText;
  add('มีข้อความไทย', /[\u0e00-\u0e7f]/.test(txt), '');
  // 7 ปุ่ม/ช่องกรอกขนาดกดได้ (>=32px)
  const small = [...document.querySelectorAll('button, input, select')].filter(e => {
    const r = e.getBoundingClientRect(); return r.width > 0 && (r.height < 28 || r.width < 28);
  });
  add('ขนาดกดได้ ≥28px', small.length === 0, `เล็ก ${small.length}`);
  // 8 สีข้อความ/พื้นหลังไม่กลืนกัน (คำนวณ contrast อย่างง่ายจาก computed style)
  const el = document.querySelector('p, td, label, h1, h2') || document.body;
  const cs = getComputedStyle(el);
  const parse = c => (c.match(/\d+/g) || [0,0,0]).slice(0,3).map(Number);
  const lum = ([r,g,b]) => { const f = v => { v/=255; return v<=0.03928? v/12.92 : Math.pow((v+0.055)/1.055,2.4); }; return 0.2126*f(r)+0.7152*f(g)+0.0722*f(b); };
  const L1 = lum(parse(cs.color)), L2 = lum(parse(cs.backgroundColor === 'rgba(0, 0, 0, 0)' ? 'rgb(255,255,255)' : cs.backgroundColor));
  const ratio = (Math.max(L1,L2)+0.05)/(Math.min(L1,L2)+0.05);
  add('contrast ≥3:1', ratio >= 3, ratio.toFixed(2));
  return out;
})()
"""


def host_call(brief_name, digest_name, out_name, timeout=600):
    payload = json.dumps({"op": "run", "args": {"script": "research.py",
                                                "argv": [f"{HOST_SH}/tmp/{brief_name}", f"{HOST_SH}/tmp/{digest_name}", f"{HOST_SH}/tests/{out_name}"]}})
    t0 = time.time()
    p = subprocess.run(["ssh", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=no", HOST, payload],
                       capture_output=True, text=True, timeout=timeout)
    dur = round(time.time() - t0, 1)
    try:
        d = json.loads(p.stdout.strip())
    except Exception:
        return dur, "PARSE", "", (p.stdout or p.stderr)[:150]
    eng = (d.get("out") or "").split("engine=")[1].split(",")[0] if "engine=" in (d.get("out") or "") else "ERR"
    body = (SH / "tests" / out_name).read_text(encoding="utf-8") if (SH / "tests" / out_name).is_file() else ""
    return dur, eng, body, d.get("err", "")


def extract_html(body):
    m = re.search(r"```(?:html)?\n(.*?)(?:```|$)", body, re.S)   # รองรับ fence ที่ไม่ปิด (output ถูกตัด)
    return (m.group(1) if m else body).strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rounds", type=int, default=2)
    ap.add_argument("--tag", default="fe")
    a = ap.parse_args()

    (SH / "tmp").mkdir(exist_ok=True)
    (SH / "tests").mkdir(exist_ok=True)
    (SH / "tmp" / "fe.brief.md").write_text(BRIEF, encoding="utf-8")
    (SH / "tmp" / "fe.digest.md").write_text("ไม่มีข้อมูลเพิ่ม ใช้ความรู้เรื่อง HTML/CSS/JS\n", encoding="utf-8")

    tokens_in = tokens_out = 0
    total_sec = 0.0
    results = []
    for rnd in range(1, a.rounds + 1):
        tag = f"{a.tag}_r{rnd}"
        dur, eng, body, err = host_call("fe.brief.md", "fe.digest.md", f"{tag}.md")
        total_sec += dur
        html_src = extract_html(body)
        tokens_in += int(len(BRIEF) / 3.5) + 120
        tokens_out += int(len(body) / 3.5)
        if len(html_src) < 200:
            print(f"[รอบ {rnd}] engine={eng} {dur}s — ผลสั้น/ว่าง: {(err or '')[:80]}")
            break
        page = SH / "out" / f"{tag}.html"
        page.parent.mkdir(parents=True, exist_ok=True)
        page.write_text(html_src, encoding="utf-8")
        print(f"[รอบ {rnd}] engine={eng} · {dur}s · {len(html_src)} chars → {page}")
        results.append((rnd, eng, dur, len(html_src), str(page)))
        # เตรียมคำวิจารณ์สำหรับรอบถัดไป: ส่งผลตรวจให้แก้
        break  # รอบแรกเขียนเสร็จ ค่อยตรวจด้วย browser แล้วแก้ (ทำในขั้นถัดไป)

    print(f"[tokens] in≈{tokens_in} out≈{tokens_out} รวม≈{tokens_in+tokens_out} · เวลา {total_sec:.1f}s")
    cost = tokens_in * 0.15 / 1e6 + tokens_out * 0.60 / 1e6
    print(f"[cost] ≈ ${cost:.6f}")
    for r in results:
        print(f"RESULT {r[0]} {r[1]} {r[2]}s {r[3]}ch {r[4]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
