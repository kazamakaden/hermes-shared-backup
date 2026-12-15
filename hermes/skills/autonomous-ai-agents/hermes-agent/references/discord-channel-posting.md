# Posting into a Discord Channel from a Gateway Session

A gateway session already *replies* through the platform adapter; posting into a
different channel needs an explicit tool call, and the available tools are split
by capability. Assume nothing about a tool that has not been called.

## Which tool does what

| Need | Tool |
|---|---|
| Read messages, search members, open a thread | `discord` plugin — `fetch_messages`, `search_members`, `create_thread` (no send action) |
| Server admin (channels, pins, roles, delete) | `discord_admin` — `list_channels`, `pin_message`, `add_role`, `delete_message` (no send action) |
| Send a message | hosted connector message tool (`connectors__<app>__CREATE_MESSAGE`) |
| Send when no message tool is loaded | `hermes send` on the box that holds the platform credentials |

A working moderation tool proves the bot can see the guild; it proves nothing
about your ability to send. Prove a post with a fetch, never with intent.

`PROVIDER_ERROR: Discord could not verify a requested resource in this server. One
Discord Bot connection covers one server.` means the connected bot belongs to a
*different* guild than the target channel. Retrying, reconnecting, or resending the
identical call cannot fix it — switch to a fallback that uses the gateway's own
token, and do not conclude that posting is impossible.

## Fallback: `{"op":"post"}` on a host bridge (sandboxed session, no host shell)

When the send connector is bound to another server and the sandbox has no shell on
the gateway host, the JSON ops bridge still posts with the executor's token and
never returns it:

```bash
ssh root@172.17.0.1 '{"op":"post","args":{"channel":"1570406459005739094","content":"..."}}'
```

- Build the payload with `json.dumps` and pass it as ONE argv element
  (`subprocess.run(["ssh", "-o", "BatchMode=yes", host, json.dumps(payload)])`), so
  quotes, backticks and newlines in the body cannot break shell quoting. The bridge
  parses the ssh *command argument*, not stdin.
- Measure `len(content)` first: content is truncated around 1900 characters.
- It answers `{"ok": true, "message_id": "..."}` — the id proves a message exists,
  not that the body survived. Fetch the channel back and compare what landed.
- A forced-command key leaves this as the only host-side route: a plain
  `ssh host 'anything'` returns `{"ok": false, "error": "bad json"}`.

## Fallback: `hermes send` from a host with credentials

A gateway session whose toolset has no send action (only `discord` read +
`discord_admin`) can still post: run the CLI on the machine that owns
`~/.hermes/.env` + `config.yaml`. It needs no running agent loop and never
prints the token.

```bash
# target is `platform:<channel_id>`; --file keeps Thai/markdown intact
hermes send --to discord:1570356108093169696 --file /root/hermes_shared/chunks/01.md
```

From a containerized terminal backend, that means SSH to the gateway host first
and use a bind-mounted path for the body (`/shared` → host
`/root/hermes_shared`); a file written inside the container's `/tmp` is
invisible there. Split long reports yourself into <1800-char chunk files
(`01.md`, `02.md`, … prefixed `**title · i/n**`), send them in a loop with a
1–2 s sleep between, then `fetch_messages` and confirm `1/n … n/n` all arrived
in order — that read-back is the only proof the channel got them.

## Procedure

1. **Resolve the channel id.** A `<#1234567890>` mention the user pastes *is* the
   channel id — pass those digits to `channel_id`. Do not try to fuzzy-match a
   display name from `list_channels`; names like `#in` are partial and ambiguous.
2. **Send through the connector tool.** A first-time
   `CONNECTION_REQUIRED` error is a setup gate, not a failure: call
   `manage_connections(action='connect', connectors=['discordbot'])`, give the
   user the returned `connect_url` (never open it yourself), wait for their
   confirmation, then retry the *same* send call unchanged.
3. **Verify by reading back.** `discord` `fetch_messages(channel_id, limit=3)` and
   confirm your `id` + `timestamp` at the top, then report the message id. The
   send call's own `success: true` is not proof the user can see it.

## Raw REST fallback with `curl` (bot token in `.env`)

When neither a connector nor `hermes send` is usable, POST to
`https://discord.com/api/v10/channels/<id>/messages` with `Authorization: Bot $DISCORD_BOT_TOKEN`.
Three failure modes are silent — the post succeeds with wrong content, so verify every time:

- **`-F "content=…"` on the command line truncates at the first inner `"`.** The shell closes the quoting, the rest
  becomes stray arguments (symptom: `curl: (6) Could not resolve host: in`), and Discord accepts a 335-char stub. Never
  put a long or quote-bearing body inline: write a small Python file that json-dumps
  `{"content": msg, "allowed_mentions": {"parse": []}}` to `/tmp/body.json` and send `-d @/tmp/body.json` with
  `-H 'Content-Type: application/json'`. Passing the arguments as a list (`subprocess.run([...])`, no shell) removes the
  quoting class of bug entirely.
- **`-F payload_json=@file` uploads the JSON as an attachment** and posts an empty message. `payload_json` takes a
  literal string, not a file.
- **Content and attachments need two messages.** Send the text with the JSON body, then a second call with
  `-F "content=<caption>" -F "files[0]=@/path/report.md"`. Check the response `attachments[].size`.

After any raw post, GET the message and assert the character count you intended — a truncated body returns `200` with an
`id`, so the id alone proves nothing.

## Content rules

- 2000 characters per message. Split long documents across messages.
- `flags: 4` (suppress embeds) keeps a command manual from sprouting link
  previews.
- Thai text is safe; fetched output may render it as `\u0e..` escapes — that is
  JSON encoding, not corruption.
- Post only where the user asked. A truncated channel marker ("write #in") is
  worth exactly one clarifying question; if they cancel, drop it.

## Writing a command manual into a channel

Manuals here are about *this* machine, not textbook prose.

1. Collect real values first: `command -v X`, `X --version`,
   `ls -l $(command -v X)` (symlink target), success and failure exit codes
   (`command -v X; echo $?` and the same with a bogus name).
2. Structure: what the concept is → real output from this box → why this command
   over the common alternative → runnable examples → numbered pitfalls,
   including things that do *not* exist (a flag value parsed as a resource name
   errors loudly and belongs in the pitfalls).
3. Thai prose with English commands and paths; bold headers, fenced code blocks.
4. Keep one machine per section: a container cannot see a CLI installed on the
   host, so state which box each verified value came from rather than mixing
   them.
