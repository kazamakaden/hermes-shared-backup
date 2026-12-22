#!/usr/bin/env python3
"""Report real Hermes token spend from a state.db ledger.

Usage:
    python3 hermes_usage_report.py [path/to/state.db]

Defaults to ~/.hermes/state.db. Read-only; safe on a copied db.

Prints totals by model / task / day / session, per-session percentiles, and a re-price of the
same tokens at peak vs off-peak rates so the off-peak bias in `estimated_cost_usd` is visible.
Price the re-price columns from the provider's current card before quoting them.
"""
import collections
import datetime
import os
import sqlite3
import statistics
import sys

# Per 1M tokens: (cache-miss input, cache-hit input, output). DeepSeek flash card; edit to re-price
# a different model. Peak is exactly 2x off-peak.
RATES = {
    "off-peak": (0.15, 0.003, 0.60),
    "peak": (0.30, 0.006, 1.20),
}

QUERY = """
select session_id, model, task, api_call_count, input_tokens, output_tokens,
       cache_read_tokens, cache_write_tokens, reasoning_tokens, estimated_cost_usd,
       first_seen, last_seen
from session_model_usage
"""


def day_of(ts):
    if not ts:
        return "?"
    return datetime.datetime.fromtimestamp(ts, datetime.UTC).strftime("%Y-%m-%d")


def reprice(inp, cache_read, out, card):
    ci, ch, co = card
    return inp / 1e6 * ci + cache_read / 1e6 * ch + out / 1e6 * co


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/.hermes/state.db")
    if not os.path.exists(path):
        sys.exit(f"no such db: {path}")
    con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    rows = list(con.execute(QUERY))
    if not rows:
        sys.exit("session_model_usage is empty")

    def blank():
        return dict(calls=0, inp=0, out=0, cr=0, rt=0, cost=0.0)

    total, by_model, by_task, by_day = blank(), collections.defaultdict(blank), collections.defaultdict(blank), collections.defaultdict(blank)
    by_session = collections.defaultdict(blank)
    for sid, model, task, calls, inp, out, cr, cw, rt, cost, f, l in rows:
        for bucket in (total, by_model[model], by_task[task or "(main)"], by_day[day_of(l or f)], by_session[sid]):
            bucket["calls"] += calls
            bucket["inp"] += inp
            bucket["out"] += out
            bucket["cr"] += cr
            bucket["rt"] += rt
            bucket["cost"] += cost

    tokens = total["inp"] + total["cr"] + total["out"]
    print(f"db: {path}")
    print(f"calls={total['calls']:,}  input={total['inp']:,}  cache_read={total['cr']:,}  output={total['out']:,}  reasoning={total['rt']:,}")
    print(f"sessions={len(by_session)}  estimated_cost=${total['cost']:.4f}  raw_tokens={tokens:,}")
    if tokens:
        print(f"cache-hit ratio={total['cr'] / (total['cr'] + total['inp']) * 100:.1f}%  blended=${total['cost'] / tokens * 1e6:.4f}/1M tokens")
    print(f"off-peak reprice=${reprice(total['inp'], total['cr'], total['out'], RATES['off-peak']):.4f}")
    print(f"peak reprice    =${reprice(total['inp'], total['cr'], total['out'], RATES['peak']):.4f}   <-- real bill sits between these\n")

    def dump(title, mapping, key_fmt="{}"):
        print(f"== {title} ==")
        for key, v in sorted(mapping.items(), key=lambda kv: -kv[1]["cost"]):
            print(f"{key_fmt.format(key):<28} calls={v['calls']:5d} in={v['inp']:9d} cache={v['cr']:9d} out={v['out']:8d} ${v['cost']:.4f}")
        print()

    dump("by model", by_model)
    dump("by task", by_task)
    dump("by day (UTC, last_seen)", by_day)

    costs = sorted(v["cost"] for v in by_session.values())
    n = len(costs)
    if n:
        print("== per session (chat) ==")
        print(f"avg=${sum(costs) / n:.4f}  median=${statistics.median(costs):.4f}  p90=${costs[max(0, int(n * 0.9) - 1)]:.4f}  max=${costs[-1]:.4f}")
        print(f"buckets: <$0.01={sum(1 for c in costs if c < 0.01)}  $0.01-0.03={sum(1 for c in costs if 0.01 <= c < 0.03)}  $0.03-0.10={sum(1 for c in costs if 0.03 <= c < 0.10)}  >=$0.10={sum(1 for c in costs if c >= 0.10)}")


if __name__ == "__main__":
    main()
