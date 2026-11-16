#!/usr/bin/env python3
"""battery_remote.py — รันชุดทดสอบ 5 ตัว (67 เคส) โดยสร้างโค้ดผ่าน ssh bridge (engine ฟรี)
ใช้เมื่อรัน daily_battery.sh บน host ไม่ได้: ทุกขั้นอยู่ในคอนเทนเนอร์ + bridge ที่ทดสอบแล้ว
usage: python3 bin/battery_remote.py [--only parse]
ผล: ตาราง passed/total ต่อชุด + รวม (ไม่เรียก engine ที่ติด dead list)
"""
import argparse, importlib.util, json, pathlib, subprocess, sys, time

SH = pathlib.Path("/shared") if pathlib.Path("/shared").is_dir() else pathlib.Path("/root/hermes_shared")
HOST_SH = "/root/hermes_shared"
HOST = "root@172.17.0.1"
SETS = [("fight_test", "fight-parse-duration.md", "parse"),
        ("fight_test2", "fight-settle-rounding.md", "settle"),
        ("fight_test3", "fight-wildcard.md", "wildcard"),
        ("fight_test4", "fight-ttlcache.md", "ttlcache"),
        ("fight_test5", "fight-bank-l3.md", "bank")]


def load(name):
    spec = importlib.util.spec_from_file_location(name, str(SH / "bin" / f"{name}.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def generate(order_text, tag):
    brief = SH / "tmp" / f"bat_{tag}.brief.md"
    digest = SH / "tmp" / f"bat_{tag}.digest.md"
    out = SH / "tmp" / f"bat_{tag}.out.md"
    brief.write_text("CODE_TASK:\n" + order_text, encoding="utf-8")
    digest.write_text("ไม่มีข้อมูลเพิ่ม\n", encoding="utf-8")
    if out.exists():
        out.unlink()
    t0 = time.time()
    payload = json.dumps({"op": "run", "args": {"script": "research.py", "argv": [
        f"{HOST_SH}/tmp/{brief.name}", f"{HOST_SH}/tmp/{digest.name}", f"{HOST_SH}/tmp/{out.name}"]}})
    p = subprocess.run(["ssh", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=no", HOST, payload],
                       capture_output=True, text=True, timeout=900)
    dur = round(time.time() - t0, 1)
    if not out.is_file():
        return "", "?", dur, (p.stdout or p.stderr)[:120]
    eng = "?"
    o = p.stdout or ""
    if "engine=" in o:
        eng = o.split("engine=")[1].split(",")[0]
    return out.read_text(encoding="utf-8"), eng, dur, ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="")
    a = ap.parse_args()
    rows, tot_p, tot_n = [], 0, 0
    for mod_name, order_file, tag in SETS:
        if a.only and a.only != tag:
            continue
        mod = load(mod_name)
        order_text = (SH / "orders" / order_file).read_text(encoding="utf-8")
        text, eng, dur, err = generate(order_text, tag)
        if not text:
            rows.append((tag, eng, 0, 0, dur, err))
            continue
        try:
            if hasattr(mod, "parse_files"):
                passed, fails, errs = mod.score(mod.parse_files(text))
            else:
                passed, fails, errs = mod.score(mod.extract_code(text))
        except Exception as exc:                       # noqa: BLE001
            passed, fails, errs = 0, 0, [f"score error: {type(exc).__name__}: {exc}"]
        total = passed + fails if isinstance(fails, int) else passed
        rows.append((tag, eng, passed, total, dur, str(errs[:2])[:120]))
        tot_p += passed
        tot_n += total
    print(f"{'ชุด':<10}{'engine':<8}{'ผ่าน':>8}{'เวลา':>8}  หมายเหตุ")
    for tag, eng, passed, total, dur, note in rows:
        print(f"{tag:<10}{eng:<8}{passed:>4}/{total:<3}{dur:>6}s  {note if passed < total else ''}")
    print(f"รวม {tot_p}/{tot_n}" + (f" ({round(100*tot_p/tot_n)}%)" if tot_n else ""))
    log = SH / "bench" / "battery_remote.jsonl"
    log.parent.mkdir(parents=True, exist_ok=True)
    with log.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"ts": time.strftime("%Y-%m-%dT%H:%M:%S"), "rows": [
            dict(zip(("tag", "engine", "passed", "total", "sec", "note"), r)) for r in rows],
            "sum": [tot_p, tot_n]}, ensure_ascii=False) + "\n")
    return 0 if tot_n and tot_p == tot_n else 1


if __name__ == "__main__":
    sys.exit(main())
