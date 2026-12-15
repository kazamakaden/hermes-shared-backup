#!/usr/bin/env python3
"""Run a command (dev server), wait until it is ready, then run a test script.

Usage:
  run_with_server.py --port 3000 --cmd "npm run dev" -- python3 test.py
  run_with_server.py --url http://127.0.0.1:3000/health --cmd "..." -- test.py

The test's exit code is returned. The server and its whole process group are
terminated on exit, including on Ctrl-C or timeout.
"""
import argparse, os, signal, socket, subprocess, sys, time, urllib.request

def port_open(port, host="127.0.0.1"):
    with socket.socket() as s:
        s.settimeout(1)
        return s.connect_ex((host, int(port))) == 0

def url_ready(url):
    try:
        with urllib.request.urlopen(url, timeout=2) as r:
            return 200 <= r.status < 500
    except Exception:
        return False

def wait_ready(port, url, timeout):
    deadline = time.time() + timeout
    while time.time() < deadline:
        if url:
            if url_ready(url):
                return True
        elif port_open(port):
            return True
        time.sleep(0.25)
    return False

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cmd", required=True, help="server command to run")
    ap.add_argument("--port", type=int, help="port to poll")
    ap.add_argument("--url", help="URL to poll instead of a bare port")
    ap.add_argument("--timeout", type=float, default=60.0)
    ap.add_argument("test", nargs=argparse.REMAINDER, help="-- test command")
    a = ap.parse_args()
    if not a.port and not a.url:
        ap.error("one of --port or --url is required")

    server = subprocess.Popen(a.cmd, shell=True, start_new_session=True,
                              stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
    try:
        if not wait_ready(a.port, a.url, a.timeout):
            print(f"server not ready after {a.timeout}s: {a.cmd}", file=sys.stderr)
            return 3
        print(f"server ready (pid {server.pid})", flush=True)
        test = [x for x in a.test if x != "--"]
        if not test:
            print("no test command given; server left running", file=sys.stderr)
            return 2
        return subprocess.call(test)
    finally:
        try:
            os.killpg(server.pid, signal.SIGTERM)
            server.wait(timeout=10)
        except Exception:
            try:
                os.killpg(server.pid, signal.SIGKILL)
            except Exception:
                pass

if __name__ == "__main__":
    sys.exit(main())
