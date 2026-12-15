# bothouse on the VPS (outside multi-CLI team bot)

Go binary, single machine: puts Claude Code / Codex / Gemini CLI / **dsh** into one Discord
group, one role hands out work, and a Markdown wiki is the shared memory. Complements the
Hermes roster — it does not replace it (no per-seat engines, no gates).

## Install and prerequisites

- `curl -fsSL https://raw.githubusercontent.com/zuiho-kai/bothouse/main/install.sh | sh` →
  `/root/.local/bin/bothouse` (prebuilt, no Go/Node needed).
- It will not configure anything until an agent CLI is installed **and logged in**: check with
  `bothouse setup clis`. On this VPS that is `dsh`; an empty list means the CLI is not on PATH
  (common when the binary is run from a sandbox that does not share the host filesystem).
- `/root` inside the Hermes sandbox is NOT the host's `/root`: a binary installed from the sandbox
  lands where the host cannot see it. Install and run it in the owner's own SSH shell.

## Setup without the browser wizard

`bothouse setup apply --json <file>` takes the whole config. Minimum that works for Discord:

```json
{"platform":"discord","language":"th",
 "discord":{"guild_id":"<server id>"},
 "roles":[{"token":"<bot token>","name":"Ka-Coder","project":"ka-coder",
           "agent_type":"dsh","work_dir":"/root/bothouse-roles/ka-coder"}],
 "gate":{"enabled":true,"mode":"addressed"},
 "allow_from":"<owner discord user id>"}
```

- `allow_from` without a value means the bots obey nobody; set the owner's user id.
- A `dsh` role is refused — "has no usable model key" — unless `DEEPSEEK_API_KEY` is exported in
  the same shell **or** the role carries `"provider":{"vendor":"deepseek","api_key":…}`.
  Read the key structurally from `.env` (`awk -F= '/^DEEPSEEK_API_KEY/{print $2}'`), never by
  echoing it into a command the owner pastes.
- Order that avoids a re-run: create the bot → open the printed `invite_url` and authorize it into
  the server → `setup apply` (it re-checks membership) → clear the remaining warnings.

## Run and verify

- `bothouse daemon install` (a supervised service); `bothouse daemon logs -f` until
  `discord: connected`. Never leave it in the foreground — it holds the terminal.
- Prove it end to end from the chat side, not from the log: look the bot up in the guild's member
  list, then `@` it in the channel.

## Traps that cost a round trip

- **The @mention is the Discord username, not the role name.** `setup apply` names the role
  `ka-coder` / "Ka-Coder", but the account is whatever the Developer Portal application is called
  (e.g. `Geo`). Tell the owner to mention the username, and confirm it in the member list first.
- **A pasted bot token is burned.** Hand it over through a mode-600 file (`/root/.bothouse-token`),
  never through chat; if it lands in chat, reset it in the Developer Portal and rewrite the file.
- **The shared wiki is the real prize** — written under `/root/wiki` with cron jobs for ingest /
  nightly reflection / weekly lint. That is the piece the Hermes roster lacks; read it before
  re-deriving team findings, and remember it lives on the host filesystem, not in `/shared`.
- **Cross-agent file exchange only works through `/root/hermes_shared`.** Bothouse roles run on the
  host; the Hermes sandbox sees only the shared tree, so a task meant to be co-worked needs its
  `work_dir` set under `/root/hermes_shared/...`.
- Optional intents (Server Members Intent) only affect join/leave events; chat works without them,
  so do not block the setup on that warning.
