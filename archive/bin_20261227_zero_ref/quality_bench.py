#!/usr/bin/env python3
"""quality_bench.py — วัด "คุณภาพแหล่ง" แบบ deterministic (ไม่ต้องมีคนให้คะแนน)
usage: python3 bin/quality_bench.py [--providers parallel_mcp,exa_mcp] [--n 10]
ตัวชี้วัดต่อคำถาม: จำนวนแหล่ง · โดเมนไม่ซ้ำ · %URL ที่ตอบ 200 · %ชื่อเรื่องตรงคำค้น · เวลา
สรุป: คะแนนคุณภาพ = ค่าเฉลี่ยของ (โดเมน/แหล่ง, %ตรงคำ, %มีชีวิต) × 100
"""
import argparse, json, os, pathlib, re, statistics as st, subprocess, sys, time

BASE = pathlib.Path(os.environ.get("TEAM_BASE") or ("/shared" if pathlib.Path("/shared/bin").is_dir() else "/root/hermes_shared"))
DR = BASE / "bin" / "deep_research.py"
QUERIES = [
    "multi-agent vs single agent at equal inference budget 2026",
    "memory poisoning in AI agents 2026",
    "cheapest deep research API with free tier 2026",
    "context engineering for agents traces evals 2026",
    "LLM routing cost reduction cascade 2026",
    "agent supervision liveness vs progress 2026",
    "open-weight model gap to frontier 2026",
    "embedding retrieval vs long context accuracy 2026",
    "prompt injection via tool output agent 2026",
    "orchestration failure modes multi-agent systems 2026",
]


def urls_from(text):
    return sorted(set(re.findall(r"https?://[^\s\"'\\\\)\]]+", text)))


def alive(u):
    p = subprocess.run(["curl", "-sS", "-o", "/dev/null", "-w", "%{http_code}", "-m", "8", "-L", u],
                       capture_output=True, text=True)
    return p.stdout.strip().startswith("2") or p.stdout.strip().startswith("3")


def run(provider, q):
    sys.path.insert(0, str(DR.parent))
    import deep_research as dr
    t0 = time.time()
    if provider == "exa_mcp":
        txt, dt = dr.mcp_call("https://mcp.exa.ai/mcp", "web_search_exa", {"query": q, "numResults": 6})
    elif provider == "parallel_mcp":
        txt, dt = dr.mcp_call("https://mcp.parallel.ai/mcp", "web_search", {"objective": q, "search_queries": [q]})
    else:
        txt, dt = dr.mcp_call("https://mcp.exa.ai/mcp", "web_search_exa", {"query": q, "numResults": 6})
    urls = urls_from(txt)
    doms = {re.sub(r"^https?://", "", u).split("/")[0] for u in urls}
    # keyword match: คำสำคัญจากคำถาม (คำที่ >=5 ตัวอักษร)
    kws = [w for w in re.findall(r"[a-zA-Z]{5,}", q.lower())]
    hit = sum(1 for u in urls if any(k in u.lower() for k in kws)) if urls else 0
    sample = urls[:5]
    live = sum(1 for u in sample if alive(u)) if sample else 0
    return {"provider": provider, "q": q[:40], "sec": round(dt, 2), "urls": len(urls),
            "domains": len(doms), "kw_hit": hit, "live": live, "live_n": len(sample),
            "ok": len(urls) >= 3}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--providers", default="parallel_mcp,exa_mcp")
    ap.add_argument("--n", type=int, default=10)
    a = ap.parse_args()
    provs = [p.strip() for p in a.providers.split(",") if p.strip()]

    rows = []
    for p in provs:
        for q in QUERIES[:a.n]:
            r = run(p, q)
            rows.append(r)
            print(f"{p:12} urls={r['urls']:>2} dom={r['domains']:>2} kw={r['kw_hit']:>2} "
                  f"live={r['live']}/{r['live_n']} {r['sec']:>6}s")

    print("\n=== สรุปต่อผู้ให้บริการ")
    summary = {}
    for p in provs:
        rs = [r for r in rows if r["provider"] == p]
        if not rs:
            continue
        urls = st.mean(r["urls"] for r in rs)
        doms = st.mean(r["domains"] for r in rs)
        kw = st.mean(r["kw_hit"] / max(r["urls"], 1) for r in rs) * 100
        live = st.mean(r["live"] / max(r["live_n"], 1) for r in rs) * 100
        sec = st.mean(r["sec"] for r in rs)
        score = round((min(doms / max(urls, 1), 1) * 40 + kw * 0.3 + live * 0.3), 1)
        summary[p] = {"urls": round(urls, 1), "domains": round(doms, 1), "kw%": round(kw, 1),
                      "live%": round(live, 1), "sec": round(sec, 2), "score": score}
        print(f"{p:12} urls {urls:.1f} · dom {doms:.1f} · ตรงคำ {kw:.0f}% · มีชีวิต {live:.0f}% · {sec:.2f}s · score {score}")

    out = BASE / "growth" / "quality_bench.json"
    out.write_text(json.dumps({"rows": rows, "summary": summary}, ensure_ascii=False, indent=1), encoding="utf-8")
    print("->", out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
