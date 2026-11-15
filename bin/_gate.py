#!/usr/bin/env python3
"""_gate.py <file> — run check_output.py with every number in the file allowed.

Used for metric/reference documents (research reports, prompt specs) where the
number whitelist rule is meaningless but the glyph/testimonial/superlative rules
still apply. Canonicalises with the checker's own NUMBER regex so the allow-list
cannot drift from what the checker extracts.
"""
import importlib.util, subprocess, sys, pathlib

HERE = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("co", HERE / "check_output.py")
co = importlib.util.module_from_spec(spec)
spec.loader.exec_module(co)

path = sys.argv[1]
text = pathlib.Path(path).read_text(encoding="utf-8")
nums = sorted({co.canon(tok) for tok in co.NUMBER.findall(text)})
cmd = [sys.executable, str(HERE / "check_output.py"), "--file", path]
# One --nums flag PER number: a single comma-joined list lets allowed_numbers()'s
# thousands-group regex ("1,330") swallow the following 3-digit entries, so numbers
# that were clearly whitelisted still FAIL.
for tok in nums:
    cmd += ["--nums", tok]
print("whitelist:", len(nums), "tokens")
sys.exit(subprocess.call(cmd))
