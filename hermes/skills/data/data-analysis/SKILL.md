---
name: data-analysis
description: "Profile, clean, and chart CSV/Excel data."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [pandas, duckdb, csv, excel, statistics, charts, matplotlib, analysis]
---

# Data Analysis

Turn a file of rows into an answer someone can act on. Load, profile, clean,
analyse, visualise, report — and show the numbers behind every claim.

## When to Use

- CSV / TSV / Excel / JSON / Parquet needs summarising, joining, or charting.
- "Which segment grew?", "is this difference real?", "find the anomalies".
- A spreadsheet has to become a chart, a table, or a written finding.

## Reading numbers off a screen photo

When the data arrives as a phone photo of a monitor (Facebook/Meta dashboard, ad manager, bank app, POS) rather than a file, the numbers are still analysable — but only if you extract them at the original resolution instead of eyeballing the thumbnail.

1. `Image.open(p).size` for the real dimensions; the image you were shown is a downscaled render, so **every crop you plan in thumbnail coordinates must be multiplied by `real_width / shown_width`**. Cropping with thumbnail numbers at original scale lands on the wrong text and wastes calls.
2. Read `vision_analyze(..., region=[x1,y1,x2,y2])` per metric block (big number + % + its Thai/English label) using original-image coordinates; the region crop keeps full resolution.
3. Only when a label is still soft, upscale the crop yourself: `crop.resize((w*4, h*4), Image.LANCZOS)` + `ImageEnhance.Contrast(c).enhance(2.2)` in greyscale, save PNG, read that.
4. Photo-of-monitor artifacts (moiré, glare, motion blur) destroy small type. State which labels stayed unreadable and ask for a real screenshot; **never guess a label** from context — a "followers" metric misread as "views" inverts the whole finding.
5. Interpret before praising: a four-digit or four-plus-digit percentage growth (e.g. `↑4,527%`) is a single viral item, not compounding organic growth. Find the peak day on the chart, then check the conversion metric before drawing conclusions.

Full recipe with the PIL snippet and a worked read of a Meta profile-insights screen: `references/screen-photo-metrics.md`.

## Setup

```bash
python3 -m pip install pandas matplotlib duckdb openpyxl
```

## Workflow

### 1. Profile before touching anything

```bash
python3 scripts/profile.py data.csv
```

That prints rows, columns, dtypes, null %, unique counts, min/max, and duplicate
rows. Read it before writing analysis code — most wrong answers come from a
column that is text where it looks numeric, or a date in two formats.

### 2. Load deliberately

```python
import pandas as pd
df = pd.read_csv("data.csv", dtype={"zip": "string"}, parse_dates=["date"],
                 na_values=["", "NA", "N/A", "null", "-"])
```

- Pin dtypes for ids/codes (leading zeros vanish as ints).
- Parse dates explicitly; don't let pandas guess in mixed files.
- Excel: `pd.read_excel(path, sheet_name=None)` to see all sheets first.
- Files > ~1 GB or multiple CSVs: query with DuckDB instead of loading pandas
  (`duckdb.sql("SELECT * FROM read_csv_auto('data/*.csv')")`).

### 3. Clean with a record

Log every mutation — row counts before/after, rows dropped and why. Silent
drops are the most common source of wrong conclusions.

```python
print(len(df))
df = df.drop_duplicates(subset=["id"], keep="last")
df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
print(df["amount"].isna().sum(), "unparseable amounts")
```

Never impute silently; either justify it in the report or exclude with a count.

### 4. Analyse

- Always report **n** next to every rate or average.
- Compare like with like: same period, same filter, same denominator.
- For segment differences, give the absolute gap and a rough uncertainty
  (bootstrap CI or a proportion test) — not just "up 12%".
- Time series: check for missing periods before computing growth.
- Correlations are not causes; say what else is correlated with both.

```python
summary = df.groupby("segment", dropna=False).agg(
    n=("id", "size"), revenue=("amount", "sum"), avg=("amount", "mean"))
```

### 5. Chart

Save PNGs, don't just `plt.show()`.

```python
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(9, 4.5), dpi=160)
ax.bar(summary.index, summary["revenue"], color="#4C78A8")
ax.set_title("Revenue by segment"); ax.set_ylabel("USD")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout(); fig.savefig("/tmp/revenue.png")
```

Rules: zero baseline on bars, no 3-D, no dual axes, direct labels over legends,
title states the finding rather than the variable names. Inspect the image before
sending it.

### 6. Report

Lead with the answer, then the evidence: n, method, caveats, file paths. Keep
the query/code that produced each number.

## Pitfalls

- `NaN != NaN`: filter with `.isna()`, never `== None`.
- Integer division/rounding hides small counts; print raw counts too.
- Timezones and DST turn daily groups into 23/25-hour days.
- `groupby` silently drops NaN keys unless `dropna=False`.
- Excel dates arrive as floats; `origin="1899-12-30"` if you must convert.
- Charts with truncated y-axes exaggerate differences. Keep zero for bars.
- Never publish personal data unmasked; aggregate before sharing.
- Cropping a screenshot with coordinates taken from the downscaled view returns the wrong region — scale by `real_width / shown_width` first.
- A photo of a monitor is not a screenshot: unreadable labels get flagged as unreadable and the user is asked for `Win+Shift+S`, never filled in from expectation.
- Percentages are not magnitudes. `↑4,527%` next to `248,286` says the base period was tiny; report the absolute peak-day number and the metric that did *not* move.

## Verify

- [ ] Row counts reconcile (input = kept + dropped, with reasons)
- [ ] Every reported number reproducible by a saved command
- [ ] Charts opened and visually checked
- [ ] Caveats stated (missing data, small n, definition changes)
