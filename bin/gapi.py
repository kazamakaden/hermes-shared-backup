import runpy, socket, sys
# บังคับ IPv4: Python/httplib2 บน VPS นี้ค้างที่ IPv6 handshake ไป Google APIs
_orig = socket.getaddrinfo
socket.getaddrinfo = lambda *a, **k: [r for r in _orig(*a, **k) if r[0] == socket.AF_INET]
GAPI = "/root/.hermes/hermes-agent/skills/productivity/google-workspace/scripts/google_api.py"
sys.argv = [GAPI] + sys.argv[1:]
runpy.run_path(GAPI, run_name="__main__")
