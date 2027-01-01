#!/usr/bin/env python3
"""Parse college studentNameReport_*.xls (2/2569) into a roster CSV.

usage: parse_roster_xls.py <dir> <out.csv>
CSV columns: student_id,name,branch
"""
import csv
import glob
import re
import sys

sys.path.insert(0, "/tmp/pylibs")
try:
    import xlrd
except ImportError:
    import subprocess
    subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", "--target", "/tmp/pylibs", "xlrd"], check=True)
    sys.path.insert(0, "/tmp/pylibs")
    import xlrd

PREFIX = re.compile(r"^(นาย|นางสาว|นาง|ด\.ช\.|ด\.ญ\.|เด็กชาย|เด็กหญิง)\s*")


def clean(s):
    return re.sub(r"\s+", " ", str(s)).strip()


def parse_dir(d):
    out = {}
    for f in sorted(glob.glob(d + "/*.xls")):
        try:
            wb = xlrd.open_workbook(f)
        except Exception as e:  # noqa: BLE001
            print("skip", f, e)
            continue
        for sh in wb.sheets():
            branch = ""
            for r in range(min(8, sh.nrows)):
                for c in sh.row(r):
                    t = clean(c.value)
                    if t.startswith("สาขาวิชา"):
                        branch = clean(re.sub(r"^สาขาวิชา", "", t))
            for r in range(sh.nrows):
                row = [clean(c.value) for c in sh.row(r)]
                sid = None
                name = None
                for c in row:
                    if re.fullmatch(r"\d{11}", c):
                        sid = c
                        break
                if not sid:
                    continue
                # name: first Thai cell that looks like a person name
                for c in row:
                    if re.search(r"[\u0E00-\u0E7F]{3,}", c) and not c.startswith("สาขา") and c != branch:
                        name = c
                        break
                if sid and name and sid not in out:
                    out[sid] = (name, branch)
    return out


def main():
    d, outp = sys.argv[1], sys.argv[2]
    data = parse_dir(d)
    with open(outp, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["student_id", "name", "branch"])
        for sid, (name, branch) in sorted(data.items()):
            w.writerow([sid, name, branch])
    print("roster rows:", len(data), "->", outp)
    print("sample:", list(data.items())[:2])


if __name__ == "__main__":
    main()
