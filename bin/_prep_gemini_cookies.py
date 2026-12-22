#!/usr/bin/env python3
"""แปลงคุกกี้จาก Cookie-Editor (ที่ Kamin ส่ง) -> รูปแบบสำหรับ CDP + chmod 600"""
import json, os, pathlib

SRC = "/root/.hermes/cache/documents/native-inputs/e4f8ebee4883a19f746494c4234e3ebc90686d9b1605ac1a974b5bcb1a3f6dab/doc_d3f182b6e5e4_message.txt"
DST = "/shared/tmp/gemini_cookies.json"
raw = json.loads(pathlib.Path(SRC).read_text(encoding="utf-8"))
ssmap = {"no_restriction": "None", "lax": "Lax", "strict": "Strict"}
out = []
for c in raw:
    d = {"name": c["name"], "value": c["value"], "domain": c["domain"], "path": c.get("path", "/"),
         "secure": bool(c.get("secure")), "httpOnly": bool(c.get("httpOnly"))}
    if c.get("sameSite") in ssmap:
        d["sameSite"] = ssmap[c["sameSite"]]
    if c.get("expirationDate"):
        d["expires"] = float(c["expirationDate"])
    out.append(d)
pathlib.Path(DST).write_text(json.dumps(out), encoding="utf-8")
os.chmod(DST, 0o600)
print("cookies:", len(out))
print("names:", ", ".join(x["name"] for x in out))
print("domains:", sorted({x["domain"] for x in out}))
