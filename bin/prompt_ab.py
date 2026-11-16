#!/usr/bin/env python3
"""prompt_ab.py — A/B 3 สูตร prompt บนงานเดียวกัน (โจทย์ parse_duration) วัดด้วยโค้ด ไม่ใช่ความเห็น
สูตร: A=spec เต็ม (load_manual full) · B=COMPACT_RULES · C=manual minimal
usage: python3 bin/prompt_ab.py [--rounds 1]
ผล: ตาราง ผ่าน/12 · ขนาด prompt · เวลา · ต้นทุน $0 (engine ฟรีผ่าน bridge)
"""
import argparse, importlib.util, json, pathlib, subprocess, sys, time

SH = pathlib.Path("/shared") if pathlib.Path("/shared").is_dir() else pathlib.Path("/root/hermes_shared")
HOST_SH = "/root/hermes_shared"
HOST = "root@172.17.0.1"


def load(name):
    spec = importlib.util.spec_from_file_location(name, str(SH / "bin" / f"{name}.py"))
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod


def variants(order_text, manual):
    compact = (SH / "spec" / "COMPACT_RULES.md").read_text(encoding="utf-8")
    return [
        ("full", manual.load_manual("python") + "\n\n" + order_text),
        ("compact", compact + "\n\n" + order_text),
        ("minimal", manual.load_manual("", mode="minimal") + "\n\n" + order_text),
    ]


def run(prompt, tag):
    brief = SH / "tmp" / f"ab_{tag}.brief.md"
    digest = SH / "tmp" / f"ab_{tag}.digest.md"
    out = SH / "tmp" / f"ab_{tag}.out.md"
    brief.write_text("CODE_TASK:\n" + prompt, encoding="utf-8")
    digest.write_text("ไม่มีข้อมูลเพิ่ม\n", encoding="utf-8")
    if out.exists():
        out.unlink()
    payload = json.dumps({"op": "run", "args": {"script": "research.py", "argv": [
        f"{HOST_SH}/tmp/{brief.name}", f"{HOST_SH}/tmp/{digest.name}", f"{HOST_SH}/tmp/{out.name}"]}})
    t0 = time.time()
    p = subprocess.run(["ssh", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=no", HOST, payload],
                       capture_output=True, text=True, timeout=900)
    dur = round(time.time() - t0, 1)
    body = out.read_text(encoding="utf-8") if out.is_file() else ""
    eng = (p.stdout or "").split("engine=")[1].split(",")[0] if "engine=" in (p.stdout or "") else "?"
    return body, eng, dur


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rounds", type=int, default=1)
    a = ap.parse_args()
    ft, manual = load("fight_test"), load("manual")
    order = (SH / "orders" / "fight-parse-duration.md").read_text(encoding="utf-8")
    rows = []
    for r in range(a.rounds):
        for tag, prompt in variants(order, manual):
            body, eng, dur = run(prompt, f"{tag}{r}")
            passed, fails, errs = ft.score(ft.extract_code(body))
            rows.append(dict(variant=tag, engine=eng, ok=passed, total=passed + fails if isinstance(fails, int) else 12,
                             prompt_chars=len(prompt), prompt_tok=round(len(prompt) / 4), sec=dur, errs=errs[:1]))
            print(f"  [{tag:<7}] {passed}/{12} · prompt {len(prompt)} chars (~{round(len(prompt)/4)} tok) · {dur}s · {eng}")
    log = SH / "bench" / "prompt_ab.jsonl"
    log.parent.mkdir(parents=True, exist_ok=True)
    with log.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"ts": time.strftime("%Y-%m-%dT%H:%M:%S"), "rows": rows}, ensure_ascii=False) + "\n")
    best = max(rows, key=lambda x: (x["ok"], -x["prompt_tok"]))
    print(f"สรุป: สูตรที่ดีสุดคือ {best['variant']} ({best['ok']}/{best['total']}, ~{best['prompt_tok']} tok)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
