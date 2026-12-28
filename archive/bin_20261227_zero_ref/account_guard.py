#!/usr/bin/env python3
"""account_guard.py — firewall บัญชี Google: personal vs work
mapping: default=personal · udontech=work
usage: account_guard.py check ACCOUNT SCOPE   (exit 0 = ok, 1 = block)
       account_guard.py list"""
import os, sys
sys.path[:] = [p for p in sys.path if os.path.realpath(p or ".") != os.path.dirname(os.path.abspath(__file__))]
import sys

SCOPES = {"default": "personal", "udontech": "work"}


def allowed(account, scope):
    return SCOPES.get(account) == scope


def main():
    a = sys.argv[1:]
    if not a or a[0] == "list":
        for k, v in SCOPES.items(): print(f"{k} = {v}")
        return 0
    if a[0] == "check" and len(a) >= 3:
        acct, scope = a[1], a[2]
        ok = allowed(acct, scope)
        print(("OK " if ok else "BLOCK ") + f"account={acct} scope={scope}")
        return 0 if ok else 1
    print(__doc__); return 2


if __name__ == "__main__":
    sys.exit(main())
