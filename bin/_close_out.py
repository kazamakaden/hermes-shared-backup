#!/usr/bin/env python3
"""_close_out.py — ปิด 2 ข้อค้าง: (1) dedup .env  (2) ด่านความยาว prompt สำหรับ openrouter"""
import pathlib, re, subprocess, os

# ---------- 1) dedup .env (เก็บบรรทัดหลังสุดของแต่ละ key) ----------
envf = pathlib.Path("/root/.hermes/.env")
lines = envf.read_text(encoding="utf-8").splitlines()
keys = ("OPENROUTER_MODEL", "OPENROUTER_FALLBACK")
last = {}
for i, l in enumerate(lines):
    k = l.split("=", 1)[0] if "=" in l else None
    if k in keys:
        last[k] = i
out = []
for i, l in enumerate(lines):
    k = l.split("=", 1)[0] if "=" in l else None
    if k in keys and last[k] != i:
        continue
    out.append(l)
envf.write_text("\n".join(out) + "\n", encoding="utf-8")
dups = [l for l in envf.read_text(encoding="utf-8").splitlines() if l.startswith(tuple(keys))]
print("env dedup:", len(dups), "lines ->", dups)

# ---------- 2) ด่านความยาวใน handoff.sh ----------
h = pathlib.Path("/root/hermes_shared/bin/handoff.sh")
s = h.read_text(encoding="utf-8")
guard = '''    ASK="$(cat "$ORDER")"
    ASKLEN=${#ASK}
    MAXLEN="${OPENROUTER_MAX_CHARS:-1500}"
    if [ "$ASKLEN" -gt "$MAXLEN" ]; then
      echo "openrouter: prompt ${ASKLEN} > ${MAXLEN} ตัวอักษร -> ข้าม (free tier ไม่จบงานยาว)" >&2
      exit 6
    fi'''
if "OPENROUTER_MAX_CHARS" not in s:
    s = s.replace('    ASK="$(cat "$ORDER")"', guard, 1)
    h.write_text(s, encoding="utf-8")
print("handoff guard added:", "OPENROUTER_MAX_CHARS" in s)

# ---------- 3) AGENTS.md: กฎการเลือก engine ----------
rule = ("- ENGINE RULE (14 พ.ย.): งาน JSON/หลายไฟล์ -> groq (เร็วสุด) หรือ dsh · "
        "openrouter = สำรองงานสั้นเท่านั้น (prompt >1500 ตัวอักษรถูกตัดทิ้ง exit 6) · "
        "gemini เก็บไว้เมื่องานต้องการคุณภาพและโควตายังเหลือ (quota_guard)\n")
for f in ["/root/.hermes/AGENTS.md", "/root/hermes_shared/AGENTS.md"]:
    p = pathlib.Path(f); t = p.read_text(encoding="utf-8")
    if "ENGINE RULE (14 พ.ย.)" not in t:
        p.write_text(t.rstrip() + "\n" + rule, encoding="utf-8")
print("AGENTS rule:", sum(1 for f in ["/root/.hermes/AGENTS.md", "/root/hermes_shared/AGENTS.md"]
                          if "ENGINE RULE" in pathlib.Path(f).read_text(encoding="utf-8")), "/2")
