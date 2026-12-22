#!/usr/bin/env python3
"""merge คุกกี้ทั้ง 3 ไฟล์ (gemini + myaccount + accounts.google.com) -> /shared/tmp/gemini_cookies.json"""
import json, os, pathlib

FILES = [
    "/root/.hermes/cache/documents/native-inputs/e4f8ebee4883a19f746494c4234e3ebc90686d9b1605ac1a974b5bcb1a3f6dab/doc_d3f182b6e5e4_message.txt",
    "/root/.hermes/cache/documents/native-inputs/45eb5d836dd9367407601b252ea16acc14c2cf6f2b7436be98ec00e91bd42a84/doc_18e26da203b4_message.txt",
    "/root/.hermes/cache/documents/native-inputs/e843c9dedd8faefbcd3ddab0a7e48a90af16120ec5a6c6c72f579ae8eabf57c9/doc_f4757e94e842_message.txt",
]
DST = "/shared/tmp/gemini_cookies.json"
ssmap = {"no_restriction": "None", "lax": "Lax", "strict": "Strict"}

merged = {}
for f in FILES:
    for c in json.loads(pathlib.Path(f).read_text(encoding="utf-8")):
        d = {"name": c["name"], "value": c["value"], "domain": c["domain"], "path": c.get("path", "/"),
             "secure": bool(c.get("secure")), "httpOnly": bool(c.get("httpOnly"))}
        if c.get("sameSite") in ssmap: d["sameSite"] = ssmap[c["sameSite"]]
        if c.get("expirationDate"): d["expires"] = float(c["expirationDate"])
        merged[(d["domain"], d["name"])] = d
out = list(merged.values())
pathlib.Path(DST).write_text(json.dumps(out), encoding="utf-8")
os.chmod(DST, 0o600)
print("merged:", len(out))
print("domains:", sorted({x["domain"] for x in out}))
print("accounts cookies:", sorted(x["name"] for x in out if x["domain"] == "accounts.google.com"))
