#!/usr/bin/env python3
import pathlib
for p in ["/shared/tmp/gemini_cookies.json"]:
    f = pathlib.Path(p)
    if f.exists():
        f.unlink(); print("deleted", p)
    else:
        print("absent", p)
