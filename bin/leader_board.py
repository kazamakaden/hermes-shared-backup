import math
#!/usr/bin/env python3
"""leader_board.py — วิเคราะห์ผล Level 11-40 และตัดสิน "ผู้นำ" อย่างมีหลักการ
- คะแนนต่อ engine, full pass, เวลา, ความยาว
- เปรียบเทียบเป็นคู่ (paired by level) + bootstrap 95% CI (stdlib ล้วน)
- เกณฑ์: ผู้นำต้องมีส่วนต่างเฉลี่ย > 0 และ CI ล่าง > 0 (ไม่ใช่ความบังเอิญ)
usage: python3 bin/leader_board.py [path.json]
"""
import json, sys, random, statistics, pathlib, glob, math

random.seed(7)

def load(path=None):
    if path:
        return json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    files = sorted(glob.glob("/root/hermes_shared/logs/levels_11_40_*.json"))
    if not files:
        raise SystemExit("ยังไม่มีไฟล์ผลลัพธ์")
    return json.loads(pathlib.Path(files[-1]).read_text(encoding="utf-8"))

def by_engine(rows):
    d = {}
    for r in rows:
        d.setdefault(r["seat"], {})[r["level"]] = r
    return d

def sign_test(diffs):
    """two-sided exact sign test (เหมาะกับผลจับคู่และ n น้อยกว่า bootstrap)"""
    pos = sum(1 for d in diffs if d > 0)
    neg = sum(1 for d in diffs if d < 0)
    n = pos + neg
    if n == 0:
        return 1.0, pos, neg
    k = min(pos, neg)
    p = sum(math.comb(n, i) for i in range(k + 1)) / (2 ** n)
    return min(1.0, 2 * p), pos, neg

def bootstrap_ci(diffs, n=2000):
    if not diffs:
        return 0, 0
    means = []
    for _ in range(n):
        s = [random.choice(diffs) for _ in diffs]
        means.append(sum(s) / len(s))
    means.sort()
    return means[int(0.025 * n)], means[int(0.975 * n)]

def main():
    rows = load(sys.argv[1] if len(sys.argv) > 1 else None)
    eng = by_engine(rows)
    seats = sorted(eng, key=lambda s: -statistics.mean([x["pct"] for x in eng[s].values()]))
    print(f"runs={len(rows)} levels={len(eng[seats[0]])} engines={len(seats)}\n")
    print(f"{'Seat':16s} {'mean%':>6s} {'full':>6s} {'time':>7s} {'chars':>8s} {'pts/sec':>8s}")
    stats = {}
    for s in seats:
        rs = list(eng[s].values())
        mean = statistics.mean(x["pct"] for x in rs)
        full = sum(1 for x in rs if x["got"] == x["total"])
        tm = statistics.mean(x["wall"] for x in rs)
        ch = statistics.mean(x["chars"] for x in rs)
        stats[s] = {"mean": mean, "full": full, "n": len(rs), "time": tm, "chars": ch}
        print(f"{s:16s} {mean:6.1f} {full:3d}/{len(rs):<2d} {tm:6.1f}s {ch:8.0f} {sum(x['pct'] for x in rs)/sum(x['wall'] for x in rs):8.2f}")

    print("\n=== เปรียบเทียบเป็นคู่ (จับคู่ตาม level) ===")
    pairs = []
    for i, a in enumerate(seats):
        for b in seats[i + 1:]:
            common = sorted(set(eng[a]) & set(eng[b]))
            diffs = [eng[a][lv]["pct"] - eng[b][lv]["pct"] for lv in common]
            lo, hi = bootstrap_ci(diffs)
            wins = sum(1 for d in diffs if d > 0); losses = sum(1 for d in diffs if d < 0)
            sig = "มีนัยสำคัญ" if lo > 0 or hi < 0 else "ไม่มีนัยสำคัญ"
            pairs.append((a, b, statistics.mean(diffs), lo, hi, wins, losses, sig))
            print(f"{a:16s} vs {b:16s} diff={statistics.mean(diffs):+6.1f} pts  95%CI[{lo:+.1f},{hi:+.1f}]  {wins}W-{losses}L  -> {sig}")

    print("\n=== แยกตาม family ===")
    fams = sorted({r["fam"] for r in rows})
    print(f"{'Family':8s}" + "".join(f"{s:>16s}" for s in seats))
    for f in fams:
        line = f"{f:8s}"
        for s in seats:
            rs = [x for x in eng[s].values() if x["fam"] == f]
            line += f"{(statistics.mean(x['pct'] for x in rs) if rs else 0):15.0f}%"
        print(line)

    # ---------- verdict ----------
    print("\n=== คำตัดสิน ===")
    top = seats[0]
    if len(seats) < 2:
        print("มี engine เดียว — ไม่มีการเปรียบเทียบ")
        return
    diff = statistics.mean([eng[top][lv]["pct"] - eng[seats[1]][lv]["pct"] for lv in sorted(eng[top])])
    lo, hi = bootstrap_ci([eng[top][lv]["pct"] - eng[seats[1]][lv]["pct"] for lv in sorted(eng[top])])
    print(f"อันดับ 1: {top} ({stats[top]['mean']:.1f}%) · อันดับ 2: {seats[1]} ({stats[seats[1]]['mean']:.1f}%)")
    print(f"ส่วนต่าง {diff:+.1f} คะแนน · 95%CI [{lo:+.1f}, {hi:+.1f}]")
    p, w, l = sign_test([eng[top][lv]["pct"] - eng[seats[1]][lv]["pct"] for lv in sorted(eng[top])])
    print(f"sign test 2 ด้าน: {w}W-{l}L · p = {p:.4f}")
    # เกณฑ์ที่ผูกไว้: ต่าง >= 5 คะแนน และ sign test p < 0.05 และชนะอย่างน้อย 3 family
    fam_wins = 0
    for f in sorted({r["fam"] for r in rows}):
        a = [x["pct"] for x in eng[top].values() if x["fam"] == f]
        b = [x["pct"] for x in eng[seats[1]].values() if x["fam"] == f]
        if a and b and statistics.mean(a) > statistics.mean(b):
            fam_wins += 1
    print(f"ชนะใน family ที่ต่างกัน: {fam_wins} family")
    if diff >= 5 and p < 0.05 and fam_wins >= 3:
        print(f"→ ผู้นำ: **{top}** (ต่าง >= 5 คะแนน, p<0.05, ชนะหลาย family)")
    else:
        print("→ **ยังไม่มีผู้นำ** — ส่วนต่างยังไม่พอ/ไม่มีนัยสำคัญ/ชนะไม่พอ family (ตามเกณฑ์ที่ตั้งไว้)")

if __name__ == "__main__":
    main()
