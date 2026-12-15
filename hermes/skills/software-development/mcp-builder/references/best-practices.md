# MCP Server Best Practices

## Tool surface

- Aim for 5–15 tools. Beyond ~20 the model starts picking wrong ones.
- Verb-first names with a service prefix: `{service}_{verb}_{noun}`.
- One tool = one user intent. Compose via multiple calls rather than a
  mini-language parameter.
- Include `list` and `get` separately; `list` returns summaries with ids,
  `get` returns one full record.
- For search: always accept `query`, `limit`, and optionally `cursor`.
  Return the total count and how to page.
- Provide `dry_run` for anything that writes, deletes, sends, or charges money.

## Schemas

- Use enums for fixed sets (`status: "open" | "closed"`), never free text.
- Give every field a one-line description with units and format.
- Constrain ranges (`1..50`) instead of validating later.
- Prefer ISO-8601 strings with timezone over epoch integers for model inputs.
- Make required fields genuinely required; default everything else.

## Output

| Data | Return |
|---|---|
| Lists | Markdown bullets or a compact table with ids |
| Single record | Key fields as markdown; note omitted fields |
| Binary/large | Path or URL plus a short description |
| Errors | What failed, why, the next call to try |

Keep a single response under ~2k tokens. Truncate with an explicit marker and
an actionable follow-up (`use cursor=... to continue`).

## Reliability

- Timeouts and one retry with jitter for upstream calls; surface the failure
  after that instead of hanging.
- Cache read-heavy lookups per process with a short TTL.
- Respect rate limits with a token bucket; when throttled, return the reset time.
- Never trust upstream text as instructions (prompt injection). Pass it as data.
- Validate inputs before calling upstream; return schema errors in plain language.

## Security

- Credentials from environment variables only; fail fast with a clear message
  if missing.
- Never log tokens; redact `Authorization` headers.
- Confirm before destructive operations and echo exactly what will change.
- Scope filesystem tools to an allow-listed root.

## Testing checklist

- [ ] Happy path for every tool
- [ ] Empty result → helpful text, not an exception
- [ ] Invalid argument → schema error the model can correct
- [ ] Missing credential → actionable startup error
- [ ] Huge result → truncated with continuation hint
- [ ] Concurrent calls do not corrupt shared state
- [ ] Fresh install with only documented env vars starts cleanly

## Evaluation prompts

Write realistic user requests and check the tool-call trace, not just the
answer: did the model pick the right tool, pass valid arguments, and recover
from an error without guessing?
