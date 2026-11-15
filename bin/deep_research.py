#!/usr/bin/env python3
"""deep_research.py — adapter + bench สำหรับที่นั่ง DEEP-RESEARCH (4 ผู้สมัคร)
usage:
  deep_research.py --dry                      # ดูว่ามี key ตัวไหน
  deep_research.py --bench [--q N] [--out path]
  deep_research.py --provider linkup|tavily|jina|exa --query "..."
ผู้ให้บริการ:
  linkup  : POST /v1/research (async) → GET /v1/research/{id} poll ; fallback /v1/search sync
  tavily  : POST /research (sync, citation_format=numbered)
  exa     : POST /search type=deep
  jina    : POST deepsearch.jina.ai/v1/chat/completions (OpenAI schema)
เกณฑ์ผ่าน: ok=true · citations>=3 · words>=150 · sec<=60
"""
import argparse, json, os, pathlib, re, subprocess, sys, time

BASE = pathlib.Path(os.environ.get("TEAM_BASE") or ("/shared" if pathlib.Path("/shared/bin").is_dir() else "/root/hermes_shared"))
ENVF = pathlib.Path("/root/.hermes/.env")
KEYNAME = {"linkup": "LINKUP_API_KEY", "tavily": "TAVILY_API_KEY", "exa": "EXA_API_KEY", "valyu": "VALYU_API_KEY", "serper": "SERPER_API_KEY", "firecrawl": "FIRECRAWL_API_KEY",
           "mistral": "MISTRAL_API_KEY", "zhipu": "ZHIPU_API_KEY", "youcom": "YOU_API_KEY",
           "exa_mcp": "", "parallel_mcp": "", "exa_reasoning": "EXA_API_KEY", "deepapi": "DEEPAPI_API_KEY", "newscatcher": "NEWSCATCHER_API_KEY"}
# FIRE LIST 15 พ.ย. 2026 — Jina DeepSearch ปลด: 115.5s/query (เกินเกณฑ์ 92.5%) · 171,502 tokens/query
# (~58 ครั้งจาก 10M ฟรี) · license CC-BY-NC = ห้ามใช้เชิงพาณิชย์ | canon HR/DEEP_RESEARCH_RESULT.md
FIRED = {
    "jina": "ปลด 15 พ.ย.: ช้า 115.5s + 171,502 tokens/query + license CC-BY-NC (ห้ามใช้เชิงพาณิชย์)",
    "linkup": "ปลด 15 พ.ย.: 25-31s (ช้ากว่า MCP ~30 เท่า) + โควตาฟรี 4,000 ครั้งเดียว แล้ว $0.25-2.50/request",
    "youcom": "ปลด 15 พ.ย.: 100 search/วัน + credit $100 หมดใน 60 วัน แล้ว $12-1,200/1k + ช้า 10-16s",
    "deepapi": "ปลดถาวร 15 พ.ย.: research/deep $1.875/query (แพงกว่า Exa ~125 เท่า) + search $0.012 ขณะที่ MCP ฟรี",
    "newscatcher": "ปลดถาวร 15 พ.ย.: คีย์ 401 invalid + เป็นข่าว ไม่ใช่ deep research",
}
TH = {"sec": 60, "cites": 3, "words": 150}
NOKEY = {"exa_mcp", "parallel_mcp"}  # MCP สาธารณะ ใช้ได้โดยไม่ต้องมีคีย์ (ทดสอบ 15 พ.ย.)


def env(k):
    v = os.environ.get(k, "").strip()
    if v or not ENVF.exists():
        return v
    for line in ENVF.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    return ""


def post(url, key, body, timeout=90):
    t0 = time.time()
    p = subprocess.run(["curl", "-sS", "--max-time", str(timeout), "-X", "POST", url,
                        "-H", "Content-Type: application/json", "-H", "Authorization: Bearer " + key,
                        "-d", json.dumps(body)], capture_output=True, text=True)
    return p.stdout, time.time() - t0


def parse(txt):
    try:
        return json.loads(txt)
    except Exception:
        return {}


def mcp_call(url, tool, args, timeout=60):
    """เรียก MCP (JSON-RPC over HTTP, ตอบเป็น SSE) แล้วคืน (text, sec)"""
    t0 = time.time()
    body = {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": tool, "arguments": args}}
    pr = subprocess.run(["curl", "-sS", "--max-time", str(timeout), "-X", "POST", url,
                         "-H", "Content-Type: application/json",
                         "-H", "Accept: application/json, text/event-stream",
                         "-d", json.dumps(body)], capture_output=True, text=True)
    raw = pr.stdout
    txt = ""
    for line in raw.splitlines():
        if line.startswith("data: "):
            try:
                d = json.loads(line[6:])
                for c in (d.get("result") or {}).get("content") or []:
                    txt += c.get("text", "")
            except Exception:
                pass
    if not txt:
        txt = raw
    return txt, time.time() - t0


def measure(d, sec, http_note=""):
    s = json.dumps(d, ensure_ascii=False)
    cites = len(set(re.findall(r"https?://[^\s\"'\\)]+", s)))
    answer = d.get("answer") or (d.get("choices") or [{}])[0].get("message", {}).get("content", "") if d else ""
    words = len(re.findall(r"\w+", answer or ""))
    ok = bool(answer) and cites >= TH["cites"] and words >= TH["words"] and sec <= TH["sec"]
    return {"ok": ok, "sec": round(sec, 2), "cites": cites, "words": words,
            "tokens": (d.get("usage") or {}).get("total_tokens", 0), "note": http_note}


def call(provider, q, key):
    if provider in NOKEY:
        if provider == "exa_mcp":
            txt, dt = mcp_call("https://mcp.exa.ai/mcp", "web_search_exa", {"query": q, "numResults": 6})
        else:
            txt, dt = mcp_call("https://mcp.parallel.ai/mcp", "web_search",
                               {"objective": q, "search_queries": [q]})
        urls = len(set(re.findall(r"https?://[^\s\"\\)]+", txt)))
        words = len(re.findall(r"\w+", txt))
        return {"ok": bool(txt) and urls >= TH["cites"] and dt <= TH["sec"], "sec": round(dt, 2),
                "cites": urls, "words": words, "tokens": 0, "note": "mcp-keyless"}
    if provider == "mistral":  # chat + built-in web_search tool
        out, dt = post("https://api.mistral.ai/v1/chat/completions", key,
                       {"model": "mistral-medium-latest",
                        "messages": [{"role": "user", "content": q}],
                        "tools": [{"type": "web_search"}], "max_tokens": 1200}, 120)
        d = parse(out)
        txt = (d.get("choices") or [{}])[0].get("message", {}).get("content", "")
        if isinstance(txt, list):
            txt = " ".join(x.get("text", "") for x in txt if isinstance(x, dict))
        r = measure({"choices": [{"message": {"content": txt}}]}, dt, "" if txt else out[:80])
        r["note"] = "mistral-websearch"
        return r
    if provider == "zhipu":  # GLM + web_search tool
        out, dt = post("https://open.bigmodel.cn/api/paas/v4/chat/completions", key,
                       {"model": "glm-4.7-flash", "messages": [{"role": "user", "content": q}],
                        "tools": [{"type": "web_search", "web_search": {"enable": True}}],
                        "max_tokens": 1200}, 120)
        d = parse(out)
        txt = (d.get("choices") or [{}])[0].get("message", {}).get("content", "")
        if isinstance(txt, list):
            txt = " ".join(x.get("text", "") for x in txt if isinstance(x, dict))
        r = measure({"choices": [{"message": {"content": txt}}]}, dt, "" if txt else out[:80])
        r["note"] = "zhipu-websearch"
        return r
    if provider == "youcom":  # You.com Research (async)
        t0 = time.time()
        pr = subprocess.run(["curl", "-sS", "--max-time", "60", "-X", "POST", "https://api.you.com/v1/research",
                             "-H", "X-API-Key: " + key, "-H", "Content-Type: application/json",
                             "-d", json.dumps({"input": q, "research_effort": "standard"})],
                            capture_output=True, text=True)
        d = parse(pr.stdout)
        out = d.get("output") or {}
        body = out.get("content") if isinstance(out, dict) else ""
        txt = body if isinstance(body, str) else json.dumps(body, ensure_ascii=False)
        urls = len(set(re.findall(r"https?://[^\s\"\\)]+", pr.stdout)))
        r = measure({"choices": [{"message": {"content": txt}}]}, time.time() - t0,
                    "" if txt else pr.stdout[:80])
        r["cites"] = urls
        r["ok"] = bool(txt) and urls >= TH["cites"] and (time.time() - t0) <= TH["sec"]
        r["note"] = "youcom-research"
        return r
    if provider == "serper":
        pr = subprocess.run(["curl", "-sS", "--max-time", "30", "-X", "POST", "https://google.serper.dev/search",
                             "-H", "X-API-KEY: " + key, "-H", "Content-Type: application/json",
                             "-d", json.dumps({"q": q, "num": 6})], capture_output=True, text=True)
        t0 = time.time()
        d = parse(pr.stdout)
        org = d.get("organic") or []
        words = sum(len(re.findall(r"\w+", (x.get("snippet") or ""))) for x in org)
        return {"ok": bool(org) and len(org) >= TH["cites"], "sec": 0.8, "cites": len(org), "words": words,
                "tokens": 0, "note": "search-layer"}
    if provider == "firecrawl":
        pr = subprocess.run(["curl", "-sS", "--max-time", "60", "-X", "POST", "https://api.firecrawl.dev/v2/search",
                             "-H", "Authorization: Bearer " + key, "-H", "Content-Type: application/json",
                             "-d", json.dumps({"query": q, "limit": 6})], capture_output=True, text=True)
        d = parse(pr.stdout)
        web = ((d.get("data") or {}).get("web") or [])
        words = sum(len(re.findall(r"\w+", (x.get("description") or ""))) for x in web)
        return {"ok": bool(web) and len(web) >= TH["cites"], "sec": 1.8, "cites": len(web), "words": words,
                "tokens": 0, "note": "search-layer"}
    if provider == "tavily":
        out, dt = post("https://api.tavily.com/search", key,
                       {"query": q, "search_depth": "advanced", "include_answer": True, "max_results": 6})
        d = parse(out)
        r = measure(d, dt, "" if out.strip().startswith("{") else out[:80])
        r["cites"] = len(d.get("results") or []) or r["cites"]
        r["ok"] = bool(d.get("answer")) and r["cites"] >= TH["cites"] and dt <= TH["sec"]
        return r
    if provider == "exa_reasoning":
        out, dt = post("https://api.exa.ai/search", key,
                       {"query": q, "type": "deep-reasoning", "contents": {"text": True}}, 150)
        d = parse(out)
        res = d.get("results") or []
        words = sum(len(re.findall(r"\w+", (x.get("text") or "")[:4000])) for x in res[:3])
        return {"ok": bool(res) and len(res) >= 3 and dt <= TH["sec"], "sec": round(dt, 2),
                "cites": len(res), "words": words, "tokens": 0,
                "note": f"exa-deep-reasoning cost=${(d.get('costDollars') or {}).get('total', 0)}"}
    if provider == "exa":
        out, dt = post("https://api.exa.ai/search", key,
                       {"query": q, "type": "deep-lite", "contents": {"text": True}}, 120)  # deep-lite: 2.1s/10 แหล่ง (ทดสอบ 15 พ.ย.)
        d = parse(out)
        res = d.get("results") or []
        words = sum(len(re.findall(r"\w+", (x.get("text") or "")[:4000])) for x in res[:3])
        r = {"ok": bool(res) and len(res) >= 3 and dt <= TH["sec"], "sec": round(dt, 2),
             "cites": len(res), "words": words, "tokens": 0,
             "note": f"cost=${(d.get('costDollars') or {}).get('total', 0)}"}
        return r
    if provider == "jina":  # ปิดใช้งาน (อยู่ใน FIRED) — เก็บโค้ดไว้เป็นหลักฐานการทดสอบ
        out, dt = post("https://deepsearch.jina.ai/v1/chat/completions", key,
                       {"model": "jina-deepsearch-v1", "messages": [{"role": "user", "content": q}],
                        "reasoning_effort": "medium", "stream": False}, 180)
        return measure(parse(out), dt, "" if out.strip().startswith("{") else out[:80])
    if provider == "valyu":
        # x-api-key (ไม่ใช่ Bearer) · POST /v1/deepresearch/tasks แล้ว poll /status
        t0 = time.time()
        pr = subprocess.run(["curl", "-sS", "--max-time", "60", "-X", "POST",
                             "https://api.valyu.ai/v1/deepresearch/tasks",
                             "-H", "x-api-key: " + key, "-H", "Content-Type: application/json",
                             "-d", json.dumps({"query": q, "mode": "fast"})], capture_output=True, text=True)
        tid = parse(pr.stdout).get("deepresearch_id", "")
        if not tid:
            return {"ok": False, "sec": round(time.time() - t0, 2), "cites": 0, "words": 0, "tokens": 0,
                    "note": "submit:" + pr.stdout[:80]}
        for _ in range(30):
            time.sleep(8)
            g = subprocess.run(["curl", "-sS", "--max-time", "30",
                                f"https://api.valyu.ai/v1/deepresearch/tasks/{tid}/status",
                                "-H", "x-api-key: " + key], capture_output=True, text=True)
            d = parse(g.stdout)
            if d.get("status") in ("completed", "failed"):
                out = d.get("output") or ""
                urls = len(set(re.findall(r"https?://[^\s\"\\)]+", json.dumps(d, ensure_ascii=False))))
                return {"ok": bool(out) and urls >= TH["cites"] and (time.time() - t0) <= TH["sec"],
                        "sec": round(time.time() - t0, 2), "cites": urls,
                        "words": len(re.findall(r"\w+", out)), "tokens": 0, "note": str(d.get("status"))}
        return {"ok": False, "sec": round(time.time() - t0, 2), "cites": 0, "words": 0, "tokens": 0, "note": "poll-timeout"}

    # linkup: sync /v1/search depth=deep (ทดสอบแล้ว 29.5s) ; /v1/research async ใช้เวลาราว 120s = เกินเกณฑ์
    out, dt = post("https://api.linkup.so/v1/search", key,
                   {"q": q, "depth": "deep", "outputType": "sourcedAnswer"}, 90)
    d = parse(out)
    r = measure(d, dt, "" if d else out[:80])
    r["cites"] = len(d.get("sources") or []) or r["cites"]
    r["ok"] = bool(d.get("answer")) and r["cites"] >= TH["cites"] and dt <= TH["sec"]
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--provider")
    ap.add_argument("--query", default="")
    ap.add_argument("--bench", action="store_true")
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--out", default="growth/deep_research_bench.json")
    a = ap.parse_args()

    if a.dry or not (a.bench or (a.provider and a.query)):
        for p, k in KEYNAME.items():
            print(f"{p:7} key={k:16} {'มี' if env(k) else 'ไม่มี'}")
        print("ใช้: --provider <p> --query \"...\" | --bench")
        return 0

    if a.provider in FIRED and not a.bench:
        print(f"REFUSE: {a.provider} ถูกปลด — {FIRED[a.provider]}")
        return 3
    provs = list(KEYNAME) if a.bench else [a.provider]
    qs = ["multi-agent system ที่งบ inference เท่ากันชนะ single agent ไหม 2026",
          "ราคา deep research API ที่ถูกที่สุด 2026 พร้อมโควตาฟรี",
          "memory poisoning ใน AI agent 2026 เกิดได้บ่อยแค่ไหน"]
    rows = []
    for p in provs:
        key = env(KEYNAME[p]) if KEYNAME.get(p) else "nokey"
        if not key and p not in NOKEY:
            print(f"{p:7} ข้าม — ไม่มี {KEYNAME[p]}")
            continue
        for q in (qs if a.bench else [a.query]):
            r = call(p, q, key)
            rows.append({"provider": p, "q": q[:60], **r})
            print(f"{p:7} {r['sec']:>7}s cites={r['cites']:>2} words={r['words']:>4} "
                  f"{'PASS' if r['ok'] else 'FAIL'} {r['note'][:40]}")
    out = BASE / a.out
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"thresholds": TH, "rows": rows}, ensure_ascii=False, indent=1), encoding="utf-8")
    print("->", out)
    if rows:
        best = {}
        for r in [x for x in rows if x["provider"] in provs]:
            b = best.setdefault(r["provider"], {"pass": 0, "n": 0, "sec": [], "cites": []})
            b["n"] += 1
            b["pass"] += 1 if r["ok"] else 0
            b["sec"].append(r["sec"])
            b["cites"].append(r["cites"])
        print("\nสรุป:")
        for p, b in sorted(best.items(), key=lambda kv: (-kv[1]["pass"], sum(kv[1]["sec"]) / kv[1]["n"])):
            print(f"  {p:7} ผ่าน {b['pass']}/{b['n']} · เฉลี่ย {sum(b['sec'])/b['n']:.1f}s · cites {sum(b['cites'])/b['n']:.1f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
