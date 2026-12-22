#!/usr/bin/env python3
"""eval_ka.py — regression suite (golden checks · offline: ไม่ยิง Discord · ไม่ใช้ paid engine)
usage: eval_ka.py   → exit 0 ถ้าผ่านหมด"""
import pathlib, re, subprocess, sys, tempfile
from datetime import date

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
B = SH / "bin"
RES = []


def run(*cmd, timeout=90):
    return subprocess.run([str(c) for c in cmd], capture_output=True, text=True, timeout=timeout)


def check(name, cond, detail=""):
    RES.append((name, bool(cond)))
    print(("PASS " if cond else "FAIL ") + name + ("" if cond else " | " + str(detail)[:140].replace("\n", " ")))


def main():
    # --- gate_v8 ---
    r = run("python3", B / "gate_v8.py", "ทดสอบสมรรถนะ zzqqx-unique-phrase-20261222")
    check("gate_v8 fresh text passes", r.returncode == 0 and "sim ok" in r.stdout, r.stdout + r.stderr)
    logs = sorted((SH / "logs" / "bot-team").glob("*.md"))
    last = ""
    if logs:
        blocks = re.findall(r"\*\*(?:Luna|Geo|Ami):\*\*(.*?)(?=\n\*\*|\n## |\n---|\Z)", logs[-1].read_text(errors="replace"), flags=re.S)
        if blocks: last = blocks[-1].strip()
    if last:
        r = run("python3", B / "gate_v8.py", last)
        check("gate_v8 repeats rejected >55%", r.returncode == 1 and "FAIL similarity" in r.stdout, r.stdout)
    else:
        check("gate_v8 repeats rejected >55% (skipped: no log)", True, "")
    r = run("python3", B / "gate_v8.py", "ตัวเลขทดสอบ 987654321 ไม่มีที่มา")
    check("gate_v8 flags [UNVERIFIED]", "[UNVERIFIED]" in r.stdout and "987654321" in r.stdout, r.stdout)
    src = pathlib.Path(tempfile.mkstemp(suffix=".md")[1]); src.write_text("ราคา 424242 บาท", encoding="utf-8")
    r = run("python3", B / "gate_v8.py", "ราคาอ้างอิง 424242 บาท", "--source", src)
    check("gate_v8 numbers in source ok", "numbers ok" in r.stdout, r.stdout)
    src.unlink()

    # --- check_output (7-layer gate) ---
    r = run("python3", B / "check_output.py", "สวัสดี 1 บาท", "--nums", "1")
    check("check_output PASS when number allowed", r.returncode == 0 and "PASS" in r.stdout, r.stdout)
    r = run("python3", B / "check_output.py", "สวัสดี 999 บาท", "--nums", "1")
    check("check_output FAIL unknown number", r.returncode == 1 and "FAIL" in r.stdout, r.stdout)
    r = run("python3", B / "check_output.py", "ทดสอบ 的 ภาษา")
    check("check_output FAIL foreign chars", r.returncode == 1 and "foreign" in r.stdout, r.stdout)

    # --- money_guard.next_due ---
    sys.path.insert(0, str(B))
    try:
        import money_guard
        same = money_guard.next_due(25, date(2026, 12, 22)) == date(2026, 12, 25)
        nxt = money_guard.next_due(5, date(2026, 12, 22)) == date(2027, 1, 5)
        check("money_guard next_due same month", same)
        check("money_guard next_due next month", nxt)
    except Exception as e:                                          # noqa: BLE001
        check("money_guard next_due", False, e)

    # --- misc CLIs ---
    r = run("python3", B / "cost_log.py", "today")
    check("cost_log today format", r.returncode == 0 and "API วันนี้" in r.stdout, r.stdout)
    r = run("python3", B / "cb.py", "check", "zzz-unknown-engine")
    check("cb check unknown = usable", r.returncode == 0)
    r = run("python3", B / "memory.py", "context")
    check("memory context block", "=== MEMORY" in r.stdout and len(r.stdout) <= 1300, len(r.stdout))
    r = run("python3", B / "memory.py", "search", "gate")
    check("memory search hits", "hits 1" in r.stdout or int(re.search(r"hits (\d+)", r.stdout).group(1)) >= 1, r.stdout)
    r = run("python3", B / "cisco_coach.py", "stats")
    check("cisco_coach stats runs", r.returncode == 0 and "attempts=" in r.stdout, r.stderr)
    r = run("python3", B / "file_index.py", "search", "Migration")
    check("file_index finds astra pdf", "agentka_vs_astra63.pdf" in r.stdout, r.stdout[:120])

    # --- bot_room_v2 envelope ---
    try:
        sys.path.insert(0, str(B))
        import bot_room_v2 as b2
        good = b2.parse_env("DELTA: x\nCHALLENGE: y\nFACT_REFS: NONE\nCONFIDENCE: HIGH\nACTION: PROPOSE\nNEXT: z")
        bad = b2.parse_env("DELTA: x only")
        check("bot_room_v2 envelope valid parsed", bool(good and good.get("ACTION") == "PROPOSE"))
        check("bot_room_v2 envelope invalid rejected", bad is None)
    except Exception as e:                                          # noqa: BLE001
        check("bot_room_v2 import", False, e)

    ok = sum(1 for _, p in RES if p)
    print(f"\n{ok}/{len(RES)} passed")
    return 0 if ok == len(RES) else 1


if __name__ == "__main__":
    sys.exit(main())
