# MCP auth, OAuth and scope problems

Two different mechanisms get called "MCP" and they fail differently. Diagnose which one you are on
before touching config.

| | Hosted connector | `mcp_servers` entry |
|---|---|---|
| Managed by | the gateway / portal | you, in `config.yaml` |
| Auth | OAuth grant with a **fixed scope set** | whatever token you supply (PAT, bearer) |
| Failure signature | tool call returns `PROVIDER_ERROR` / 403 "your token does not have permission" | 401 at the MCP URL |
| Fix for missing scope | cannot widen it — use the vendor's own MCP server | supply a PAT with the scopes you need |

A 403 that names a missing permission (e.g. "cannot list projects, use a Personal Access Token") is a
**scope** verdict, not a broken connection. Reconnecting the same OAuth grant reproduces it exactly.

## Wire an HTTP MCP server without putting the secret in config.yaml

`hermes config set` accepts dotted paths, including nested maps, and refuses unknown keys unless
`--force`. Config values expand `${VAR}` from `.env` at load time, so the file holds a reference, not
a secret:

```bash
hermes config set mcp_servers.<name>.url https://<vendor>/mcp
hermes config set "mcp_servers.<name>.headers.Authorization" 'Bearer ${VENDOR_TOKEN}'
```

Single-quote the second command so `${VENDOR_TOKEN}` is written literally instead of being expanded
by your own shell. Verify the write without printing the secret — load the YAML and compare to the
expected string, printing only a boolean:

```bash
python3 -c "import yaml;c=yaml.safe_load(open('/root/.hermes/config.yaml'));print(c['mcp_servers']['<name>']['headers']['Authorization']=='Bearer \${VENDOR_TOKEN}')"
```

## Prove the credential works BEFORE asking for a restart

A restart is the one step you cannot perform, so spend a request to make it worth theirs. Any HTTP
MCP server answers a JSON-RPC `initialize`; a 200 with `serverInfo` proves URL + token + transport in
one shot:

```bash
curl -s -o /tmp/probe.json -w '%{http_code}\n' -X POST https://<vendor>/mcp \
  -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"probe","version":"1"}}}'
```

Read the token from `.env` inside the probe (`TOK=$(grep '^NAME=' .env | cut -d= -f2-)`) rather than
pasting it into the command text, and never echo the variable.
- `200` + `serverInfo` → token and URL are good; only a restart stands between you and the tools.
- `401` → token rejected; do not restart, fix the credential first.

## OAuth via the portal: the localhost callback trap

Managed installs register an OAuth client whose `redirect_uri` is `http://127.0.0.1:<port>/callback`, and
Hermes listens on that port. **The browser and that listener must be the same machine.** A user on a
laptop or phone clicking the link produces no callback at all, and the flow silently stays pending.

- Confirm the listener: `ss -tlnp | grep <port>` — you should see `hermes` bound to `127.0.0.1:<port>`.
- Have them tunnel first, then click: `ssh -L <port>:127.0.0.1:<port> root@<host>`.
- Diagnose from the gateway log instead of guessing: `grep -iE 'mcp|oauth' ~/.hermes/logs/gateway.log`.
  `tools.mcp_oauth_manager` + `pending -> initiated` and **no** callback line means the browser step
  never landed; `HTTP/1.1 401` on the MCP URL before authorizing is expected, not a fault.
- The op state (`initiated` vs `active`) and the account list are the source of truth — re-check them
  rather than trusting that a click happened.

## Vendor endpoints that reject OAuth tokens are not outages

Several vendors expose "verify my API token" endpoints that accept only PAT-style credentials and
return 401 for a perfectly working OAuth grant. Treat a 401 from such a verify endpoint as evidence
about the *credential type*, never as proof the connection is broken. Use a real read call
(`LIST_*`, `GET /accounts`, a `SELECT` with a known ref) as the health check instead.

## Empty result sets: scope or genuinely empty

`success: true` with an empty list can mean either "no resources" or "scope does not cover them".
Distinguish with a second, differently-scoped read (account-scoped endpoint, memberships) before
reporting "your account is empty" to the user.

## Don't connect everything

Each connector adds tool schemas and, more importantly, grants write access to a real account. Connect
one, prove it with a read-only call, then decide about the next. Payment, CRM, and PII connectors are
the highest-risk, lowest-daily-value group — leave them dark unless the user names a concrete job.
