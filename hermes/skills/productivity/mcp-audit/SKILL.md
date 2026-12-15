---
name: mcp-audit
description: Use when auditing MCP servers for token cost.
version: 1.0.0
author: Agent Ka
license: MIT
metadata:
  hermes:
    tags: [mcp, tokens, cost, audit]
    related_skills: [engine-failover, order-precheck]
---

# MCP Audit

## When to Use

- Before connecting a new MCP server, or when deciding whether to remove one.
- When answers get slower, vaguer, or free-tier 429s spike (token overhead is a quota cost too).
- When someone proposes replacing a CLI call with an MCP server.

Every connected MCP server injects its tool definitions into **every** turn. Measured cost is up to 18,000 tokens per turn per server, and useful behaviour degrades past 5–7 servers. Audit before adding, audit again when answers get slower or vaguer.

## Procedure

1. **List what is connected.** Call `tool_search` for each known server name; every hit named `mcp__<server>__<tool>` is one exposed tool.
2. **Count tools per server** and estimate load: `tokens ≈ len(json_schema_of_all_tools_of_that_server) / 4`. Keep the raw `tool_describe` output — it is the evidence, not a guess.
3. **Apply the ceiling.** Five servers is the working limit for this profile (three are already connected: supabase, context7, deepwiki). Above it, remove the server with the worst token-per-useful-call ratio.
4. **Prefer CLI when the job is one shell command.** MCP costs 4–32× the tokens of the equivalent CLI at the same volume (10,000 ops: ~$3.20 CLI vs ~$55.20 MCP). `gh`, `curl`, `psql` beat their MCP twins for single calls.
5. **Never install an unvetted server.** Prompt injection and tool poisoning are the documented failure modes (AWS Security Bulletin 2026-047-AWS). Remote servers need OAuth 2.1/OIDC, least privilege, and a gateway if several are in use.
6. **Record the verdict** in `/root/hermes_shared/growth/` as one table: server · tools · est. tokens · decision (keep / drop / CLI instead).

## Rules

- A server that is never called still costs its tokens on every turn — idle servers are pure waste.
- Measure with `tool_describe`, never estimate from memory.
- Do not add a server to replace something the terminal can already do.
- If the team runs on free engines, token overhead is also a quota cost: fewer servers means fewer 429s.

## Replace before you remove

An idle MCP server can be dropped only after its capability exists somewhere else. Build the replacement first, prove it on a real query, then remove the server — never the other way round.

Pattern that works on this host:
- docs lookup → `bin/docs_local.py` (search + cache in `kb/docs/`, 60KB per file, 5MB cap)
- repo understanding → `bin/repo_local.py` (GitHub API, README + root listing, 80KB cap, never clone)
- database → `bin/db_local.py` (Supabase Management API with `SUPABASE_ACCESS_TOKEN`)
- shell/file/git work → `terminal`, `gh`, `git` (4–32× cheaper than the MCP twin)

Keep every cached artefact small and pruned; a replacement that quietly grows to hundreds of MB defeats the purpose. Verify with one real call and keep the output as evidence before declaring the swap done.

## Disabling a server

- Edit the server's entry under `mcp_servers:` in `config.yaml` and add `enabled: false` (a server added by hand often
  has no `enabled:` key at all — create it). Back up the file with a timestamp first, then re-parse it
  (`yaml.safe_load`) and print the resulting `{name: enabled}` map as the proof.
- **The tools stay loaded until the gateway restarts.** The session that disabled them keeps seeing
  `mcp__<server>__*` and every tool-describe/eval will report them as present; do not claim the token saving from the
  config edit alone — say it takes effect on restart.
- Re-check the replacement's own footprint after the swap (`du -sh` on its cache dir) and record what is left
  connected in the verdict table, so a later audit does not re-audit a server that is already off.

## Output

One table plus one line: `ตัดสิน: เก็บ N ตัว · ถอด M ตัว · ใช้ CLI แทน K ตัว`.
