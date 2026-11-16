#!/usr/bin/env python3
"""deep_team.py — ทีม DEEP-RESEARCH แบบครบวง (3 บท ทำงานต่อกัน)
  1) SEARCHER: exa MCP + parallel MCP ดึงแหล่งจริง (ไม่ต้องมีคีย์)
  2) WRITER  : RESEARCHER เขียนรายงานไทยจาก digest ที่ได้ (engine ตาม tier)
  3) CRITIC  : gate_text + sanitize + critic_run (ตัวเลขต้องมีใน digest)
usage:
  python3 bin/deep_team.py --q "คำถาม" [--provider parallel_mcp|exa_mcp] [--slug deep1]
"""
import argparse, datetime, json, os, pathlib, re, subprocess, sys, time

MAX_REWRITES = int(os.environ.get("MAX_REWRITES", "2"))   # จำนวนรอบเขียนใหม่สูงสุดเมื่อ critic ไม่ผ่าน

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import deep_research as dr  # ใช้ mcp_call ตัวเดิม (ทดสอบแล้วว่าใช้ได้)

SH = pathlib.Path("/shared") if pathlib.Path("/shared").is_dir() else pathlib.Path("/root/hermes_shared")
HOST_SH = "/root/hermes_shared"
HOST = "root@172.17.0.1"


def _one(provider, q):
    if provider == "exa_mcp":
        txt, sec = dr.mcp_call("https://mcp.exa.ai/mcp", "web_search_exa", {"query": q, "numResults": 8})
    else:
        txt, sec = dr.mcp_call("https://mcp.parallel.ai/mcp", "web_search",
                               {"objective": q, "search_queries": [q]})
    return txt, sec


def _normalize(pv, txt):
    """parallel_mcp คืน JSON ดิบ -> แปลงเป็นบล็อกอ่านได้ ไม่งั้น digest_trim จะตัดทิ้งจนเหลือแทบไม่มีข้อมูล
    (วัด 16 พ.ย.: JSON ดิบ 27,789 chars -> หลัง trim เหลือ 678 chars = 2%)"""
    if pv != "parallel_mcp":
        return txt
    try:
        d = json.loads(txt)
    except Exception:                      # noqa: BLE001
        return txt
    blocks = []
    for r in d.get("results") or []:
        ex = " ".join(r.get("excerpts") or []).strip()[:1200]
        blocks.append(f"[{r.get('title','')}]\nURL: {r.get('url','')}\nวันที่: {r.get('publish_date','')}\n{ex}")
    return "\n\n".join(blocks) if blocks else txt


def search(provider, q):
    """provider = exa_mcp | parallel_mcp | both (ค่าเริ่มต้น) — รวมผลจาก 2 แหล่งและตัด URL ซ้ำ"""
    provs = ["exa_mcp", "parallel_mcp"] if provider == "both" else [provider]
    parts, total_sec, all_urls = [], 0.0, set()
    for pv in provs:
        try:
            txt, sec = _one(pv, q)
        except Exception as e:            # noqa: BLE001 - ถ้าตัวหนึ่งล่ม ยังใช้ตัวที่เหลือ
            print(f"  ({pv} ล้ม: {str(e)[:60]})")
            continue
        total_sec = round(total_sec + sec, 2)
        if not txt:
            continue
        all_urls |= set(re.findall(r"https?://[^\s\"'\\)]+", txt))
        parts.append(f"### แหล่ง: {pv} ({sec}s)\n{_normalize(pv, txt)}")
    return "\n\n".join(parts), total_sec, sorted(all_urls)


def state_excerpt(cap=1200):
    """อ่าน Shared Context Log (≤cap ตัวอักษร) สำหรับฉีดเข้า brief ของ WRITER
    ต้นทุน: ~1200 ตัวอักษร ≈ 340 token ≈ $0.0001/งาน (ไม่ใช่ทั้ง log)"""
    f = SH / "bin" / "shared_state.py"
    if not f.is_file():
        return ""
    r = subprocess.run([sys.executable, str(f), "read", "--cap", str(cap)], capture_output=True, text=True)
    return (r.stdout or "").strip()


def state_add(slug, searcher, writer, cites, nums, status, note=""):
    f = SH / "bin" / "shared_state.py"
    if not f.is_file():
        return
    subprocess.run([sys.executable, str(f), "add", "--slug", slug, "--searcher", searcher,
                    "--writer", writer, "--cites", str(cites), "--nums", str(nums),
                    "--status", status, "--note", note], capture_output=True, text=True)


def write_brief(path, text):
    """เขียน brief + ต่อท้ายด้วย Shared Context Log (ทั้งรอบแรกและรอบเขียนใหม่)"""
    path.write_text(text, encoding="utf-8")
    st = state_excerpt()
    if st:
        with path.open("a", encoding="utf-8") as fh:
            fh.write("\n=== สถานะงานวิจัยล่าสุดของทีม (shared state · บริบทเท่านั้น ห้ามคัดตัวเลขจากส่วนนี้) ===\n")
            fh.write(st + "\n")


def host_run(brief, digest, out, timeout=600, retries=2):
    """เรียก research.py บน host ผ่าน host_exec · retry 1 ครั้งเมื่อสะพานหลุด
    (วัด 16 พ.ย.: เจอ BRIDGE-ERR 1 ครั้งจาก ssh ขาดกลางทาง แล้วรันซ้ำผ่าน)"""
    payload = json.dumps({"op": "run", "args": {"script": "research.py",
                                                "argv": [f"{HOST_SH}/tmp/{brief}", f"{HOST_SH}/tmp/{digest}", f"{HOST_SH}/research/{out}"]}})
    t0 = time.time()
    last = ("BRIDGE-ERR", "")
    d = None
    for attempt in range(retries):
        p = subprocess.run(["ssh", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=no", HOST, payload],
                           capture_output=True, text=True, timeout=timeout)
        try:
            d = json.loads(p.stdout.strip())
        except Exception:                                   # noqa: BLE001
            d = None
            last = ("PARSE-ERR", (p.stdout or p.stderr)[:160])
        if d is not None and d.get("ok") is not False:
            break
        if d is not None and str(d.get("error", "")).startswith(("script", "argv", "too many")):
            break                                           # คำขอผิดรูปแบบ retry ไม่ช่วย
        if attempt + 1 < retries:
            print(f"  [bridge] {last[0] if d is None else 'BRIDGE-ERR'} -> retry {attempt + 2}/{retries}", file=sys.stderr)
            time.sleep(2)
    dur = round(time.time() - t0, 1)
    if d is None:
        return dur, last[0], "", last[1]
    if d.get("ok") is False:
        # แยกให้ชัด: คำขอถูกปฏิเสธ (error) vs สคริปต์รันแล้ว exit != 0 (code/err)
        if d.get("error"):
            return dur, "BRIDGE-ERR", "", str(d.get("error"))[:160]
        return dur, "RUN-ERR", "", f"code={d.get('code')} {(str(d.get('err') or '') + ' ' + str(d.get('out') or '')).strip()[:200]}"
    o = d.get("out", "")
    eng = o.split("engine=")[1].split(",")[0] if "engine=" in o else "?"
    f = SH / "research" / out
    return dur, eng, (f.read_text(encoding="utf-8") if f.is_file() else ""), d.get("err", "")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--q", required=True)
    ap.add_argument("--provider", default="both", help="exa_mcp | parallel_mcp | both (default)")
    ap.add_argument("--slug", default="")
    a = ap.parse_args()
    slug = a.slug or f"deep_{datetime.datetime.now().strftime('%H%M%S')}"
    (SH / "tmp").mkdir(exist_ok=True)
    (SH / "research").mkdir(exist_ok=True)

    # --- 1) SEARCHER ---
    txt, sec, urls = search(a.provider, a.q)
    print(f"[1/3 SEARCHER] {a.provider}: {sec}s · {len(urls)} URLs · {len(txt)} chars")
    if not txt:
        print("FAIL: searcher ไม่ได้ข้อมูล")
        return 1
    digest = SH / "tmp" / f"{slug}.digest.md"
    digest.write_text(f"=== คำถาม ===\n{a.q}\n\n=== แหล่งข้อมูล ({a.provider}) ===\n{txt}\n", encoding="utf-8")

    # --- 1.5) TRIM: ตัด digest ให้เหลือเฉพาะส่วนที่เกี่ยว (ประหยัด token ขาเข้า ~70%)
    tr = subprocess.run([sys.executable, str(SH / "bin" / "digest_trim.py"), "--digest", str(digest),
                         "--q", a.q, "--cap", "12000"], capture_output=True, text=True)
    if tr.returncode == 0 and (SH / "tmp" / f"{slug}.digest.trim.md").is_file():
        digest = SH / "tmp" / f"{slug}.digest.trim.md"
        print("[1.5/3 TRIM] " + tr.stdout.strip().splitlines()[1])

    # --- 2) WRITER ---
    brief = SH / "tmp" / f"{slug}.brief.md"
    write_brief(brief,
        "เขียนรายงานวิจัยภาษาไทย 5 ส่วน: (1) สรุป 3 บรรทัด (2) ข้อค้นพบ 4 ข้อพร้อมตัวเลข "
        "(3) ตัวเลข/ราคา (4) ข้อจำกัด/ข้อขัดแย้ง (5) แหล่งอ้างอิง URL อย่างน้อย 3 แหล่ง "
        "ใช้เฉพาะข้อมูลใน digest ห้ามแต่งตัวเลข\n")
    dur, eng, body, err = host_run(brief.name, digest.name, f"{slug}.report.md")
    print(f"[2/3 WRITER] engine={eng} · {dur}s · {len(body)} chars")
    if not body:
        print("FAIL: writer ไม่ได้ผล:", err[:160])
        return 1

    # --- 3) CRITIC ---
    nums = {t.replace(",", "") for t in re.findall(r"\d+(?:[.,]\d+)*", digest.read_text(encoding="utf-8"))} | {"0", "1", "2", "3", "4", "5"}
    nf = SH / "research" / f"{slug}.nums.txt"
    nf.write_text(" ".join(sorted(nums)), encoding="utf-8")
    def check():
        """sanitize → gate_text → critic (ทำทุกครั้งหลังเขียน ไม่ว่าจะรอบแรกหรือรอบเขียนใหม่)"""
        subprocess.run([sys.executable, str(SH / "bin" / "sanitize.py"),
                        str(SH / "research" / f"{slug}.report.md"), "--write"],
                       capture_output=True, text=True)
        g = subprocess.run([sys.executable, str(SH / "bin" / "gate_text.py"), str(SH / "research" / f"{slug}.report.md")],
                           capture_output=True, text=True)
        c = subprocess.run([sys.executable, str(SH / "bin" / "critic_run.py"), str(SH / "research" / f"{slug}.report.md"),
                            "--nums-file", str(nf)], capture_output=True, text=True)
        return g, c

    STRICT = ("เขียนรายงานวิจัยภาษาไทย 5 ส่วน สั้นกระชับ: (1) สรุป 3 บรรทัด (2) ข้อค้นพบ 4 ข้อ "
              "(3) ตัวเลขที่พบ (คัดลอกตัวเลขจาก digest ตามเดิมเท่านั้น ห้ามคำนวณใหม่ ห้ามปัดเศษ ห้ามแปลงเป็นเปอร์เซ็นต์) "
              "(4) ข้อจำกัด (5) แหล่งอ้างอิง URL 3 แหล่งขึ้นไป "
              "ถ้าตัวเลขใดไม่ปรากฏใน digest ให้เขียนว่าไม่พบข้อมูล ห้ามเดา\n")

    gt, cr = check()
    rewrites = 0
    while '"verdict": "PASS"' not in cr.stdout and rewrites < MAX_REWRITES:
        rewrites += 1
        why = ("ตัวเลขที่ไม่มีในแหล่ง" if "number not allowed" in cr.stdout
               else "คำเปรียบเทียบ" if "comparative" in cr.stdout else "รูปแบบ/อักขระ")
        print(f"[3/3 CRITIC] ไม่ผ่าน ({why}) → เขียนใหม่รอบ {rewrites}/{MAX_REWRITES}")
        write_brief(brief, STRICT)
        dur2, eng2, body2, err2 = host_run(brief.name, digest.name, f"{slug}.report.md")
        if not body2:
            print("  เขียนใหม่ไม่ได้ผล:", str(err2)[:120])
            break
        eng = eng2 or eng
        gt, cr = check()
    verdict = "PASS" if '"verdict": "PASS"' in cr.stdout else "FAIL"
    print(f"[3/3 CRITIC] gate_text={gt.stdout.strip().split(':')[0]} · critic={verdict} · cites={len(urls)} · rewrite={rewrites}")

    log = (f"deep_team:{slug} search={a.provider} search_sec={sec} urls={len(urls)} engine={eng} "
           f"writer_sec={dur} critic={verdict} rewrite={rewrites}")
    subprocess.run([sys.executable, str(SH / "bin" / "order_log.py"), "add", "--slug", slug, "--seat", "RESEARCHER",
                    "--engine", eng, "--attempts", str(rewrites), "--tests", f"urls={len(urls)} critic={verdict}",
                    "--note", log], capture_output=True, text=True)
    state_add(slug, a.provider, eng, len(urls), len(nums), verdict, f"trim={len(digest.read_text(encoding='utf-8'))}chars")
    print(f"[files] research/{slug}.report.md · digest research/{slug}.nums.txt")
    return 0 if verdict == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
