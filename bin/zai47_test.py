#!/usr/bin/env python3
"""zai47_test.py — ทดสอบ glm-4.7-flash โดยเฉพาะ (ไม่ fallback) 3 เคส"""
import sys, json
sys.path.insert(0, "/root/hermes_shared/bin")
import levels11_40 as L
import zai_engine as Z

CASES = [("impl-spec", L.famB(11)), ("json-extract", L.famE(11)), ("rules-stack", L.famC(11))]
MODELS = ["glm-4.7-flash", "glm-4.5-flash"]
rows = []
for model in MODELS:
    for name, (prompt, grader) in CASES:
        txt, why = Z.call(model, prompt.replace("{seat}", "zai"))
        got, total, det = grader(L.clean(txt))
        rows.append(dict(model=model, case=name, got=got, total=total, why=why, chars=len(txt), det=det[:1]))
        print(f"{model:15s} {name:12s} {got}/{total} ({len(txt):4d}ch) {'' if got==total else str(det[:1])[:60]}")
print()
for model in MODELS:
    rs = [r for r in rows if r["model"] == model]
    print(f"{model:15s} รวม {sum(r['got'] for r in rs)}/{sum(r['total'] for r in rs)} ({sum(r['got'] for r in rs)/sum(r['total'] for r in rs)*100:.0f}%)")
open("/tmp/zai47.json", "w").write(json.dumps(rows, ensure_ascii=False))
