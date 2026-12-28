#!/usr/bin/env python3
"""team_vs_single.py — เทียบ agent เดียว vs ทีมคุยกัน (PLANNER -> CRITIC -> WRITER) บนคำถามเดียวกัน
usage: python3 bin/team_vs_single.py "คำถาม" [--slug x]
วัด: เวลา · จำนวน call · ความยาว · แหล่งอ้างอิง · gate PASS
ทุก call ใช้ research.py บน host (engine=gemini ฟรี) ผ่าน bridge
"""
import argparse, json, os, pathlib, re, subprocess, sys, time

BASE = pathlib.Path(os.environ.get("TEAM_BASE") or ("/shared" if pathlib.Path("/shared/bin").is_dir() else "/root/hermes_shared"))
HOST = "root@172.17.0.1"
RES = BASE / "research"


def bridge(script, argv, timeout=300):
    payload = json.dumps({"op": "run", "args": {"script": script, "argv": argv}})
    t0 = time.time()
    pr = subprocess.run(["ssh", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=no", HOST, payload],
                        capture_output=True, text=True, timeout=timeout)
    return pr.stdout.strip(), round(time.time() - t0, 1)


def write(path, text):
    p = BASE / "research" / path
    p.write_text(text, encoding="utf-8")
    return f"/root/hermes_shared/research/{path}"


def stats(text):
    urls = len(set(re.findall(r"https?://[^\s\"'\\\\)\]]+", text)))
    return {"chars": len(text), "lines": len(text.splitlines()), "urls": urls}


def allowed_nums(digest_text):
    nums = set()
    for tok in re.findall(r"\d+(?:,\d{3})*(?:\.\d+)?", digest_text):
        c = tok.replace(",", "")
        if "." in c:
            c = c.rstrip("0").rstrip(".")
        nums.add(c or "0")
    nums.add("0")
    return " ".join(sorted(nums))


def gate(path, nums):
    pr = subprocess.run([sys.executable, str(BASE / "bin" / "check_output.py"), "--file", path, "--nums", nums],
                        capture_output=True, text=True)
    return "PASS" if pr.returncode == 0 else "FAIL"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("query")
    ap.add_argument("--slug", default="tv")
    ap.add_argument("--digest", default="", help="digest ที่มีอยู่แล้ว (ไม่ระบุ = ดึงใหม่ด้วย MCP)")
    a = ap.parse_args()

    slug = a.slug
    if a.digest:
        dpath = pathlib.Path(a.digest)
        digest = dpath.read_text(encoding="utf-8")
        host_digest = f"/root/hermes_shared/{dpath.relative_to(BASE)}" if BASE in dpath.parents else str(dpath)
    else:
        sys.path.insert(0, str(BASE / "bin"))
        import deep_research as dr
        txt, sec = dr.mcp_call("https://mcp.parallel.ai/mcp", "web_search",
                               {"objective": a.query, "search_queries": [a.query]})
        digest = f"# DIGEST — {a.query}\n\n{txt[:60000]}"
        host_digest = write(f"{slug}.digest.md", digest)

    nums = allowed_nums(digest)
    results = {}

    # ---------- ARM A: single ----------
    brief_a = write(f"{slug}.A.brief.md",
                    f"# BRIEF\nคำถาม: {a.query}\n\nงาน: เขียนรายงานตอบคำถามนี้จาก digest เท่านั้น ≤40 บรรทัด มี [url] ทุกข้ออ้าง\n"
                    f"CAP: ห้ามแต่งตัวเลข ห้ามคำเปรียบเทียบที่ไม่มีตัวเลขรองรับ\n")
    out, t = bridge("research.py", [brief_a, host_digest, f"/root/hermes_shared/research/{slug}.A.report.md"])
    time.sleep(1)
    ra = RES / f"{slug}.A.report.md"
    ta = ra.read_text(encoding="utf-8") if ra.exists() else ""
    results["single"] = {"calls": 1, "sec": t, **stats(ta), "gate": gate(str(ra), nums) if ta else "NOFILES"}

    # ---------- ARM B: team (planner -> critic -> writer) ----------
    t0 = time.time()
    brief_p = write(f"{slug}.B1.brief.md",
                    f"# BRIEF (PLANNER)\nคำถาม: {a.query}\n\nงาน: วางแผนตอบ 6 บรรทัด: ประเด็นที่ต้องตอบ / หลักฐานที่มีใน digest / จุดที่ยังขาด\n"
                    f"FORMAT: 6 บรรทัด ไม่มีคำนำ\n")
    _, tp = bridge("research.py", [brief_p, host_digest, f"/root/hermes_shared/research/{slug}.B1.plan.md"])
    plan = (RES / f"{slug}.B1.plan.md")
    plan_txt = plan.read_text(encoding="utf-8") if plan.exists() else ""
    host_digest2 = write(f"{slug}.B.digest.md", digest + "\n\n## แผนจาก PLANNER\n" + plan_txt[:3000])

    brief_c = write(f"{slug}.B2.brief.md",
                    f"# BRIEF (CRITIC)\nคำถาม: {a.query}\n\nงาน: ตรวจแผนและ digest — ระบุ 3 จุดที่ยังอ้างไม่ได้ + 3 ข้อที่ต้องระวัง\n"
                    f"FORMAT: ไม่เกิน 10 บรรทัด\n")
    _, tc = bridge("research.py", [brief_c, host_digest2, f"/root/hermes_shared/research/{slug}.B2.critic.md"])
    crit = (RES / f"{slug}.B2.critic.md")
    crit_txt = crit.read_text(encoding="utf-8") if crit.exists() else ""
    host_digest3 = write(f"{slug}.B3.digest.md",
                         digest + "\n\n## แผน PLANNER\n" + plan_txt[:2500] + "\n\n## ข้อท้วง CRITIC\n" + crit_txt[:2500])

    brief_w = write(f"{slug}.B3.brief.md",
                    f"# BRIEF (WRITER)\nคำถาม: {a.query}\n\nงาน: เขียนรายงานสุดท้าย ≤40 บรรทัด จาก digest+แผน+ข้อท้วง มี [url] ทุกข้ออ้าง\n"
                    f"CAP: ห้ามแต่งตัวเลข ห้ามคำเปรียบเทียบ\n")
    _, tw = bridge("research.py", [brief_w, host_digest3, f"/root/hermes_shared/research/{slug}.B.report.md"])
    rb = RES / f"{slug}.B.report.md"
    tb = rb.read_text(encoding="utf-8") if rb.exists() else ""
    results["team"] = {"calls": 3, "sec": round(time.time() - t0, 1), **stats(tb), "gate": gate(str(rb), nums) if tb else "NOFILES",
                       "steps": {"planner": tp, "critic": tc, "writer": tw}}

    print(json.dumps(results, ensure_ascii=False, indent=1))
    out = BASE / "growth" / "team_vs_single.json"
    out.write_text(json.dumps({"query": a.query, **results}, ensure_ascii=False, indent=1), encoding="utf-8")
    s, tm = results["single"], results["team"]
    print(f"\nsingle: {s['sec']}s · {s['chars']} chars · {s['urls']} แหล่ง · gate {s['gate']}")
    print(f"team  : {tm['sec']}s · {tm['chars']} chars · {tm['urls']} แหล่ง · gate {tm['gate']} · 3 call")
    if s["chars"] and tm["chars"]:
        print(f"team ใช้เวลา {tm['sec']/max(s['sec'],0.1):.2f}x และให้เนื้อหา {tm['chars']/s['chars']:.2f}x")
    return 0


if __name__ == "__main__":
    sys.exit(main())
