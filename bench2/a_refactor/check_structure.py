"""Structural gate for the refactor: one shared implementation, no copies."""
import pathlib
import re
import sys

app = pathlib.Path(__file__).parent / "app"
files = {p.name: p.read_text() for p in app.glob("*.py")}
errors = []

for fn in ("format_date", "money"):
    hits = {n: len(re.findall(rf"^def {fn}\(", t, re.M)) for n, t in files.items()}
    hits = {n: c for n, c in hits.items() if c}
    total = sum(hits.values())
    if total != 1:
        errors.append(f"{fn}: {total} definitions across {hits or 'no files'}")
    elif "formatting.py" not in hits:
        errors.append(f"{fn}: defined in {list(hits)} instead of app/formatting.py")

for mod in ("users.py", "orders.py", "reports.py"):
    src = files.get(mod, "")
    if "formatting" not in src:
        errors.append(f"{mod}: does not import from app/formatting.py")

if errors:
    print("STRUCTURE FAIL")
    for e in errors:
        print(" -", e)
    sys.exit(1)
print("STRUCTURE OK")
