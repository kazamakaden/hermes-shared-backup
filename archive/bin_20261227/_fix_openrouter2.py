#!/usr/bin/env python3
"""_fix_openrouter2.py — ปรับตามเอกสาร OpenRouter: เลือกโมเดล non-reasoning ก่อน + reasoning.exclude
หลักฐาน: รายงานวิจัย research/openrouter-empty.report.md (engine=groq) ระบุว่า
  - max_tokens ถูกใช้รวมทั้ง reasoning และคำตอบ
  - ใช้ reasoning.exclude เพื่อไม่ให้ reasoning กิน/ปนผลลัพธ์
  - เลือกโมเดลที่ reasoning ไม่บังคับ
"""
import pathlib, re

# 1) .env: สลับลำดับโมเดล — โมเดลโค้ด/non-reasoning ขึ้นก่อน
envf = pathlib.Path("/root/.hermes/.env")
t = envf.read_text(encoding="utf-8")
t = re.sub(r"^OPENROUTER_MODEL=.*$", "OPENROUTER_MODEL=cohere/north-mini-code:free", t, flags=re.M)
t = re.sub(r"^OPENROUTER_FALLBACK=.*$", "OPENROUTER_FALLBACK=nvidia/nemotron-3.5-lightning:free,google/gemma-4-31b-it:free", t, flags=re.M)
envf.write_text(t, encoding="utf-8")
print("env:", [l for l in t.splitlines() if l.startswith("OPENROUTER_")])

# 2) handoff.sh: ใส่ reasoning.exclude + max_tokens สูงขึ้น
h = pathlib.Path("/root/hermes_shared/bin/handoff.sh")
s = h.read_text(encoding="utf-8")
old = '''    body = {"model": model, "messages": [{"role": "user", "content": ask}], "max_tokens": maxtok, "temperature": 0}'''
new = '''    body = {"model": model, "messages": [{"role": "user", "content": ask}],
            "max_tokens": maxtok, "temperature": 0,
            "reasoning": {"exclude": True}}   # กัน reasoning กินโควตา/ทำ content ว่าง'''
if old in s:
    s = s.replace(old, new)
    s = s.replace('for model, maxtok in [(primary, 3000)] + [(m.strip(), 4000) for m in fallback.split(",") if m.strip()]:',
                  'for model, maxtok in [(primary, 4000)] + [(m.strip(), 5000) for m in fallback.split(",") if m.strip()]:')
    h.write_text(s, encoding="utf-8")
    print("handoff patched: reasoning.exclude =", "reasoning" in s, "| maxtok 4000/5000 =", "4000" in s)
else:
    print("WARN: body pattern not found")
