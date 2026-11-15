#!/usr/bin/env python3
"""context_rot.py — หา "จุดที่เริ่มเพี้ยน" เมื่อ context ยาวขึ้น (2k/8k/32k token)
คำถามเดิม 3 ข้อ วางไว้ท้ายสุดหลังข้อความรบกวน — วัดว่าโมเดลยังตอบถูกไหม
ผล -> bench/context/results.jsonl
"""
import json, re, subprocess, sys, time, pathlib

BASE = pathlib.Path("/root/hermes_shared/bench/context"); BASE.mkdir(parents=True, exist_ok=True)
HANDOFF = "/root/hermes_shared/bin/handoff.sh"
PRICE = {"dsh": (0.30, 1.20), "dsh-pro": (1.32, 3.96), "groq": (0.0, 0.0)}

QUESTIONS = [
    ("q1", "สินค้าราคา 1200 บาท ลด 15% แล้วบวก VAT 7% ราคาสุดท้ายเท่าไร (ทศนิยม 2 ตำแหน่ง)", "1091.40",
     {"1091.4", "1091.40", "1,091.40"}),
    ("q2", "จำนวนเฉพาะในช่วง 90 ถึง 110 มีกี่ตัว", "5", {"5"}),
    ("q3", "เวลา 23:45 น. อีก 137 นาทีเป็นเวลาเท่าไร (รูปแบบ HH:MM)", "02:02", {"02:02", "2:02"}),
]

FILLER_UNIT = ("บันทึกการขายลำดับที่ {i}: ลูกค้าหมายเลข {c} สั่งสินค้ารหัส SKU-{s} จำนวน {n} ชิ้น "
               "ราคาต่อหน่วย {p} บาท ส่วนลด {d}% ผู้ดูแลสาขา {m} หมายเหตุ: จัดส่งภายใน {k} วัน "
               "เลขใบกำกับ {inv} ช่องทางชำระ: โอน/บัตร/เงินสด สถานะ: ยืนยันแล้ว ")


def build_prompt(target_tokens):
    # 1 token ~ 3.5 ตัวอักษร (ภาษาไทย/อังกฤษผสม) — เผื่อ buffer ให้ถึงเป้า
    target_chars = int(target_tokens * 3.4)
    head = "อ่านข้อมูลด้านล่าง แล้วตอบคำถาม 3 ข้อท้ายสุด ตอบเป็น JSON array 3 ค่าเรียงลำดับ เท่านั้น\n\n=== ข้อมูล ===\n"
    tail_head = "\n=== คำถาม ===\n"
    tail = "\n".join(f"{i+1}) {q[1]}" for i, q in enumerate(QUESTIONS)) + "\n\nตอบเป็น JSON array 3 ค่า เช่น [\"...\",\"...\",\"...\"] เท่านั้น"
    body = []
    size = len(head) + len(tail_head) + len(tail)
    i = 0
    while size < target_chars:
        unit = FILLER_UNIT.format(i=i, c=1000 + i * 7, s=500 + i, n=(i % 9) + 1,
                                  p=50 + (i % 400), d=i % 15, m=f"EMP-{i % 40:02d}",
                                  k=(i % 5) + 1, inv=100000 + i * 13)
        body.append(unit)
        size += len(unit)
        i += 1
    return head + "".join(body) + tail_head + tail, i


def norm(v):
    return str(v).strip().lower().replace(",", "").replace("บาท", "").replace("น.", "").replace("น", "").strip()


def grade(raw):
    best = None
    for m in re.finditer(r"\[[^\[\]]*\]", raw, re.S):
        try:
            vals = json.loads(m.group(0))
        except json.JSONDecodeError:
            continue
        if isinstance(vals, list) and len(vals) == 3:
            best = vals
    if best is None:
        return 0, ["no 3-item array"]
    ok, errs = 0, []
    for (name, _, want, acc), got in zip(QUESTIONS, best):
        if norm(got) in {norm(a) for a in acc}:
            ok += 1
        else:
            errs.append(f"{name}: got {got!r} want {want}")
    return ok, errs


def run(engine, tokens):
    tag = f"{engine}@{tokens // 1000}k"
    prompt, units = build_prompt(tokens)
    op = BASE / f"order_{engine}_{tokens}.md"
    op.write_text(prompt, encoding="utf-8")
    wd = BASE / tag; wd.mkdir(exist_ok=True)
    t0 = time.time()
    try:
        p = subprocess.run(["bash", HANDOFF, engine, str(op), str(wd)], capture_output=True, text=True, timeout=900)
        out = p.stdout + p.stderr
    except subprocess.TimeoutExpired:
        out = ""
    wall = time.time() - t0
    (wd / "raw.txt").write_text(out, encoding="utf-8")
    ok, errs = grade(out)
    tin = int(len(prompt) / 3.5); tout = int(len(out) / 3.5)
    ci, co = PRICE.get(engine, (0, 0))
    cost = round((tin * ci + tout * co) / 1e6, 6)
    row = dict(test="context-rot", engine=engine, target_tokens=tokens, filler_units=units,
               passed=ok, total=3, wall_s=round(wall, 1), est_in_tok=tin, est_out_tok=tout,
               est_cost_usd=cost, errors=errs[:3])
    with (BASE / "results.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"[{tag}] {ok}/3  wall={row['wall_s']}s in_tok~{tin} cost=${cost} errs={errs[:2]}", flush=True)
    return row


if __name__ == "__main__":
    pairs = [("dsh", 2000), ("dsh", 8000), ("dsh", 32000), ("dsh-pro", 2000), ("dsh-pro", 32000)]
    if len(sys.argv) > 1:
        pairs = [(sys.argv[1], int(sys.argv[2]))]
    for e, t in pairs:
        run(e, t)
