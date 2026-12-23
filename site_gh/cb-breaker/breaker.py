#!/usr/bin/env python3
"""breaker.py — tiny SQLite API circuit breaker (single file, stdlib only).

Why: when an LLM/API provider starts returning 401/402/403/429, every caller
should stop hammering it for a while and fail over. This module keeps the state
in one SQLite file so all processes (cron jobs, scripts, agents) share it.

Cooldown rules (default):
  401 / 402 / 403  -> 6 hours
  429              -> 15 minutes
  anything else    -> 2 minutes

Library use:
    from breaker import Breaker
    b = Breaker("/var/lib/myapp/breaker.db")
    if b.allow("groq"):
        try:
            call_groq()
            b.success("groq")
        except APIError as e:
            b.failure("groq", e.status)

CLI:
    breaker.py check NAME        exit 0 = allowed, exit 2 = cooling down
    breaker.py fail NAME STATUS [MSG]
    breaker.py ok NAME
    breaker.py status
    breaker.py reset [NAME]
"""
import os
import sqlite3
import sys
import time

RULES = {401: 6 * 3600, 402: 6 * 3600, 403: 6 * 3600, 429: 15 * 60}
DEFAULT_COOLDOWN = 2 * 60
DEFAULT_DB = os.environ.get("BREAKER_DB", os.path.expanduser("~/.breaker.db"))


class Breaker:
    def __init__(self, db=DEFAULT_DB):
        self.db = db
        if db != ":memory:":
            d = os.path.dirname(os.path.abspath(db))
            os.makedirs(d, exist_ok=True)
        self._init()

    def _conn(self):
        c = sqlite3.connect(self.db, timeout=5)
        c.execute("PRAGMA journal_mode=WAL")
        c.execute("PRAGMA busy_timeout=5000")
        return c

    def _init(self):
        c = self._conn()
        c.execute("""CREATE TABLE IF NOT EXISTS health(
            name TEXT PRIMARY KEY, state TEXT DEFAULT 'up',
            cooldown_until INTEGER DEFAULT 0, fails INTEGER DEFAULT 0,
            last_status TEXT, last_msg TEXT, updated INTEGER)""")
        c.commit()
        c.close()

    def allow(self, name):
        c = self._conn()
        row = c.execute("SELECT state, cooldown_until FROM health WHERE name=?", (name,)).fetchone()
        c.close()
        if not row:
            return True
        return not (row[0] == "down" and row[1] > time.time())

    def success(self, name):
        c = self._conn()
        c.execute("""INSERT INTO health(name, state, cooldown_until, fails, last_status, last_msg, updated)
                     VALUES(?, 'up', 0, 0, 'ok', '', ?)
                     ON CONFLICT(name) DO UPDATE SET state='up', cooldown_until=0, fails=0,
                     last_status='ok', updated=excluded.updated""", (name, int(time.time())))
        c.commit()
        c.close()

    def failure(self, name, status=0, msg=""):
        """Record a failure. Returns the new cooldown_until epoch."""
        try:
            status = int(status)
        except (TypeError, ValueError):
            status = 0
        cd = RULES.get(status, DEFAULT_COOLDOWN)
        until = int(time.time()) + cd
        c = self._conn()
        c.execute("""INSERT INTO health(name, state, cooldown_until, fails, last_status, last_msg, updated)
                     VALUES(?, 'down', ?, 1, ?, ?, ?)
                     ON CONFLICT(name) DO UPDATE SET state='down', cooldown_until=excluded.cooldown_until,
                     fails=fails+1, last_status=excluded.last_status, last_msg=excluded.last_msg,
                     updated=excluded.updated""", (name, until, str(status), msg[:200], int(time.time())))
        c.commit()
        c.close()
        return until

    def status(self):
        c = self._conn()
        rows = c.execute("SELECT name, state, cooldown_until, fails, last_status, updated FROM health ORDER BY name").fetchall()
        c.close()
        now = int(time.time())
        out = []
        for name, state, until, fails, last_status, updated in rows:
            left = max(0, until - now)
            eff = "up" if (state == "down" and left == 0) else state
            out.append({"name": name, "state": eff, "cooldown_left_s": left,
                        "fails": fails, "last_status": last_status, "updated": updated})
        return out

    def reset(self, name=None):
        c = self._conn()
        if name:
            c.execute("UPDATE health SET state='up', cooldown_until=0, fails=0 WHERE name=?", (name,))
        else:
            c.execute("UPDATE health SET state='up', cooldown_until=0, fails=0")
        c.commit()
        c.close()


def main(argv):
    b = Breaker()
    if not argv:
        print(__doc__)
        return 0
    cmd = argv[0]
    if cmd == "check":
        if len(argv) < 2:
            print("usage: breaker.py check NAME"); return 1
        ok = b.allow(argv[1])
        print("allow" if ok else "cooldown")
        return 0 if ok else 2
    if cmd == "fail":
        if len(argv) < 2:
            print("usage: breaker.py fail NAME [STATUS] [MSG]"); return 1
        name = argv[1]; status = argv[2] if len(argv) > 2 else 0
        msg = " ".join(argv[3:]) if len(argv) > 3 else ""
        until = b.failure(name, status, msg)
        print(f"{name} down until {until} (+{until - int(time.time())}s)")
        return 0
    if cmd == "ok":
        if len(argv) < 2:
            print("usage: breaker.py ok NAME"); return 1
        b.success(argv[1]); print("ok", argv[1]); return 0
    if cmd == "status":
        for r in b.status():
            print(r)
        return 0
    if cmd == "reset":
        b.reset(argv[1] if len(argv) > 1 else None); print("reset"); return 0
    print("usage: breaker.py check|fail|ok|status|reset")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
