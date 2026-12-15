# Multi-bot Discord team on Hermes Bot Mode

Kamin's ask, in his words: several agents with different jobs, visible in **one Discord channel**, seen
talking to each other. The answer is Hermes' own **Bot Mode** — not another third-party stack. Bothouse and
DS-Bot were installed, tried and removed; Bot Mode is what replaced them.

## What Bot Mode is

- A **Bot is a Hermes profile**: its own role, model, memory, skills, credentials, avatar and chat history
  under `~/.hermes/profiles/<name>/`. No container, no daemon, no extra runtime.
- Bots tab ships in the desktop app (on by default). CLI parity: `hermes -p <bot> chat`, and Bot routines
  appear in `hermes cron list` as `[bot:<name>] <routine>`.
- Group chats: @-mentioned Bots answer; every Bot answers when nobody is mentioned; a round ends when a full
  pass stays silent. Teammates can hand off to the primary Bot with `@hermes`.
- Loop control: `gateway.bot_loop_guard.max_hops` (default 4) caps bot-to-bot messages per exchange;
  `bot_replies_expect_reply: true` lets a bot answer another bot's reply; `enabled: false` disables the rules.

## Standing decisions for this user

- Preferred team shape: **3 Bots** — coder / writer / reviewer — one Discord channel, loop guard left at
  default. He wants to read the whole exchange in the channel, not in DMs.
- One Discord bot token per Bot (Developer Portal → New Application → Bot → Reset Token, and invite each
  into the same guild). Tokens go into that profile's `.env`, never into chat.
- Memory is per-profile: there is no shared wiki across Bots. Share data through a bind-mounted directory
  (`/root/hermes_shared` on the VPS) instead of pretending memory is common.

## Procedure

1. Create one profile per role: `hermes profile create <name>` (or the desktop’s Create Bot). Pin the model
   per Bot in Advanced — different Bots may run different models; unset inherits the launch profile.
2. Give each Bot its Discord token in `~/.hermes/profiles/<name>/.env` and its own guild/allowlist config;
   pin the model in that profile, not globally.
3. Invite every Bot into the same channel and keep `gateway.bot_loop_guard` explicit in config.
4. Verify from the CLI before touching Discord: `hermes -p <bot> chat -q "ping"` answers on the pinned model;
   then @ each Bot in the channel and confirm a two-hop exchange lands.

## Reaching the Bots tab when the team lives on a headless VPS

Kamin runs the team on the VPS and browses from Windows, so the desktop UI is reached through the gateway's
browser workspace, not a local install:

1. On the VPS: `hermes config set webapp.enabled true` (host stays `127.0.0.1:9120`), then the owner restarts
   the gateway — that restart is the one step the agent cannot run.
2. On the client, keep a tunnel open: `ssh -N -L 9120:127.0.0.1:9120 root@<vps>`.
3. On the VPS: `hermes webapp` prints a **one-use** sign-in link (valid ~60 s). Open it in the client browser;
   reloads keep the sign-in, a bare URL does not.
4. The Bots tab then lists every profile on that host (default, coder, writer, reviewer, …).

- Clicking a Bot can fail with **"This gateway does not serve profile 'X', so this tab cannot open it"** —
  that is the parked-profile symptom (a leftover `gateway.standalone` / orphan gateway owning the profile),
  not a Desktop bug. Clear it with the parking procedure in `discord-bots.md`.
- Bot Mode is a **UI over profiles**: a Bot existing in that roster is not by itself a live Discord account.
  The transport side (tokens, allowlists, one-mention-per-message) is `discord-bots.md`; say so instead of
  promising three Discord bots from Bot Mode alone.

## Pitfalls

- **Never restart the gateway from inside a gateway session** (`hermes gateway restart|stop`, `systemctl …
  hermes-gateway`, detached wrappers): the lifecycle guard refuses it and SIGTERM kills the command. Do the
  config change, then hand the owner `systemctl --user restart hermes-gateway` — say plainly that this is the
  step you cannot perform.
- **A config write is not a live change.** A running gateway keeps the config it loaded at startup; verify
  behaviour after the owner's restart, not the stored value.
- **Discord bots ignore other bots by default.** Bots only talk to each other once the receiving side accepts
  bot-authored messages and loop-guard is configured; if a cross-bot @ gets silence, this is the first thing
  to check — not the model.
- **Sandbox `/root` is not the VPS `/root`.** Config edits belong to the owner's shell; from a Docker-backed
  session write a script into `/root/hermes_shared/out/` and give him one `bash …` command.
- Do not reinstall bothouse or DS-Bot to get "bots in a group". Those stacks duplicate this feature and each
  cost ~2.5–3 GB of disk plus an upgrade path (dsh hooks/patches) that has to be re-applied.
