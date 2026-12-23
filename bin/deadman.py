#!/usr/bin/env python3
"""deadman.py — external dead-man's switch ping (cron every 15 min).

Reads the heartbeat URL from /root/hermes_shared/.healthcheck_url (one line, e.g. a
Healthchecks.io ping URL like https://hc-ping.com/<uuid>). If the file is missing or
empty the script exits quietly (so it is safe to leave installed).
"""
import pathlib, subprocess, sys, time

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
URLF = SH / ".healthcheck_url"
LOG = SH / "logs" / "deadman.log"


def main():
    if not URLF.exists():
        print("deadman: no healthcheck url set (create .healthcheck_url)")
        return 0
    url = URLF.read_text(errors="replace").strip().splitlines()
    url = url[0].strip() if url else ""
    if not url.startswith("http"):
        print("deadman: url missing/empty")
        return 0
    r = subprocess.run(["curl", "-fsS", "-m", "15", "-o", "/dev/null", "-w", "%{http_code}", url],
                       capture_output=True, text=True, timeout=30)
    code = (r.stdout or "").strip() or "000"
    try:
        LOG.parent.mkdir(parents=True, exist_ok=True)
        with LOG.open("a") as f:
            f.write(f"{time.strftime('%F %T')} code={code} rc={r.returncode}\n")
        # keep log small: rotate if > 200 KB
        if LOG.stat().st_size > 200_000:
            LOG.write_text(LOG.read_text(errors="replace")[-50_000:])
    except OSError:
        pass
    print(f"deadman: http={code} rc={r.returncode}")
    return 0 if r.returncode == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
