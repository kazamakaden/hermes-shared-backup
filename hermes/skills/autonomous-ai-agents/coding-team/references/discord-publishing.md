# Publishing team docs and evidence to a Discord channel

Kamin says "put this to #channel" — write the files first, then upload. Message text alone is not a delivery: the
attachments are the evidence he opens later.

```bash
set -a; . /root/.hermes/.env; set +a
curl -sS -X POST "https://discord.com/api/v10/channels/<CHANNEL_ID>/messages" \
  -H "Authorization: Bot $DISCORD_BOT_TOKEN" \
  -F "content=📋 **TEAMS.md** — one line saying what it is" \
  -F "files[0]=@/root/hermes_shared/TEAMS.md"
```

- `content` is capped at 2,000 characters: one-line caption with the file, then a separate plain-text summary so the
  channel is readable without downloading anything.
- For a long body build the payload in Python (`json.dumps({"content": open(path).read()})`) and post `-d @payload.json`;
  embedding JSON braces in a shell string collides with brace expansion and fails before the request is sent.
  Use curl for every Discord call on this host — a `urllib` request to the same endpoint answered 403.
- **Never leave backticks inside `-F "content=…"`.** Bash command-substitutes them before curl sees the string: a
  caption explaining a model edit had every backticked word replaced with `command not found` and posted
  half-empty. Write the caption to a file with `write_file` (`{"content": "…", "allowed_mentions": {"parse": []}}`)
  and send `-F "payload_json=</tmp/caption.json;type=application/json"`, or drop the backticks.
- **Repair a mangled message with PATCH, then read it back.** `curl -X PATCH /channels/<id>/messages/<msg_id>
  -d @/tmp/payload.json` replaces the body; confirm with a GET that the missing tokens are actually present and quote
  the returned character count — "patched" without the read-back is the same mistake as a POST with no id.
- Caption plus file in one message: `-F "payload_json=</tmp/card.json;type=application/json" -F "files[0]=@/tmp/sample.md"`.
  Add `"allowed_mentions": {"parse": []}` so a card never pings `@everyone` in a busy channel.
- **Discord caps attachments at 10 per message** — split a 13-file batch across two messages, roster/report/evidence first.
- **Read each message back as you post it**, not in one sweep at the end: a long publish runs out of tool iterations
  before the verification pass and the honest report then has to say "201 returned, channel not re-read".
  `GET /channels/<id>/messages/<msg_id>` right after each POST and quote the size the API returned — Discord may
  re-encode (46.5 KB on disk → 45,838 B attachment).
- Pinning needs `MANAGE_MESSAGES`; `PUT /channels/<id>/pins/<msg_id>` answers **204** on success, **403** without it.
  Read the status code instead of assuming, and on a real 403 tell the user to pin in the app.
- Regenerate rosters/cheat sheets from live state (`bin/team.sh`, the key names in `/root/.hermes/.env`, `dsh --version`)
  before publishing — a roster copied from memory drifts the moment a seat is added.
- A `curl` exit code is not proof of delivery; report message ids, filenames and byte sizes, or say plainly that the
  read-back did not happen.

## Posting into a channel Kamin names from chat (`<#id>`)

When he points at a channel ("report in to <#123…>"), the Discord connector tool is the short path — no token, no
curl, and it returns the created message object as the read-back:

```
tool_search  → connectors__discordbot__CREATE_MESSAGE
call         channel_id="157…" content="<gated Thai report>"
→ { id: "157…", channel_id: "157…", timestamp: "…", content: "…" }
```

- **Gate the text before sending** (`check_output.py --file … --nums …`): a report to the team channel is an outgoing
  artifact like any other, and the superlative/`100%`/number filters fire on it.
- Keep the body under 2,000 chars; split into a status message plus a detail message rather than trimming the numbers.
  In practice chunk to ≤~900 chars when the text mixes Thai, backticks and em dashes: payloads around 1–2 k chars came
  back as a schema-shaped error (`requires a 'name'`) that has nothing to do with the arguments, while the same content
  sent as several short messages each returned an id. Chunk first, then verify each id — do not spend turns resending a
  long body that the transport keeps rejecting.
- Quote the returned `id` (and channel id) in the chat reply — that object *is* the confirmation; do not claim
  "posted" without it, and do not re-post the whole body back into the chat.
- For a multi-part report (what changed · team status · roster rename), send one message per topic, each with its own
  id; a single 4,000-char wall gets skimmed and the ids cannot be cited per topic.

## Two ways a "successful" POST delivers nothing

- **`payload_json=@file` uploads the file instead of reading it.** Without `files[]` the JSON lands as an attachment
  and the message body is empty — the API still returns an id, the channel shows no caption, and an "id present"
  check passes. The payload form is `payload_json=</tmp/caption.json;type=application/json` (`<`, never `@`), or
  simply `-H "Content-Type: application/json" -d @/tmp/payload.json`, which skips multipart entirely.
- **A double quote inside `-F "content=…"` ends the shell string.** The caption truncates silently, the tail is handed
  to curl as extra arguments (`curl: (6) Could not resolve host: in`), and the POST still returns 200 with a short
  body. Build the caption in Python and pass it as a single argv element
  (`subprocess.run([..., "-F", f"content={msg}", ...])`, no shell) or send it as a JSON payload file — never
  interpolate it into a shell-quoted `-F`.
- **Never attach the payload file.** `-F "files[0]=@/tmp/payload.json"` publishes your caption JSON into the channel
  next to the report.
- **Compare lengths on read-back, not just the id.** `GET …/messages/<id>` and check `len(content)` against what you
  sent: a truncated or empty caption returns the same 200 and the same id as a good one.
- **Split text and files when the caption contains punctuation you do not control:** one JSON-bodied message for the
  text, a second multipart message (`-F content=… -F files[0]=@…`) for the attachments.
