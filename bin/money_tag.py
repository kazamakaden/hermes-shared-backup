#!/usr/bin/env python3
"""money_tag.py — ติดป้ายรายการจ่ายใน money.db ให้ money_weekly จัดหมวดถูก
usage: money_tag.py list [N]        # ดูรายการจ่ายล่าสุดที่ยังไม่มีป้าย
       money_tag.py tag <id> <คำ>   # ต่อท้าย note ด้วย '| <คำ>' (เช่น กาแฟ / ค่าไฟ)"""
import pathlib, sqlite3, sys
from datetime import datetime, timedelta, timezone

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
DB = SH / "growth" / "money.db"
TZ = timezone(timedelta(hours=7))


def main():
    a = sys.argv[1:]
    c = sqlite3.connect(DB)
    if not a or a[0] == "list":
        n = int(a[1]) if len(a) > 1 else 15
        for tid, ts, amt, note in c.execute("SELECT id,ts,amount,note FROM txns WHERE direction='out' ORDER BY ts DESC LIMIT ?", (n,)):
            t = datetime.fromtimestamp(ts, TZ).strftime("%d/%m %H:%M")
            tag = "✓" if "|" in (note or "") else " "
            print(f"{tid:>4} {tag} {t}  {amt:>10,.2f}  {(note or '')[:60]}")
        return 0
    if a[0] == "tag" and len(a) >= 3:
        tid, word = int(a[1]), " ".join(a[2:])[:40]
        row = c.execute("SELECT note FROM txns WHERE id=?", (tid,)).fetchone()
        if not row:
            print("ไม่พบรายการ", tid); return 1
        note = (row[0] or "")
        if "|" not in note:
            c.execute("UPDATE txns SET note=? WHERE id=?", (note + " | " + word, tid)); c.commit()
            print(f"tagged #{tid}: {word}")
        else:
            print("มีป้ายแล้ว:", note) 
        return 0
    print(__doc__); return 0


if __name__ == "__main__":
    sys.exit(main())
