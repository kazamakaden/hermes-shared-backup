---
name: bothouse-bridge
description: "Operate Kamin's bothouse Discord agent bridge (Geo)."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [discord, agent-bridge, dsh, bothouse, vps, setup]
    category: autonomous-ai-agents
---

# bothouse Discord agent bridge

## When to Use

Kamin asks to install, configure, re-model, restart or debug the Discord bot that runs coding agents
for him (`@Geo`, role name **Ka-Coder**), or mentions `bothouse`, a Discord agent group with a lead
role and a shared wiki. Repo: `zuiho-kai/bothouse` (Go, Apache-2.0). It complements the Hermes roster
in `coding-team` — it does not replace those seats.

## Install and run

- Prebuilt binary, no Go/Node needed:
  `curl -fsSL https://raw.githubusercontent.com/zuiho-kai/bothouse/main/install.sh | sh` →
  `/root/.local/bin/bothouse`.
- Run as a service, never in the foreground: `bothouse daemon install`, then
  `bothouse daemon logs -f`. `discord: connected bot=Geo#1728` = online.
  `daemon restart|status|stop|autostart on` manage it.
- Config: `~/.bothouse/config.toml`; per-role dsh patch `~/.bothouse/dsh/<project>.patch.yml`;
  persona `~/bothouse-roles/<project>/AGENTS.md`; shared wiki `~/wiki`.

## First-time setup (non-interactive)

`bothouse setup apply --json <file>`; `setup apply -h` prints every field. Discord minimum:

```json
{"platform":"discord","language":"th",
 "discord":{"guild_id":"<guild>"},
 "roles":[{"token":"<bot token>","name":"Ka-Coder","project":"ka-coder",
           "agent_type":"dsh","work_dir":"/root/bothouse-roles/ka-coder"}],
 "gate":{"enabled":true,"mode":"addressed"},
 "allow_from":"<owner discord user id>"}
```

- `gate.mode:"addressed"` = answers only when @-mentioned (right choice for a shared server).
- `allow_from` = only that Discord user can command the bot; omitting it falls back to the app owner.
- Blocking failure `bot_not_in_guild`: open `invite_urls[0]`, authorize into the server, then re-apply.
- A dsh role without a key is refused (`DEEPSEEK_API_KEY is missing`): export the key in the same
  shell before `setup apply`, or pass `provider` explicitly.
- First success prints `"ok": true, "saved": true` and writes persona, hooks, wiki and crons.

## Swapping the model of an existing role

`setup apply` refuses on re-runs: `ka-coder is an existing DSH role: change its model in DSH's own
config`. Use the provider CLI instead:

```
bothouse provider add -project ka-coder -name openrouter \
  -api-key "$OPENROUTER_API_KEY" -base-url https://openrouter.ai/api/v1 \
  -model inclusionai/ling-3.2-flash:free
bothouse daemon restart
```

- Vendors offered by `bothouse setup matrix`: `deepseek`, `openrouter`, `siliconflow`, `minimax`,
  `minimax-intl`, `local`. **Groq is not supported** — dsh relays need an Anthropic-compatible
  endpoint and Groq is OpenAI-compatible, so translate "switch to Groq" into "OpenRouter free model".
- Free OpenRouter models advertising tools: `inclusionai/ling-3.2-flash:free`,
  `nvidia/nemotron-3.5-lightning:free`, `baidu/ernie-5.5-flash-preview:free`. Re-derive the list with
  `curl -s https://openrouter.ai/api/v1/models` and keep entries whose `pricing.prompt` and
  `pricing.completion` are `"0"` (public, no key).
- `provider remove -project … -name …` before `add` keeps it idempotent.
- **`provider add` only registers the provider; it does not change what the role runs.** The CLI says
  `To activate: use /provider switch <name> in chat`, which writes the project's active provider
  (`[projects.agent] provider = "<name>"` inside the `[[projects]]` array of `~/.bothouse/config.toml`,
  next to `[[projects.agent.providers]]`). For a **dsh** role the model still comes from DSH's own llm
  config (`~/.bothouse/dsh/<project>.patch.yml` plus dsh's profile), so after a successful switch + daemon
  restart + `/model` the bot can still answer on DeepSeek. Verified: three attempts (add, `/provider switch`,
  hand-editing the active provider) all left the model unchanged.
- Therefore make **one** attempt — add → `/provider switch` → `daemon restart` → `/model`. If `/model`
  still shows the old model, stop looping and tell the owner the model is DSH-owned, offering either
  keep-the-current-model (cheap and already keyed) or a dsh-config edit. A model swap is not worth more
  turns than that: the bridge already works with its default model.
- `bothouse model set <id> --project <p>` needs the agent's own turn (`CC_PROJECT`/`CC_SESSION_KEY`); from
  a plain SSH shell it errors out.
- When grepping `config.toml` for the active provider, a bare `provider = ""` usually belongs to
  `[speech]`, `[tts]` or `[image_gen]` — list the section headers (`grep -nE "^\["`) before concluding
  the project has no provider selected.

## Talking to it

- Mentions use the **Discord username** (`@Geo`), not the role name — say so or Kamin looks for the
  wrong bot.
- **When he asks to see two agents talking in one channel, put the mention inside your own reply text**
  (`<@1571874059711553637>` = Geo, resolved from `discord_admin member_info`). The gateway delivers that
  reply, Geo's `gate.mode:"addressed"` fires, and its answer lands in the same channel where Kamin can see
  the exchange. The hosted `connectors__discordbot__CREATE_MESSAGE` path is scoped to the guild its one
  connection belongs to and answers `One Discord Bot connection covers one server` for a channel in another
  guild — that is a routing limit, not a permission bug, so do not spend turns debugging it.
- Ask Geo a bounded question (2 items, a length cap, and an explicit invitation to disagree) so the visible
  exchange carries content instead of greetings.
- `discord_admin`'s description lists `fetch_messages` but its action enum does not accept it; read the
  channel back with the `discord` plugin's `fetch_messages(channel_id)` when you need to confirm the bot
  actually answered.
- Never ask the bot which model it runs; it guesses. Read `provider list` or the dsh patch — a reply
  from the bot is not evidence of a swap. After `provider add`, the live session can still be bound to
  the old model until a new session starts, so offer `bothouse session new --after-turn` (or a daemon
  restart) and prove the change with `provider list` + `check-geo-model.sh`, not with chat.
- Server Members Intent off only disables join/leave events; chat still works. Enable it in the
  Developer Portal → Bot, then `bothouse daemon restart`.

## Driving Kamin's VPS from chat without paste damage

Long or secret-bearing one-liners do not survive the trip into his shell: the chat redacts `KEY=`-style
patterns (breaking quotes and `grep` lines) and multi-line pastes turn into `>` continuation prompts or
`syntax error near unexpected token '('`.

- Write a **script into the shared tree** (`/shared/out/<task>.sh` in the sandbox =
  `/root/hermes_shared/out/<task>.sh` on the VPS), `bash -n` it, read secrets at runtime
  (`awk -F= '/^OPENROUTER_API_KEY/{print $2}' /root/.hermes/.env`), and give the owner exactly one
  command: `bash /root/hermes_shared/out/setup-geo-openrouter.sh`.
- Build JSON inside the script with `python3`, not `printf` typed into the terminal.
- The sandbox's `/root` is NOT the VPS's `/root`; only `/shared` (and `/workspace`) are the same
  filesystem. A file placed in the sandbox home does not exist for the owner.
- Before promising another heavy stack on the VPS, read free disk through the host bridge instead of
  guessing: `ssh root@172.17.0.1 '{"op":"status"}'` returns `df` (measured 38 G total, ~12 G free).
  A Docker agent stack costs ~2.5–3 GB with build cache, so state that budget and offer
  `docker system prune -af` right after a successful first build.
- A bot token pasted into chat is burned: have the owner Reset Token in the Developer Portal and
  rewrite the token file after testing.

## Effort lever, and removing it

- `/effort low|medium|high` is a real Discord command (registered with the others) and is the cheapest
  lever available: output tokens dominate the bill when the model cannot be swapped.
- Removal (owner chose this after the model swap stalled): `bash /root/hermes_shared/out/remove-bothouse.sh`
  — daemon stop+uninstall, backup of `/root/wiki`, `/root/.bothouse`, `/root/bothouse-roles` into
  `/root/hermes_shared/out/bothouse-backup-*.tar.gz`, then delete binary, `.bothouse-token` and setup JSON.
  The Discord application (e.g. `Geo`) is removed separately in the Developer Portal.
- Successor he settled on (final): **Hermes Bot Mode**, not a third-party stack. Bot Mode ships in the desktop
  app and is on by default — each Bot *is* a Hermes profile with its own role, model, memory, skills and
  avatar, Bots @ each other in one group chat, and routines are plain cron jobs (`[bot:<name>] …`). Every Bot
  reachable from the CLI too (`hermes -p <bot> chat`). Bot-to-bot replies are bounded by
  `gateway.bot_loop_guard.max_hops` (default 4) and `bot_replies_expect_reply`.
- Interim candidates that were tried and dropped: `Fei2411/DS-Bot` (Apache-2.0, ~8k★, DSH-based, team bots +
  bot-to-bot, Discord via Settings → IM) ran on this VPS through Docker (~350 s build). It had been installed
  **twice** — as the Docker container *and* as a DSH-Web plugin — so deleting the image left the plugin UI still
  answering on its own port. Tell the two installs apart (and remove both) with `references/ds-bot.md`;
  `openclaw/openclaw` (~394k★) is Claude/Codex-oriented and heavier.
- Consolidation rule: he wants ONE system where he can *see* every agent talking in a single Discord channel.
  When he asks for that, answer with Hermes Bot Mode (profiles + one channel + loop guard), not another
  stack install. Do not re-litigate bothouse or DS-Bot once they are gone.

## Provisioning bots on the VPS (Bot Mode or any Hermes bot)

- One profile per bot: `hermes profile create coder --clone` (`hermes profile create NAME
  [--clone|--clone-all|--clone-from]`). Typing just `coder` in the shell opens that profile's chat — it
  creates nothing.
- Per-profile Discord token: append `DISCORD_BOT_TOKEN=<token>` to
  `/root/.hermes/profiles/<name>/.env` (chmod 600), then
  `hermes -p <name> config set gateway.platforms.discord.enabled true`.
- One gateway per bot: `tmux new -d -s <name> 'hermes -p <name> gateway run'`, checked with
  `hermes -p <name> gateway status`. All bots then sit in one channel and answer @-mentions.
- Hand the owner one script, not six pasted lines: create the profiles, keep tokens in
  `/root/.hermes/bots/<name>.token`, and only wire config once every token file is non-empty
  (`setup-hermes-bots.sh` in the shared tree already does this).
- **Each profile keeps its own credential store, so the model picker looks empty on a new bot.**
  `hermes -p <bot> model` only offers providers whose key exists in that profile — copy the main keys over
  first (`grep -E '^(GROQ|DEEPSEEK|OPENROUTER|SAMBANOVA|GEMINI)_[A-Z_]*=' /root/.hermes/.env` appended to
  `/root/.hermes/profiles/<bot>/.env`, chmod 600, skipping keys the file already has), then the picker lists
  them. `hermes auth add` also needs a provider argument (`hermes auth add groq`); a bare call exits with the
  argparse usage, which reads like the command is unsupported.
- Test whether a profile exists by directory (`[ -d /root/.hermes/profiles/<name> ]`), not by
  `hermes profile list | grep -w <name>`: that listing is decorated, so the grep misses a profile that exists and
  the setup script reports "สร้างไม่สำเร็จ" for a working bot (and `profile create` then answers
  `A profile named 'x' already exists`).
- **Never run `docker rm -f $(docker ps -aq)` on this VPS.** It also removes `hermes-<id>` — the agent's
  own sandbox, i.e. the terminal backend — plus `portainer`. The sandbox is recreated automatically on the
  next tool call, and its ~4.4 GB image cannot be deleted while that container runs, so never promise disk
  back from image removal: the only honest wins are the app image (~1–2 GB) and the build cache.

## When the change "does not take"

Kamin answers a failed fix with "it still" / "i do alr" — that is evidence the *state* is unchanged, not
an invitation to re-send the same steps.

- Read the artifact before answering: `config.toml` section headers, `provider list`, the dsh patch, or
  the daemon log line that names the model actually loaded. Repeating a hypothesis he has already
tried is what makes a session feel like a loop.
- One new hypothesis per reply, with the single command that tests it — never a numbered re-run of the
  previous instructions. If two hypotheses fail, say plainly that the value is owned by the underlying
  CLI and offer keep-current vs. change-underlying-config instead of a third attempt.
- Never take "done" or "not found" from the chat layer as final when a cheaper artifact exists: an
  endpoint that answers `Not Found` from this sandbox and from his browser means the deploy behind it is
  older than the code, not that the route is wrong.

## Verify before reporting

- `bothouse daemon logs -f` shows `discord: connected` and `registered slash commands` after a good
  apply; `provider list` shows the vendor/model actually in use.
- Confirm the bot is in the guild by listing members rather than trusting the apply output alone.
