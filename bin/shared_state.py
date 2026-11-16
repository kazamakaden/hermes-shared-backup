#!/usr/bin/env python3
"""shared_state.py — Shared Context Log ขนาดจิ๋ว สำหรับ RESEARCHER (11) ↔ WRITER (14)

แนวคิด: engine เป็น API ไม่มีสถานะ => "ห้องแชท" ทำไม่ได้ตรง ๆ
ทำได้คือไฟล์สถานะที่ harness ฉีดเข้า prompt ตอนเรียก และเขียนกลับหลังจบงาน
เพดานเข้มงวดเพื่อไม่ให้ input โต: อ่านไม่เกิน CAP_CHARS ตัวอักษรท้ายสุด

usage:
  python3 bin/shared_state.py read  [--cap 1200]      # พิมพ์ท้าย log สำหรับฉีดเข้า brief
  python3 bin/shared_state.py add --slug X --writer groq --cites 18 --nums 40 --status PASS
  python3 bin/shared_state.py tail [--n 5]            # ดูย้อนหลัง
ไฟล์:
  research/state.jsonl  (append-only, 1 บรรทัด/งาน — ของจริง)
  research/STATE.md     (สร้างจาก tail 20 รายการ — ไว้ให้คนอ่าน)
"""
import argparse, datetime, json, pathlib, sys

SH = pathlib.Path("/shared") if pathlib.Path("/shared").is_dir() else pathlib.Path("/root/hermes_shared")
JL = SH / "research" / "state.jsonl"
MD = SH / "research" / "STATE.md"
CAP_CHARS = 1200
KEEP = 20


def now():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M")


def rows(n=KEEP):
    if not JL.is_file():
        return []
    out = []
    for line in JL.read_text(encoding="utf-8").splitlines():
        if line.strip():
            try:
                out.append(json.loads(line))
            except Exception:              # noqa: BLE001
                pass
    return out[-n:]


def cmd_add(a):
    JL.parent.mkdir(parents=True, exist_ok=True)
    rec = {"ts": now(), "slug": a.slug, "searcher": a.searcher, "writer": a.writer,
           "cites": a.cites, "nums": a.nums, "status": a.status, "note": a.note or ""}
    with JL.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    # regenerate STATE.md (compact, 1 บรรทัด/งาน)
    lines = ["# SHARED STATE — RESEARCHER ↔ WRITER (auto-generated, อย่าแก้มือ)"]
    for r in reversed(rows()):
        lines.append(f"- {r['ts']} · {r['slug']} · searcher={r.get('searcher','-')} · writer={r.get('writer','-')}"
                     f" · cites={r.get('cites','-')} · nums={r.get('nums','-')} · {r.get('status','-')}"
                     + (f" · {r['note']}" if r.get("note") else ""))
    MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"added {a.slug} · STATE.md {len(lines)} บรรทัด")
    return 0


def cmd_read(a):
    """คืนข้อความท้าย log (≤ cap) สำหรับฉีดเข้า brief — ถ้าไม่มีให้คืนค่าว่าง"""
    if not MD.is_file():
        return 0
    txt = MD.read_text(encoding="utf-8").strip()
    if len(txt) > a.cap:
        txt = "…(ตัดHistoryเก่า)\n" + txt[-a.cap:]
    print(txt)
    return 0


def cmd_tail(a):
    for r in rows(a.n):
        print(json.dumps(r, ensure_ascii=False))
    return 0


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("read"); r.add_argument("--cap", type=int, default=CAP_CHARS); r.set_defaults(fn=cmd_read)
    ad = sub.add_parser("add")
    ad.add_argument("--slug", required=True); ad.add_argument("--searcher", default="both")
    ad.add_argument("--writer", default="-"); ad.add_argument("--cites", default="-")
    ad.add_argument("--nums", default="-"); ad.add_argument("--status", default="PASS")
    ad.add_argument("--note", default=""); ad.set_defaults(fn=cmd_add)
    t = sub.add_parser("tail"); t.add_argument("--n", type=int, default=5); t.set_defaults(fn=cmd_tail)
    a = ap.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
