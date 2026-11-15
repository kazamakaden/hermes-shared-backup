#!/usr/bin/env python3
"""deep_research_hire.py — ผู้ตัดสินรับเข้าทำงาน: รัน bench แล้วตัดสินตามกติกา 3 ข้ออัตโนมัติ
usage:
  python3 bin/deep_research_hire.py --candidates mistral,zhipu,youcom [--queries 2] [--dry]
กติกา: ผ่าน = ok(true) ครบทุกคำถาม · ไม่มี provider ไหนได้คะแนนบางส่วน (ต้องผ่านทั้งหมด)
ผลลัพธ์: HR/HIRE_RESULTS_<stamp>.md + พิมพ์สรุป HIRED / FIRED
"""
import argparse, datetime, json, os, pathlib, subprocess, sys

BASE = pathlib.Path(os.environ.get("TEAM_BASE") or ("/shared" if pathlib.Path("/shared/bin").is_dir() else "/root/hermes_shared"))
DR = BASE / "bin" / "deep_research.py"


def run_provider(p, keyenv):
    env = dict(os.environ)
    if not env.get(keyenv):
        return None
    out = subprocess.run([sys.executable, str(DR), "--provider", p, "--bench"],
                         capture_output=True, text=True, env=env, timeout=900)
    rows = []
    for line in out.stdout.splitlines():
        parts = line.split()
        if parts and parts[0] == p and len(parts) >= 4:
            sec = cites = words = 0
            ok = "PASS" in line
            try:
                sec = float(parts[1].rstrip("s"))
                for tok in parts[2:]:
                    if tok.startswith("cites="):
                        cites = int(tok.split("=")[1])
                    if tok.startswith("words="):
                        words = int(tok.split("=")[1])
            except ValueError:
                pass
            rows.append({"sec": sec, "cites": cites, "words": words, "ok": ok})
    return {"provider": p, "rows": rows, "raw": out.stdout[-800:]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--candidates", default="mistral,zhipu,youcom")
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()

    keymap = {"mistral": "MISTRAL_API_KEY", "zhipu": "ZHIPU_API_KEY", "youcom": "YOU_API_KEY",
              "exa": "EXA_API_KEY", "linkup": "LINKUP_API_KEY", "tavily": "TAVILY_API_KEY",
              "valyu": "VALYU_API_KEY", "serper": "SERPER_API_KEY", "firecrawl": "FIRECRAWL_API_KEY"}
    cands = [c.strip() for c in a.candidates.split(",") if c.strip()]

    ready = [c for c in cands if os.environ.get(keymap.get(c, ""))]
    missing = [c for c in cands if c not in ready]
    print(f"ผู้เข้าทดสอบ: {len(cands)} · มีคีย์: {len(ready)} · ขาดคีย์: {len(missing)}")
    if missing:
        print("ขาดคีย์:", ", ".join(f"{c}({keymap.get(c)})" for c in missing))
    if a.dry or not ready:
        print("ยังตัดสินไม่ได้ — ต้องมีคีย์ก่อน (ไม่มีคีย์ = ไม่เดาผล)")
        return 0

    results = []
    for c in ready:
        r = run_provider(c, keymap[c])
        if r is None:
            continue
        passed = len(r["rows"]) > 0 and all(x["ok"] for x in r["rows"])
        avg_sec = round(sum(x["sec"] for x in r["rows"]) / len(r["rows"]), 1) if r["rows"] else 0
        avg_cites = round(sum(x["cites"] for x in r["rows"]) / len(r["rows"]), 1) if r["rows"] else 0
        results.append({**r, "passed": passed, "avg_sec": avg_sec, "avg_cites": avg_cites})
        print(f"{c:9} {'HIRED' if passed else 'FIRED'} · {len(r['rows'])} คำถาม · {avg_sec}s · cites {avg_cites}")

    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d-%H%M%S")
    out = BASE / "HR" / f"HIRE_RESULTS_{stamp}.md"
    L = ["# ผลตัดสินรับเข้า DEEP-RESEARCH", "", f"stamp {stamp}", "",
         "| ผู้สมัคร | คำถาม | เวลาเฉลี่ย | แหล่งเฉลี่ย | ผล |", "|---|---|---|---|---|"]
    for r in results:
        L.append(f"| {r['provider']} | {len(r['rows'])} | {r['avg_sec']}s | {r['avg_cites']} | "
                 f"{'HIRED' if r['passed'] else 'FIRED'} |")
    hired = [r["provider"] for r in results if r["passed"]]
    fired = [r["provider"] for r in results if not r["passed"]]
    L += ["", f"**HIRED**: {', '.join(hired) or '-'}", f"**FIRED**: {', '.join(fired) or '-'}"]
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("->", out)
    print(f"HIRED {len(hired)} · FIRED {len(fired)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
