#!/usr/bin/env python3
"""_t_checker2.py — เทปทดสอบ checker-2: argv / stdin / --file + regression 4 ตัวตรวจ"""
import subprocess, sys, pathlib, tempfile, os

BIN = "/root/hermes_shared/bin/check_output.py"
PASS, FAIL = "PASS", "FAIL"
cases = []  # (label, mode, payload, nums, expect)

clean = "คอร์สนี้มีวิดีโอ 20 บท ราคา 1,990 บาท"
sup = "คอร์สนี้เรียนแล้วดีที่สุดในตลาด"
testi = "ผมเคยใช้แล้วอ่านอีเมลออกทันที"
num = "ประหยัดไป 40,000 บาท"
foreign = "ทดสอบข้อความ 中文 ปนมา"

cases += [
 ("argv-clean", "argv", clean, "20,1,990", PASS),
 ("argv-superlative", "argv", sup, "20,1,990", FAIL),
 ("argv-testimonial", "argv", testi, "20,1,990", FAIL),
 ("argv-number", "argv", num, "20,1,990", FAIL),
 ("argv-foreign", "argv", foreign, "20,1,990", FAIL),
 ("stdin-clean", "stdin", clean, "20,1,990", PASS),
 ("stdin-fail", "stdin", testi, "20,1,990", FAIL),
 ("file-clean", "file", clean, "20,1,990", PASS),
 ("file-foreign", "file", foreign, "20,1,990", FAIL),
]

rows, ok = [], 0
for label, mode, payload, nums, expect in cases:
    if mode == "argv":
        cmd = [sys.executable, BIN, payload, "--nums", nums]
        r = subprocess.run(cmd, capture_output=True, text=True)
    elif mode == "stdin":
        r = subprocess.run([sys.executable, BIN, "--nums", nums], input=payload, capture_output=True, text=True)
    else:
        fd, path = tempfile.mkstemp(suffix=".txt"); os.write(fd, payload.encode()); os.close(fd)
        r = subprocess.run([sys.executable, BIN, "--nums", nums, "--file", path], capture_output=True, text=True)
        os.unlink(path)
    got = (r.stdout.strip().splitlines() or ["<ไม่มี output>"])[-1]
    want_rc = 0 if expect == PASS else 1
    good = got.startswith(expect) and r.returncode == want_rc
    ok += 1 if good else 0
    rows.append((label, expect, got[:28], r.returncode, good, (r.stderr or "").strip()[:60]))

print(f"{'case':18s} {'want':5s} {'got':10s} rc  ok")
for label, expect, got, rc, good, err in rows:
    print(f"{label:18s} {expect:5s} {got:10s} {rc}   {'OK' if good else 'NG ' + err}")
print(f"\nผ่าน {ok}/{len(rows)}")

lines = len(pathlib.Path(BIN).read_text(encoding='utf-8').splitlines())
print("lines:", lines)
pathlib.Path("/tmp/_t2_result.txt").write_text(f"{ok}/{len(rows)}|{lines}", encoding="utf-8")
sys.exit(0 if ok == len(rows) else 1)
