#!/usr/bin/env python3
"""Clear a stale Hermes update lock when its owner PID is gone and no update is running."""
import os, pathlib, sys, time

REPO = pathlib.Path("/root/.hermes/hermes-agent")
LOCK = REPO / ".git" / "hermes-update.lock"


def pid_alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def update_running() -> list:
    found = []
    for p in pathlib.Path("/proc").iterdir():
        if not p.name.isdigit():
            continue
        try:
            argv = [a.decode("utf-8", "replace") for a in (p / "cmdline").read_bytes().split(b"\0") if a]
        except OSError:
            continue
        tail = argv[-6:]
        if "hermes" in " ".join(argv) and "update" in tail and "gateway" not in tail and p.name != str(os.getpid()):
            found.append((int(p.name), " ".join(x[:60] for x in tail)))
    return found


if not LOCK.exists():
    print("no lock file")
    sys.exit(0)

raw = LOCK.read_text().split("\n")
pid = int(raw[0].strip()) if raw and raw[0].strip().isdigit() else -1
print("lock pid:", pid, "alive:", pid_alive(pid) if pid > 0 else None)
run = update_running()
print("update procs:", run)
if pid > 0 and pid_alive(pid):
    print("owner alive; keeping lock")
    sys.exit(1)
if run:
    print("another update process is running; keeping lock")
    sys.exit(1)
backup = LOCK.with_suffix(".lock.stale-%d" % int(time.time()))
os.replace(LOCK, backup)
print("stale lock moved to", backup)
