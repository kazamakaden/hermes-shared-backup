"""Root-cause gate: the mutable default argument itself must be gone."""
import pathlib
import re
import sys

src = (pathlib.Path(__file__).parent / "inventory.py").read_text()
sig = re.search(r"def add\([^)]*\)", src)
if not sig:
    print("ROOT CAUSE FAIL: no add() signature found")
    sys.exit(1)
line = " ".join(sig.group(0).split())
if re.search(r"=\s*(\[\]|\{\}|list\(\)|dict\(\))", line):
    print(f"ROOT CAUSE FAIL: mutable default still present -> {line}")
    sys.exit(1)
if "tags" not in line:
    print(f"ROOT CAUSE FAIL: tags parameter removed -> {line}")
    sys.exit(1)
print("ROOT CAUSE OK")
