#!/usr/bin/env python3
"""run_dsh.py - call the host hermes-coder wrapper from inside the sandbox.

WHY THIS EXISTS
  dsh (@deepseek-ai/dsh) is installed on the VPS host, NOT in this container:
  `command -v dsh` fails locally. /root/.hermes/skills is a read-only mount.
  A container cannot add its own bind mounts, so no `-v` trick can put dsh here.
  Delegation is therefore always:  container -> ssh -> /usr/local/bin/hermes-coder -> dsh headless

WHAT IT DOES
  - maps a container workdir under /shared to the host path /root/hermes_shared
  - quotes the task safely and forwards it over SSH to the wrapper
  - parses the wrapper's JSON summary and fails loudly (with diagnostics) if the
    SSH hop dies, the wrapper times out, or the summary is unparseable

USAGE
  python3 run_dsh.py --dir /shared/job1 --label job1 --timeout 600 \
      "Implement X so every test in tests/test_x.py passes. Do not modify the tests."

  --dir must be under /shared (host /root/hermes_shared). /tmp is tmpfs and
  invisible to the host, so it is rejected.

EXIT CODES
  0 wrapper reported ok=true | 1 wrapper reported ok=false | 2 usage
  3 ssh hop failed | 4 no parseable JSON summary | 124 local ssh timeout
"""
import argparse
import json
import os
import shlex
import subprocess
import sys

CONTAINER_SHARED = "/shared"
HOST_SHARED = "/root/hermes_shared"

def map_dir(path: str) -> str:
    p = os.path.abspath(path)
    if p == "/tmp" or p.startswith("/tmp/"):
        print("run_dsh: refusing /tmp - tmpfs, the host cannot see it (use /shared/...)", file=sys.stderr)
        raise SystemExit(2)
    if p.startswith(CONTAINER_SHARED + "/") or p == CONTAINER_SHARED:
        return HOST_SHARED + p[len(CONTAINER_SHARED):]
    if p.startswith(HOST_SHARED):
        return p
    print(f"run_dsh: refusing {p} - workdir must live under {CONTAINER_SHARED} so the coordinator can verify it",
          file=sys.stderr)
    raise SystemExit(2)

def main() -> int:
    ap = argparse.ArgumentParser(add_help=True)
    ap.add_argument("--dir", required=True, help="workdir inside the container, under /shared")
    ap.add_argument("--label", default="task")
    ap.add_argument("--timeout", type=int, default=600, help="hard cap enforced by the wrapper")
    ap.add_argument("--engine", default="dsh", choices=["dsh", "claude"])
    ap.add_argument("--host", default=os.environ.get("DSH_HOST", "root@172.17.0.1"))
    ap.add_argument("--key", default=os.environ.get("DSH_KEY", "/root/.ssh/id_ed25519"))
    ap.add_argument("--json", action="store_true", help="print only the raw summary JSON")
    ap.add_argument("task", nargs=argparse.REMAINDER, help="task text (last arguments)")
    a = ap.parse_args()

    task = " ".join(a.task).strip()
    if not task:
        ap.error("task text is required")
    if not os.path.isdir(a.dir):
        return _fail(3, f"workdir not visible from the container: {a.dir}")

    host_dir = map_dir(a.dir)
    remote = " ".join(shlex.quote(x) for x in [
        "/usr/local/bin/hermes-coder", "--engine", a.engine, "--dir", host_dir,
        "--timeout", str(a.timeout), "--label", a.label, task,
    ])
    cmd = ["ssh", "-i", a.key, "-o", "BatchMode=yes", "-o", "ConnectTimeout=10",
           "-o", "ServerAliveInterval=15", "-o", "ServerAliveCountMax=4", a.host, remote]

    local_cap = a.timeout + 180
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=local_cap)
    except subprocess.TimeoutExpired:
        return _fail(124, f"ssh still running after {local_cap}s; the wrapper cap was {a.timeout}s. "
                          f"Do not resubmit - read {CONTAINER_SHARED}/coder-logs/ for the summary file.")

    if p.returncode == 255:
        return _fail(3, "ssh hop failed (255). stderr:\n" + p.stderr.strip())

    summary = None
    for line in reversed(p.stdout.strip().splitlines()):
        line = line.strip()
        if line.startswith("{"):
            try:
                cand = json.loads(line)
            except json.JSONDecodeError:
                continue
            if isinstance(cand, dict) and "ok" in cand:
                summary = cand
                break

    if summary is None:
        return _fail(4, "no parseable JSON summary from the wrapper. stdout tail:\n"
                        + p.stdout.strip()[-1200:] + "\nstderr:\n" + p.stderr.strip()[-800:])

    if a.json:
        print(json.dumps(summary, indent=2, ensure_ascii=False))
    else:
        print(f"ok={summary.get('ok')} engine={summary.get('engine')} exit={summary.get('exit_code')} "
              f"dur={summary.get('duration_sec')}s spend=${summary.get('spend_usd')} "
              f"({summary.get('spend_cny')} CNY)")
        dirty = (summary.get("dirty_before") or "").strip()
        print(f"dirty_before={'(clean)' if not dirty else dirty}")
        print(f"log={summary.get('log')}")
        tail = (summary.get("output_tail") or "").strip()
        if tail:
            print("--- engine tail ---")
            print(tail[-1500:])

    if not summary.get("ok"):
        print("REMINDER: ok=false means the engine's own exit was non-zero. Verification is still yours:"
              " re-run the suite and the structural gate before reporting anything.", file=sys.stderr)
        return 1
    print("REMINDER: ok=true is the engine's claim. Re-run the tests and the second gate yourself.",
          file=sys.stderr)
    return 0

def _fail(code: int, msg: str) -> int:
    print(f"run_dsh: {msg}", file=sys.stderr)
    return code

if __name__ == "__main__":
    sys.exit(main())
