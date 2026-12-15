---
name: mcp-builder
description: "Build MCP servers in Python or TypeScript."
version: 1.0.0
author: Hermes Agent (adapted from anthropics/skills)
license: Apache-2.0
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [mcp, model-context-protocol, fastmcp, tools, api, typescript, python]
---

# MCP Server Development

Build MCP servers whose tools an LLM can actually use: discoverable names,
typed inputs, honest errors, and outputs sized for a context window. Read
`references/best-practices.md` before designing the tool surface; it holds the
checklist that separates a demo from a server worth installing.

## When to Use

- Wrapping a REST API, database, CLI, or local service so an agent can use it.
- Extending Hermes with a capability that ships as an MCP server.
- Reviewing or fixing an existing MCP server whose tools the model misuses.

## Workflow

### 1. Research the target

- Read the real API docs (auth, pagination, rate limits, error shapes). Do not
  design against a guessed surface.
- Write down 5–10 concrete tasks a user would ask for ("find open PRs touching
  auth", "create an issue from this paragraph"). These become your tools and
  your tests.
- Note what is expensive, destructive, or irreversible. Those operations need
  explicit confirmation or a dry-run mode.

### 2. Design the tool surface

- **Name**: `{service}_{verb}_{noun}` — `github_list_issues`,
  `db_describe_table`. Consistent prefixes let the model find tools fast.
- **One intent per tool.** `search` and `fetch` beat a single `do_request`
  with a query language the model must learn.
- **Typed schema, every field described**, plus one realistic example in the
  description. Enums instead of free strings where possible.
- **Defaults that work**: page size 10–20, sane timeouts, ascending order.
- **Return markdown or compact JSON**, not raw API dumps. Truncate long fields
  and tell the model what was cut (`"... 412 more; use cursor"`).
- **Errors are instructions**: say what failed, why, and the next call to try.
  Never return `400 Bad Request` and stop.

### 3. Implement

Python (FastMCP, `uv add mcp` or `pip install mcp`):

```python
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("notes")

@mcp.tool()
def search_notes(query: str, limit: int = 10) -> str:
    """Search notes by full text.

    Args:
        query: words to match, e.g. "renewal contract".
        limit: max results, 1-50 (default 10).
    """
    rows = db.search(query, limit=min(max(limit, 1), 50))
    if not rows:
        return f"No notes matched {query!r}. Try fewer words or a broader term."
    return "\n".join(f"- {r['title']} (id={r['id']}, {r['updated']})" for r in rows)

if __name__ == "__main__":
    mcp.run()  # stdio; use transport="streamable-http" for remote
```

TypeScript (`npm i @modelcontextprotocol/sdk zod`, Node 18+):

```ts
import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import { z } from "zod";

const server = new McpServer({ name: "notes", version: "1.0.0" });

server.registerTool(
  "search_notes",
  {
    title: "Search notes",
    description: "Search notes by full text. Example: query=\"renewal contract\"",
    inputSchema: { query: z.string(), limit: z.number().int().min(1).max(50).default(10) },
  },
  async ({ query, limit }) => ({
    content: [{ type: "text", text: await search(query, limit) }],
  }),
);

await server.connect(new StdioServerTransport());
```

Rules that matter more than the framework: credentials from env vars only,
never logged; log to **stderr** (stdout is the protocol channel); no stdout
prints, no progress bars; initialise clients lazily so startup stays fast.

### 4. Test like a model

```bash
npx @modelcontextprotocol/inspector python server.py   # interactive UI
```

Then a scripted pass over your 5–10 tasks: bad input, empty results, huge
results, expired auth, rate limit. Confirm the error text tells the model what
to do next. Verify the server starts from a clean environment with only the
documented env vars set.

### 5. Install in Hermes

```bash
hermes mcp add notes --command "uvx --from /path/to/notes-server notes-mcp"
hermes mcp test notes
hermes mcp list
# remote:
hermes mcp add notes --url https://notes.example.com/mcp
```

Tools appear as `mcp_notes_search_notes`. Config changes need an agent restart
— never hand-edit `config.yaml`; use `hermes mcp add` so the file stays valid.
Docs: `/user-guide/mcp` on hermes-agent.nousresearch.com.

## Pitfalls

- Printing to stdout inside a stdio server corrupts the protocol stream.
- Tool descriptions written for humans ("interact with the notes system") give
  the model nothing to match on.
- Returning the full upstream payload blows context; page and truncate.
- A destructive tool with no confirmation path will eventually be called by
  accident. Add `dry_run=True` defaults.
- Long-running tools hit the 120 s default timeout — raise `timeout` in config
  or make the tool async/poll-based.
- Secrets in tool output leak into logs and model context. Redact at the source.

## Verify

- [ ] `hermes mcp test <name>` connects and lists tools
- [ ] Every documented task completes through the tools alone
- [ ] Empty/error cases return actionable text
- [ ] Stdout is clean; logs go to stderr
- [ ] No credentials in any response
