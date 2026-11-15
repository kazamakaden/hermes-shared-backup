#!/usr/bin/env python3
"""_fix_cap.py — เปลี่ยน .format(e=seat) เป็น .replace เพื่อกัน JSON braces"""
import pathlib, ast
p = pathlib.Path("/root/hermes_shared/bin/_capability_probe.py")
t = p.read_text(encoding="utf-8")
t = t.replace('p.write_text(tpl.format(e=seat), encoding="utf-8")',
              'p.write_text(tpl.replace("{e}", seat), encoding="utf-8")')
p.write_text(t, encoding="utf-8")
ast.parse(t)
print("patched:", 'tpl.replace("{e}", seat)' in t)
