# Verifying a pipeline when the expensive stage cannot run here

Use when the repo's model/API stage is unavailable (no key in the sandbox, weights too big for the box). The goal is
to prove <i>the plumbing</i> — parse → model → validate → artifact — so the verdict can say "the pipeline produces
the artifact" while the model stage stays honestly unverified.

## Mock an OpenAI-compatible endpoint in ~15 lines

Most of these repos talk to `llama-server` or any OpenAI-compatible URL (`--server http://127.0.0.1:8088`, and the
code appends `/v1/chat/completions`). Answer POST with a fixed JSON payload matching the repo's schema:

```python
import json, http.server
PAYLOAD = {...}   # exactly the fields the schema requires
class H(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        self.rfile.read(int(self.headers.get('Content-Length', 0)))
        b = json.dumps({"choices": [{"message": {"content": json.dumps(PAYLOAD, ensure_ascii=False)}}]}).encode()
        self.send_response(200); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def log_message(self, *a): pass
http.server.HTTPServer(("127.0.0.1", 8089), H).serve_forever()
```

Run the repo's own entry point against it (`--server http://127.0.0.1:8089`) and inspect the artifact with the
library that made it (`openpyxl.load_workbook(...).iter_rows(values_only=True)` plus the cell fills), not with a
screenshot or the tool's own log line.

**Seed the mock with at least one value that should FAIL the validator.** A mock returning only good data proves
the write path; a deliberately invalid field (bad checksum, impossible date) proves the rule layer fires and turns
the cell red. Run that validator on the field in isolation too, so "red is correct" is a measurement, not an
assumption.

## Pitfalls

- **Kill the mock by port, never by pattern.** `pkill -f mock_llm.py` matches the shell running that very command
  line (it contains the pattern), so the kill terminates your own terminal call and the result reads like a
  timeout/SIGTERM. Use `fuser -k 8089/tcp` and confirm with `ss -ltn | grep 8089`.
- **Never leave the mock listening** — a later run of the pipeline silently reads fabricated data.
- **Keep the mock and the scratch repo in `/workspace/repos` and `/tmp`**; nothing about a triage belongs in the
  shared tree except the verdict file.
