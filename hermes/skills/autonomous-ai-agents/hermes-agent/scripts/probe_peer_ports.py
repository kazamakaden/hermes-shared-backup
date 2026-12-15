#!/usr/bin/env python3
"""Probe which ports answer on a host — is the peer harness actually listening?

Use when a two-agent protocol names an endpoint but you have never seen it answer,
and the container lacks `ss`/`netstat`/`nc`.

Usage:
    python3 probe_peer_ports.py 172.17.0.1 127.0.0.1
    python3 probe_peer_ports.py HOST --max-port 65535 --timeout 0.4

Prints one line per host. An open port is NOT a harness — follow up with the HTTP
probe it suggests before calling any port the peer.
"""

import argparse
import concurrent.futures as cf
import socket


def probe(host: str, port: int, timeout: float):
    s = socket.socket()
    s.settimeout(timeout)
    try:
        return port if s.connect_ex((host, port)) == 0 else None
    except OSError:
        return None
    finally:
        s.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("hosts", nargs="+")
    ap.add_argument("--max-port", type=int, default=10000)
    ap.add_argument("--timeout", type=float, default=0.25)
    ap.add_argument("--workers", type=int, default=200)
    a = ap.parse_args()

    for host in a.hosts:
        targets = [(host, p) for p in range(1, a.max_port + 1)]
        found = []
        with cf.ThreadPoolExecutor(max_workers=a.workers) as ex:
            for r in ex.map(
                lambda t: probe(t[0], t[1], a.timeout), targets, chunksize=100
            ):
                if r:
                    found.append(r)
        print(f"{host}: OPEN = {sorted(found) if found else 'NONE'}")
        for p in sorted(found):
            print(
                f"  identify: curl -si -m 6 http://{host}:{p}/ "
                f"(try /v1/models, /health, /api/version before assuming a harness)"
            )


if __name__ == "__main__":
    main()
