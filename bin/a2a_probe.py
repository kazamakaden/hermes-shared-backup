#!/usr/bin/env python3
"""Send one A2A SendMessage to a local peer and print the reply text.
usage: a2a_probe.py <port> <text> [peer_name]
"""
import json, sys, urllib.request

port = int(sys.argv[1])
text = sys.argv[2] if len(sys.argv) > 2 else "ping"
peer = sys.argv[3] if len(sys.argv) > 3 else "peer"

payload = {
    "jsonrpc": "2.0", "id": 1, "method": "SendMessage",
    "params": {"message": {"messageId": "probe1", "role": "ROLE_USER", "parts": [{"text": text}]}},
}
req = urllib.request.Request(f"http://127.0.0.1:{port}/", data=json.dumps(payload).encode(),
                             headers={"Content-Type": "application/json"})
try:
    with urllib.request.urlopen(req, timeout=180) as r:
        d = json.loads(r.read().decode())
    task = d.get("result", {}).get("task", {})
    st = task.get("status", {})
    print("peer:", peer, "| task:", task.get("id"), "| state:", st.get("state"))
    for p in st.get("message", {}).get("parts", []):
        print("reply:", (p.get("text") or "")[:600])
except Exception as e:  # noqa: BLE001
    print("ERR:", type(e).__name__, str(e)[:200])
