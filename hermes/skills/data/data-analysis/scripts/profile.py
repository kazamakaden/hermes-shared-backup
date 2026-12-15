#!/usr/bin/env python3
"""Profile a tabular file. Usage: profile.py FILE [--rows N]"""
import sys, json, os

def main():
    if len(sys.argv) < 2:
        print(__doc__); return 2
    path = sys.argv[1]
    import pandas as pd
    ext = os.path.splitext(path)[1].lower()
    if ext in (".xlsx", ".xls", ".xlsm"):
        sheets = pd.read_excel(path, sheet_name=None)
        print(f"sheets: {list(sheets)}")
        df = next(iter(sheets.values()))
    elif ext == ".json":
        df = pd.read_json(path)
    elif ext == ".parquet":
        df = pd.read_parquet(path)
    else:
        df = pd.read_csv(path, low_memory=False)

    print(f"file: {path}")
    print(f"shape: {df.shape[0]:,} rows x {df.shape[1]:,} cols")
    print(f"duplicate rows: {df.duplicated().sum():,}")
    print(f"memory: {df.memory_usage(deep=True).sum()/1e6:.1f} MB\n")
    out = []
    for c in df.columns:
        s = df[c]
        info = {
            "column": c,
            "dtype": str(s.dtype),
            "null%": round(100 * s.isna().mean(), 1),
            "unique": int(s.nunique(dropna=True)),
        }
        if pd.api.types.is_numeric_dtype(s) and not pd.api.types.is_bool_dtype(s):
            info["min"] = None if s.dropna().empty else float(s.min())
            info["max"] = None if s.dropna().empty else float(s.max())
            info["mean"] = None if s.dropna().empty else round(float(s.mean()), 3)
        else:
            top = s.dropna().astype(str).value_counts().head(2)
            info["top"] = "; ".join(f"{k} ({v})" for k, v in top.items())[:60]
        out.append(info)
    w = max(len(c["column"]) for c in out)
    w = min(max(w, 8), 28)
    hdr = f"{'column':<{w}}  {'dtype':<10} {'null%':>6} {'unique':>7}  sample"
    print(hdr); print("-" * len(hdr))
    for i in out:
        extra = ""
        if "min" in i:
            extra = f"min={i['min']} max={i['max']} mean={i['mean']}"
        else:
            extra = i.get("top", "")
        print(f"{i['column'][:w]:<{w}}  {i['dtype']:<10} {i['null%']:>6} {i['unique']:>7}  {extra}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
