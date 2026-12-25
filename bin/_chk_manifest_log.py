#!/usr/bin/env python3
"""ดู agent.log ช่วง 08:05-08:20 UTC: ทำอะไรอยู่แล้ว manifest ถูกเขียน"""
import re
p = "/root/.hermes/logs/agent.log"
lines = open(p, errors="ignore").read().splitlines()
hits = [l for l in lines if re.search(r"2026-12-25 08:1[0-9]:", l)]
print("lines 08:10-08:19:", len(hits))
for l in hits[:60]:
    print(l[:260])
print("== any manifest mention today ==")
for l in lines:
    if "2026-12-25" in l and "manifest" in l.lower():
        print(l[:260])
print("== gateway inbound 07:45-08:20 ==")
g = "/root/.hermes/logs/gateway.log"
for l in open(g, errors="ignore"):
    if re.search(r"2026-12-25 0(7:[45]|8:[012])\d:", l) and "inbound message" in l:
        print(l[:300])
