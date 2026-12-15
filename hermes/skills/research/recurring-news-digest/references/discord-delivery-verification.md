# Discord delivery verification (Hermes gateway)

Use when a scheduled or agent post reports success but the user says the message is missing, landed in the wrong place, or "didn't ping". Work from the outside in: where it landed → whether it parses → whether permission/config allowed it.

## 1. Find where the message actually went (gateway host)

Grep the gateway log on the machine running the gateway:

```
grep -n "cron.scheduler: Job '<job_id>'" ~/.hermes/logs/agent.log | tail -5
```

- `delivered to <target> via live adapter thread=<id|-> message_id=<id>` — `thread=-` means a plain channel message; a numeric thread id means it was seeded into a (possibly newly created) thread.
- `origin has thread_id=<t> but delivery target lost it (deliver=..., _resolved_from=explicit)` is a benign warning when the target was given explicitly; it is not the failure.

Supporting evidence, same host:

- `~/.hermes/cron/output/<job_id>/<timestamp>.md` — the exact text the run produced.
- `~/.hermes/cron/deliveries.db` (`deliveries`: status/error) and `~/.hermes/cron/executions.db` (`executions.delivery_outcome`) — sqlite; `sqlite3` may not be installed, so read with `python3 -c "import sqlite3..."`.

When your shell is a sandbox container rather than the gateway host, reach these over ssh (e.g. `ssh root@<docker-gateway>`) instead of trusting local paths.

## 2. Did the message really post, and did the mention parse

The bot token is in `~/.hermes/.env` as `DISCORD_BOT_TOKEN`; load it into the request, never print it. Run on the host:

```python
import json, urllib.request
TOK = [l.split("=", 1)[1].strip() for l in open("/root/.hermes/.env") if l.startswith("DISCORD_BOT_TOKEN")][0]
def api(p):
    r = urllib.request.Request("https://discord.com/api/v10" + p,
        headers={"Authorization": "Bot " + TOK, "User-Agent": "DiscordBot (hermes,1)"})
    return json.load(urllib.request.urlopen(r, timeout=15))
me = api("/users/@me")
m = api(f"/channels/{CH}/messages/{MID}")
print(m["content"][:60], m["mention_everyone"], len(m["mentions"]))
```

`mention_everyone: false` with `@everyone` visible in the text is the decisive result: Discord accepted the message but suppressed the ping, which is what Hermes' `allowed_mentions` does (see 4). `mentions: []` confirms no user/role pings either.

## 3. Did the bot hold the permission at all

Compute the effective permission instead of eyeballing the role list. Permission fields arrive as **strings** — `int()` them before any bitwise operation or you get `TypeError: unsupported operand type(s) for |=`.

```python
ADMIN, ME, SEND = 1 << 3, 1 << 17, 1 << 11   # MENTION_EVERYONE = 1 << 17
ch = api(f"/channels/{CH}"); gid = ch["guild_id"]
roles = {r["id"]: r for r in api(f"/guilds/{gid}/roles")}
mem = api(f"/guilds/{gid}/members/{me['id']}")
base = int(roles[gid]["permissions"])
for rid in mem["roles"]:
    if rid in roles:
        base |= int(roles[rid]["permissions"])
for ow in ch.get("permission_overwrites", []):        # 0 = role, 1 = member
    if (ow["type"] == 0 and (ow["id"] == gid or ow["id"] in mem["roles"])) or (ow["type"] == 1 and ow["id"] == me["id"]):
        base = (base & ~int(ow["deny"])) | int(ow["allow"])
print(bool(base & ADMIN), bool(base & ME), bool(base & SEND))
```

A true `MENTION_EVERYONE` here means the permission is fine and the suppression is client-side (Hermes config), not server-side.

## 4. Enabling @everyone in Hermes

`plugins/platforms/discord/adapter.py::_build_allowed_mentions` defaults: `everyone=False`, `roles=False`, `users=True`, `replied_user=True`. Override per profile via config or env:

```yaml
# ~/.hermes/config.yaml (append only when no top-level `discord:` key exists; back the file up first)
discord:
  allow_mentions:
    everyone: true
```

or `DISCORD_ALLOW_MENTION_EVERYONE=true` in `~/.hermes/.env`. Both are read once when the adapter is built, so the gateway must be restarted, and the restart must be issued from a shell outside the gateway process. Validate the edit with `python3 -c "import yaml;print(yaml.safe_load(open('config.yaml'))['discord'])"` before restarting.

## 5. Close the loop

After the restart, fire the job (or send one message) and re-read `mention_everyone` on the new message id. Only then tell the user the ping works.
