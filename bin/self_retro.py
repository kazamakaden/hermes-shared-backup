#!/usr/bin/env python3
"""self_retro.py — รีโทรรายสัปดาห์ (no_agent cron): อ่าน state.db หา correction/loop + ไฟล์กฎที่ไม่มีใครแตะ
usage: self_retro.py [--days 7] [--dry]  → print รายงานสั้น (ว่าง = ไม่มีอะไรน่าดู)"""
import os, pathlib, re, sqlite3, sys, time
from datetime import datetime, timezone

HOME = pathlib.Path(os.environ.get("HERMES_HOME", "/root/.hermes"))
DB = HOME / "state.db"
SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
DAYS = int(sys.argv[sys.argv.index("--days") + 1]) if "--days" in sys.argv else 7
DRY = "--dry" in sys.argv
CORR = re.compile(r"(ไม่ใช่|ผิด|ซ้ำ|no i mean|again|wrong|don't|อย่าทำ)", re.I)


def age_days(p):
    try: return (time.time() - p.stat().st_mtime) / 86400
    except OSError: return None


def _lang_rx():
    try:
        import importlib.util as _iu
        sp = _iu.spec_from_file_location("check_lang", str(SH / "bin" / "check_lang.py"))
        m = _iu.module_from_spec(sp)
        sp.loader.exec_module(m)
        return list(m.BAD.items())
    except Exception:
        return []


def main():
    if not DB.is_file():
        print("self_retro: ไม่มี state.db"); return 1
    c = sqlite3.connect(f"file:{DB}?mode=ro", uri=True, timeout=10)
    since = time.time() - DAYS * 86400
    msgs = c.execute("SELECT count(*) FROM messages WHERE timestamp>=?", (since,)).fetchone()[0]
    umsgs = c.execute("SELECT count(*) FROM messages WHERE timestamp>=? AND role='user'", (since,)).fetchone()[0]
    corr = c.execute("SELECT content FROM messages WHERE timestamp>=? AND role='user' AND content NOT LIKE '{\"output%'", (since,)).fetchall()
    hits = [m[0] for m in corr if m[0] and CORR.search(m[0])]
    loops = c.execute("SELECT count(*) FROM messages WHERE timestamp>=? AND content LIKE '%budget exhausted%'", (since,)).fetchone()[0]
    L = [f"🔁 **Self-retro {DAYS} วัน** · ข้อความ {msgs} (ผู้ใช้ {umsgs}) · correction {len(hits)} · loop/turn-limit {loops}"]
    for h in hits[-3:]:
        L.append("  • " + re.sub(r"\s+", " ", h)[:110])
    rx = _lang_rx()
    lang_hits = []
    if rx:
        for (ct,) in c.execute("SELECT content FROM messages WHERE timestamp>=? AND role='assistant' "
                               "AND content IS NOT NULL AND content != '' "
                               "AND content NOT LIKE '[CONTEXT COMPACTION%'", (since,)).fetchall():
            for name, r in rx:
                if r.search(ct):
                    lang_hits.append((name, re.sub(r"\s+", " ", ct)[:80]))
                    break
    if lang_hits:
        L.append(f"🌐 ข้อความ agent หลุดภาษาอื่น: {len(lang_hits)} ข้อความ (ต้องเป็นไทยล้วน)")
        for name, s in lang_hits[-2:]:
            L.append(f"  • [{name}] {s}")
    stale = []
    for name, p in (("USER.md", HOME / "memories" / "USER.md"), ("MEMORY.md", HOME / "memories" / "MEMORY.md"),
                    ("AGENTS.md", SH / "AGENTS.md")):
        a = age_days(p)
        if a is not None and a > 30:
            stale.append(f"{name} ไม่ถูกแตะ {a:.0f} วัน")
    if stale:
        L.append("📄 " + " · ".join(stale))
    out = "\n".join(L)
    print(out.replace("**", ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
