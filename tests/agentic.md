```python
import os
import csv
import json
import sys
from collections import defaultdict
from decimal import Decimal, InvalidOperation

def fail(msg):
    print(json.dumps({"error": msg}))
    return 1

def main():
    path = os.environ.get("DATA_PATH")
    if not path:
        return fail("DATA_PATH is not set")

    try:
        with open(path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            if not reader.fieldnames:
                return fail("empty file or missing header")
            fields = [str(x).strip() for x in reader.fieldnames]
            if "date" not in fields or "amount" not in fields:
                return fail("missing required columns: date, amount")

            sums = defaultdict(Decimal)
            for row in reader:
                norm = {}
                for k, v in row.items():
                    if k is None:
                        continue
                    norm[str(k).strip()] = "" if v is None else str(v).strip()
                date = norm.get("date", "")
                amt = norm.get("amount", "")
                if not date or not amt:
                    return fail("missing date or amount value")
                month = date[:7]
                if not (
                    len(month) == 7
                    and month[4] == "-"
                    and month[:4].isdigit()
                    and month[5:].isdigit()
                ):
                    return fail(f"invalid date: {date}")
                try:
                    val = Decimal(amt)
                except (InvalidOperation, ValueError):
                    return fail(f"invalid amount: {amt}")
                sums[month] += val

    except FileNotFoundError:
        return fail(f"file not found: {path}")
    except IsADirectoryError:
        return fail(f"not a file: {path}")
    except PermissionError:
        return fail(f"permission denied: {path}")
    except Exception as e:
        return fail(str(e))

    out = {}
    for month in sorted(sums):
        d = sums[month]
        out[month] = float(d) if d != d.to_integral_value() else int(d)

    print(json.dumps(out))
    return 0

if __name__ == "__main__":
    sys.exit(main())
```