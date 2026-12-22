#!/usr/bin/env python3
"""coder_searcher.py — ให้ CODER (samba) คุยกับ SEARCHER (MCP ฟรี) จริง
usage: python3 bin/coder_searcher.py --task-file <task.md> [--slug cs1] [--maxq 3]

ลำดับการคุย (3 รอบ):
  R1 CODER  : อ่านโจทย์ -> เสนอคำค้น <=maxq ข้อ (JSON array)
  R2 SEARCHER: ยิง exa_mcp + parallel_mcp -> รวม/ตัดซ้ำ -> digest
  R3 CODER  : เขียนผลงานจาก digest เท่านั้น (ห้ามแต่งตัวเลข/API ที่ไม่มีใน digest)
Transcript: research/cs_<slug>.md
"""
import argparse, datetime, json, pathlib, re, sys, time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import deep_research as dr          # mcp_call() ที่ทดสอบแล้ว
from textcut import cut_lines        # ตัดที่ขอบบรรทัด + marker

SH = pathlib.Path("/shared") if pathlib.Path("/shared").is_dir() else pathlib.Path("/root/hermes_shared")
KEYF = SH / "kb" / "samba.key"
RULES = SH / "guides" / "ENGINE_RULES.md"
URL = "https://api.sambanova.ai/v1/chat/completions"
MODEL = "gpt-oss-120b"


def key():
    raw = KEYF.read_text(encoding="utf-8").strip().splitlines()[-1]
    return raw.split("=", 1)[1].strip() if "=" in raw else raw.strip()


ECHO = re.compile(r"^\s*(--\s*)?(ORDER|TYPE|TO|ROLE|WHY|JOB|INPUT|FACTS|DONE|FORMAT|CAP|REPORT)\s*:", re.I)
FENCE = re.compile(r"^\s*```.*$")


def clean(txt):
    """ตัด fence + บรรทัดที่ echo header ของ ORDER (samba ชอบลอก ORDER ลงในผลงาน)"""
    keep = [l for l in txt.splitlines() if not FENCE.match(l) and not ECHO.match(l)]
    return "\n".join(keep).strip()


def samba(prompt, maxtok=4000):
    import urllib.request
    pre = RULES.read_text(encoding="utf-8") if RULES.is_file() else ""
    body = json.dumps({"model": MODEL, "temperature": 0,
                       "messages": [{"role": "user", "content": f"<<<RULES\n{pre}\nRULES>>>\n\n{prompt}"}],
                       "max_tokens": maxtok}).encode()
    req = urllib.request.Request(URL, data=body,
                                 headers={"Authorization": "Bearer " + key(), "Content-Type": "application/json"})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=240) as r:
        d = json.loads(r.read())
    m = d["choices"][0]["message"]
    u = d.get("usage", {})
    return (m.get("content") or "").strip(), round(time.time() - t0, 1), u.get("prompt_tokens", 0), u.get("completion_tokens", 0)


def search(queries):
    """SEARCHER: yิง 2 MCP ฟรี + ตัด URL ซ้ำ"""
    seen, blocks, secs = set(), [], 0.0
    for q in queries:
        for url, tool, args in (
            ("https://mcp.exa.ai/mcp", "web_search_exa", {"query": q, "numResults": 6}),
            ("https://mcp.parallel.ai/mcp", "web_search", {"objective": q, "search_queries": [q]}),
        ):
            try:
                txt, sec = dr.mcp_call(url, tool, args)
            except Exception as exc:                      # noqa: BLE001
                txt, sec = "", 0.0
                print(f"  [SEARCHER] {tool} ERR {str(exc)[:80]}", file=sys.stderr)
            secs += sec
            for u in re.findall(r"https?://[^\s\"'\\)\]]+", txt):   # นับ URL ไม่ซ้ำ
                seen.add(u)
            if txt.strip():                                  # เก็บเนื้อหาเต็ม ไม่ใช่แค่บรรทัดที่มี URL
                blocks.append(f"[{tool}] {cut_lines(txt.strip(), 3000, kind='ของแหล่งนี้')}")
    return blocks, seen, round(secs, 2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--task-file", required=True)
    ap.add_argument("--slug", default="cs")
    ap.add_argument("--maxq", type=int, default=3)
    a = ap.parse_args()
    task = pathlib.Path(a.task_file).read_text(encoding="utf-8")
    lines = [f"# CODER(samba) <-> SEARCHER transcript — {a.slug}", f"- {datetime.datetime.now():%Y-%m-%d %H:%M}"]
    tot_in = tot_out = 0

    # R1 — CODER เสนอคำค้น
    p1 = (f"=== งาน ===\n{task}\n\n=== หน้าที่รอบนี้ ===\nเสนอคำค้นเว็บ {a.maxq} ข้อเพื่อหาข้อมูลที่จำเป็น "
          "ตอบเป็น JSON array ของสตริงเท่านั้น ห้ามมีข้อความอื่น")
    q_raw, d1, i1, o1 = samba(p1, 1200)
    tot_in += i1; tot_out += o1
    try:
        queries = json.loads(re.search(r"\[.*\]", q_raw, re.S).group(0))[: a.maxq]
    except Exception:                                     # noqa: BLE001
        queries = [task.splitlines()[0][:80]]
    lines += [f"\n## R1 CODER ขอค้น ({d1}s, {i1}/{o1} tok)", "```json", json.dumps(queries, ensure_ascii=False), "```"]

    # R2 — SEARCHER หาให้
    blocks, urls, sec = search(queries)
    digest = cut_lines("\n".join(blocks), 6000)
    lines += [f"\n## R2 SEARCHER ({sec}s, {len(urls)} URLs)", f"queries: {queries}", digest[:1200] + ("…" if len(digest) > 1200 else "")]

    # R3 — CODER เขียนผลงานจาก digest
    p3 = (f"=== งาน ===\n{task}\n\n=== ข้อมูลจาก SEARCHER (ใช้ได้เท่านั้น) ===\n{digest}\n\n"
          "เขียนผลงานตามงานข้างบนโดยอ้างอิงข้อมูลนี้เท่านั้น ห้ามแต่ง API หรือตัวเลขที่ไม่มีในข้อมูล "
          "ถ้าข้อมูลไม่พอ ให้เขียนว่าข้อมูลไม่พอ 1 บรรทัด")
    out, d3, i3, o3 = samba(p3, 4000)
    out = clean(out)
    tot_in += i3; tot_out += o3
    lines += [f"\n## R3 CODER ส่งงาน ({d3}s, {i3}/{o3} tok)", "```", out[:3000], "```"]

    cost = tot_in * 0.22 / 1e6 + tot_out * 0.59 / 1e6
    lines += ["\n## สรุป", f"- รอบ: 3 · MCP: exa+parallel · URLs: {len(urls)} · เวลารวม: {round(d1+sec+d3,1)}s",
              f"- token: เข้า {tot_in} / ออก {tot_out} · ต้นทุน ~${cost:.4f}"]
    out_f = SH / "research" / f"cs_{a.slug}.md"
    out_f.parent.mkdir(parents=True, exist_ok=True)
    out_f.write_text("\n".join(lines), encoding="utf-8")
    (SH / "research" / f"cs_{a.slug}.out.md").write_text(out, encoding="utf-8")
    print("\n".join(lines[-6:]))
    print(f"[file] {out_f}\n[artifact] {SH}/research/cs_{a.slug}.out.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
