# Selecting MCP servers to install (fit, duplication, real disk cost)

The question is almost never "which MCP server is best". It is "which few are worth their footprint on THIS machine,
given what the agent can already do". Answer in that frame: candidates, evidence, what to skip and why, measured size.

## Procedure

1. **List what already exists before recommending anything.** Bundled/hosted catalog servers (context7, deepwiki,
supabase in this install) are already connected and cost **0 disk** — never "recommend" one the user already has.
Check the loaded toolset and `manage_connections(action='status')` first, plus `grep -n mcp_servers ~/.hermes/config.yaml`
and `hermes mcp list` on the host.
2. **Gather evidence that is measured, not curated.** Two useful sources, both auto-rebuilt:
   - `github.com/mcpbeat/best-mcp-servers` — real JSON-RPC handshakes every 15 min, install counts from npm/PyPI, and it
     lists "running but the source is gone" servers. Use it to check a candidate is alive and maintained.
   - `theagenticweekly.com/best/mcp-servers` — dated smoke tests (started, listed N tools, one call). Use the label
     (`Tested` vs `Reported`) when you quote it.
   Treat hand-edited `awesome-*` lists as unreliable: a large share of their entries point at deleted or archived repos.
3. **Measure size three ways; the package size alone lies.**
   ```bash
   npm view <pkg> version dist.unpackedSize dist.fileCount --json      # the server only, NOT its deps
   curl -s https://pypi.org/pypi/<pkg>/json | python3 -c \
     "import json,sys;d=json.load(sys.stdin);v=d['info']['version'];print(v,sum(u['size'] for u in d['releases'][v])//1024,'KB')"
   # real footprint, deps included — this is the number to quote
   npm install --silent --prefix /tmp/mtest/node <pkgs>;  du -sh /tmp/mtest/node
   uv pip install -q --target /tmp/mtest/py <pkgs>;      du -sh /tmp/mtest/py
   du -sh /tmp/mtest/node/node_modules/* | sort -h | tail -8   # find the dependency that dominates
   ```
   An `npm view` size of 2 MB can install as 200 MB: a database MCP pulled `@azure` (44 MB) and `@aws-sdk` transitively.
   Python servers run through `uvx` need no permanent install, so their cost is the wheel size plus the shared uv cache.
4. **Check for a maintained replacement before falling for an old npm name.** `@modelcontextprotocol/server-github` is
   the archived JS server; the live one is `github/github-mcp-server` (Go, MIT, hosted endpoint or a release binary —
   read the asset sizes from the releases API, Linux x86_64 was ~8.9 MB). PyPI carries fetch/git/time
   (`mcp-server-fetch|git|time`, ~11–37 KB wheels) while npm carries filesystem/memory/sequential-thinking/everything.
5. **Dedupe against built-in capability — the biggest saving is the server you do not install.** Hermes already has web
   search/extract, a real browser, memory, file tools, `gh`/git skills and Google Workspace via `gws`. A server that
   re-implements one of those buys quota limits and dependency weight, not capability. Browser-automation MCP servers
   additionally pull a Chromium build (~400–500 MB) and need a display — exclude them on a headless VPS unless the user
   has no other browser path.
6. **Sort candidates into install / skip, and say why for both.** A useful answer names 3–6 installs with their measured
   size, an explicit skip list with the reason (duplicate, paid tier, dependency bloat, unmaintained), and the total
   footprint versus the user's budget. Quote the measured `du` number, not a sum of package sizes.
7. **State what is still unmeasured.** Per-server disk use when you only measured the batch, and whether the server was
   actually handshake-tested against the user's real vault/repo, are separate facts — say so instead of implying a
   verified install.

## Rules that hold regardless of the candidate

- A free tier with a monthly call cap (e.g. 1,000 calls/month, then a per-seat plan) fails a "must be cheap" constraint
  even when the package is 250 KB — price the quota, not the download.
- Prefer hosted/remote endpoints over local installs when the user's constraint is disk: 0 bytes, same tools.
- A stated disk budget is a symptom, not a number: check `df -h /` first and answer against the real free space. A
  budget an order of magnitude larger than the free space ("not too much, around 600 GB" on a host with 17 GB free)
  usually means MB, or means "do not waste space" — plan for the plausible reading, quote the measured free space and
  the chosen footprint side by side, and say the mismatch out loud instead of quietly planning for the impossible one.
- Never present a package's unpacked size as its install size, and never present an install size you did not measure.
- Give the install command in the same line as the recommendation (`uvx mcp-server-git`, `npx -y <pkg> …`) so the answer
  is actionable; add MCP servers through `manage_connections` / `hermes mcp`, never by hand-editing config.
