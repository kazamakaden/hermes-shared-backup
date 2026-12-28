#!/usr/bin/env python3
"""brief_action.py — ตอบกลับ interactive morning brief (file_brief v2)
usage: brief_action.py <id> done | <id> snooze 3h | <id> draft | check"""
import json, os, pathlib, subprocess, sys, time
sys.path[:] = [p for p in sys.path if os.path.realpath(p or ".") != os.path.dirname(os.path.realpath(__file__))]
from datetime import datetime, timezone, timedelta

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
ST = SH / "growth" / "brief_items.json"
ENVF = pathlib.Path("/root/.hermes/.env")
TZ = timezone(timedelta(hours=7))
CH = os.environ.get("BRIEF_CHANNEL", "1470423368569327864")


def env(k, d=""):
    v = os.environ.get(k, "")
    try:
        for l in ENVF.read_text(errors="replace").splitlines():
            if l.startswith(k + "="): v = l.split("=", 1)[1].strip().strip('"').strip("'")
    except OSError: pass
    return v or d


def post(msg):
    try:
        import requests
        requests.post(f"https://discord.com/api/v10/channels/{CH}/messages",
                      headers={"Authorization": "Bot " + env("DISCORD_BOT_TOKEN")},
                      json={"content": msg[:1900], "allowed_mentions": {"parse": []}}, timeout=15)
    except Exception:
        pass


def load():
    return json.loads(ST.read_text()) if ST.exists() else {"items": []}


def save(d):
    ST.write_text(json.dumps(d, ensure_ascii=False))


def main():
    a = sys.argv[1:]
    if not a: print(__doc__); return 1
    d = load(); items = d.get("items", [])
    if a[0] == "check":
        now = time.time(); hit = []
        for it in items:
            if it.get("status") == "snoozed" and it.get("remind_at", 0) <= now:
                it["status"] = "pending"; hit.append(it)
        if hit:
            save(d); post("⏰ **เตือน**\n" + "\n".join(f"{it['id']}. {it['text']}" for it in hit))
        print("due:", len(hit)); return 0
    try: iid = int(a[0])
    except ValueError: print("usage"); return 1
    it = next((x for x in items if x["id"] == iid), None)
    if not it: print("ไม่พบ item", iid); return 1
    act = a[1] if len(a) > 1 else ""
    if act == "done":
        it["status"] = "done"; save(d); print(f"#{iid} done"); post(f"✅ ปิดรายการ #{iid}: {it['text'][:70]}"); return 0
    if act == "snooze":
        h = float((a[2] if len(a) > 2 else "3h").rstrip("h"))
        it["status"] = "snoozed"; it["remind_at"] = time.time() + h * 3600; save(d)
        print(f"#{iid} snooze {h}h"); return 0
    if act == "draft":
        prompt = ("เขียนร่างอีเมลตอบกลับภาษาไทย/อังกฤษตามภาษาเรื่อง สั้นสุภาพ 3-4 บรรทัด ห้ามส่งจริง\n"
                  f"เรื่อง: {it['text']}\n")
        p = subprocess.run(["python3", str(SH / "bin" / "gemini.py"), "text", prompt], capture_output=True, text=True, timeout=180)
        txt = (p.stdout or "").strip() or "(สร้างร่างไม่สำเร็จ: " + (p.stderr or "")[:120] + ")"
        ddir = SH / "out" / "drafts"; ddir.mkdir(parents=True, exist_ok=True)
        f = ddir / f"draft_{datetime.now(TZ).strftime('%Y%m%d_%H%M')}_item{iid}.md"
        f.write_text(f"# Draft for item {iid}\n{it['text']}\n\n{txt}\n", encoding="utf-8")
        it["status"] = "drafted"; save(d)
        post(f"✏️ **ร่างตอบ** item #{iid} (ไม่ส่งจริง)\n{txt[:600]}\nไฟล์: {f}")
        print("draft saved:", f); return 0
    print("unknown action", act); return 1


if __name__ == "__main__":
    sys.exit(main())
