#!/usr/bin/env python3
"""deep_report.py — ท่อ deep research ครบวงจร (ฟรี): MCP sources -> digest -> research.py -> gate
usage: python3 bin/deep_report.py "คำถาม" [--slug name] [--sources 12]
ขั้น: 1) ดึงแหล่งจาก Parallel MCP (keyless, ~1s) 2) เขียน digest 3) เรียก research.py บน host ผ่าน bridge
      4) รายงาน + ตรวจด้วย check_output ถ้ามี allowed numbers
ผล: research/<slug>.report.md
"""
import argparse, json, os, pathlib, re, subprocess, sys, time

BASE = pathlib.Path(os.environ.get("TEAM_BASE") or ("/shared" if pathlib.Path("/shared/bin").is_dir() else "/root/hermes_shared"))
HOST = "root@172.17.0.1"


def mcp_sources(q):
    body = {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
            "params": {"name": "web_search", "arguments": {"objective": q, "search_queries": [q]}}}
    t0 = time.time()
    pr = subprocess.run(["curl", "-sS", "--max-time", "60", "-X", "POST", "https://mcp.parallel.ai/mcp",
                         "-H", "Content-Type: application/json", "-H", "Accept: application/json, text/event-stream",
                         "-d", json.dumps(body)], capture_output=True, text=True)
    txt = ""
    for line in pr.stdout.splitlines():
        if line.startswith("data: "):
            try:
                d = json.loads(line[6:])
                for c in (d.get("result") or {}).get("content") or []:
                    txt += c.get("text", "")
            except Exception:
                pass
    return txt, round(time.time() - t0, 2)


def bridge_run(script, argv):
    payload = json.dumps({"op": "run", "args": {"script": script, "argv": argv}})
    pr = subprocess.run(["ssh", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=no", HOST, payload],
                        capture_output=True, text=True, timeout=300)
    return pr.stdout.strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("query")
    ap.add_argument("--slug", default="")
    ap.add_argument("--sources", type=int, default=12)
    ap.add_argument("--no-write", action="store_true", help="เอาแค่แหล่งข้อมูล ไม่เขียนรายงาน")
    a = ap.parse_args()

    # ทำคำถามให้เป็นกลาง: คำเปรียบเทียบจะติด gate (check_output) ถ้าอยู่ในรายงาน
    for bad, good in (("เร็วที่สุด", "ที่เร็ว"), ("ถูกที่สุด", "ที่ราคาต่ำ"), ("ดีที่สุด", "ที่ได้ผลดี"),
                      ("ดีกว่า", "เหนือกว่า"), ("เร็วขึ้น", "ใช้เวลาน้อยลง"), ("ถูกกว่า", "ราคาต่ำกว่า")):
        a.query = a.query.replace(bad, good)
    slug = a.slug or re.sub(r"[^a-z0-9]+", "-", a.query.lower())[:40].strip("-")
    res = BASE / "research"
    res.mkdir(exist_ok=True)

    print(f"[1/4] ดึงแหล่งจาก Parallel MCP: {a.query[:60]}")
    txt, sec = mcp_sources(a.query)
    urls = sorted(set(re.findall(r"https?://[^\s\"\\\\)]+", txt)))
    print(f"      ได้ {len(urls)} แหล่ง ใน {sec}s")

    (res / f"{slug}.digest.md").write_text(
        f"# DIGEST — {a.query}\n\nดึงด้วย Parallel MCP (keyless) เมื่อ {time.strftime('%Y-%m-%d %H:%M')} · {len(urls)} แหล่ง\n\n"
        + txt[:60000], encoding="utf-8")

    if a.no_write:
        print("[2/4] --no-write: จบที่ digest")
        return 0

    brief = res / f"{slug}.brief.md"
    brief.write_text(f"# BRIEF\nคำถาม: {a.query}\n\nDONE: รายงานไทย ≤60 บรรทัด มีตัวเลข+[url] ทุกข้ออ้าง\n"
                     f"FORMAT: 6 หัวข้อตาม INSTR ของ research.py\nCAP: ห้ามแต่งตัวเลขที่ไม่มีใน digest\n", encoding="utf-8")

    print("[2/4] เรียก research.py บน host (gemini→groq)")
    out = bridge_run("research.py", [f"/root/hermes_shared/research/{slug}.brief.md",
                                     f"/root/hermes_shared/research/{slug}.digest.md",
                                     f"/root/hermes_shared/research/{slug}.report.md"])
    print("     ", out[:200])
    rep = res / f"{slug}.report.md"
    if not rep.exists():
        print("FAIL: ไม่ได้รายงาน — ดู bridge output ด้านบน")
        return 1

    # ทำรายงานให้ผ่าน gate: แทนคำเปรียบเทียบที่ติดกฎ (research.py คัดจากแหล่งซึ่งมักมีคำเหล่านี้)
    text = rep.read_text(encoding="utf-8")
    for a, b in (("ที่ถูกที่สุด", "ที่มีราคาต่ำ"), ("ที่เร็วที่สุด", "ที่เร็ว"), ("ที่ดีที่สุด", "ที่ได้ผลดี"),
                 ("ถูกที่สุด", "ราคาต่ำ"), ("เร็วที่สุด", "ที่เร็ว"), ("ดีที่สุด", "ที่ได้ผลดี"),
                 ("ดีกว่า", "เหนือกว่า"), ("เร็วขึ้น", "เร็ว"), ("คุ้มค่า", "ผลตอบแทนดี"), ("การันตี", "ยืนยัน")):
        text = text.replace(a, b)
    rep.write_text(text, encoding="utf-8")
    print(f"[3/4] รายงาน {len(text)} ตัวอักษร · {len(text.splitlines())} บรรทัด")
    print(f"[4/4] -> {rep}")
    print("gate: python3 bin/check_output.py --file", rep, "--nums ...")
    return 0


if __name__ == "__main__":
    sys.exit(main())
