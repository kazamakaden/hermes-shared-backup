# Wiring Hermes to Telegram (and the QR-path trap)

Use when a user asks "can this agent get Telegram?" / "make my agent reachable on Telegram". Two paths exist; the
fastest one is **not** the one a headless-VPS user will find on their own.

## Where the QR wizard actually lives

**Hermes Desktop app → Messaging → Telegram → Create with QR.** Scanning the code (or opening the link) in Telegram
makes Hermes create the bot, detect the user id for the allowlist, write the credentials and restart the gateway.

**The web dashboard is not that surface.** `hermes dashboard` has a messaging area, but it reports channel *status*;
there is no Telegram QR wizard in it. Before promising a UI path, check the docs page for the word `QR`
(`/user-guide/desktop` has it, `/user-guide/messaging` does not) instead of sending the user hunting a menu that is not
in their build.

Dashboard on a headless box, when it is still needed for other settings:

```bash
hermes dashboard --no-open          # binds 127.0.0.1:9119 by default; no browser on a VPS
# from the user's own machine — tunnel, keep the window open:
ssh -L 9119:127.0.0.1:9119 root@<public-ip>
# then open http://127.0.0.1:9119
```

`--host 0.0.0.0` exposes the admin panel to the internet; do not suggest it. The hostname in the shell prompt
(`root@vps3823894`, `root@some-hostname`) resolves inside the machine only — a user typing it from Windows gets
`Could not resolve hostname`; always hand them the IP that `ssh` actually reaches.

Probe the port before promising a browser URL: `timeout 3 bash -c '</dev/tcp/127.0.0.1/9119'` failing means the
dashboard was never started (or died), so a blank page is not a browser or tunnel fault — start it first, then tunnel.

## Manual path (BotFather, works with no desktop app and no dashboard)

1. Telegram app → search `@BotFather` → Start → `/newbot` → a display name → a username ending in `bot`.
2. BotFather replies with the token (`8123456789:AAH…`). Never paste it into chat and never write it into a command
   line as a literal — a token in a message is compromised.
3. In the user's own shell, prompt for it so it never lands in scrollback:

```bash
read -rsp 'token: ' T && printf 'TELEGRAM_BOT_TOKEN=%s\n' "$T" >> ~/.hermes/.env && chmod 600 ~/.hermes/.env && unset T
```

4. Allowlist the owner: `TELEGRAM_ALLOWED_USERS=<numeric id>` in the same `.env` (the id comes from `@userinfobot`).
   Without it, anyone who finds the bot can spend the agent's quota and tools.
5. Group use only: `/setprivacy` in BotFather — privacy off if the bot must read group messages.
6. Restart the gateway **from a separate shell** (the in-process guard refuses it from inside; see the hard invariants)
   and verify: `hermes gateway status` must list `telegram` as connected.

## Prove reachability before blaming the key

```bash
curl -sS -m 15 -o /tmp/tg.json -w 'HTTP=%{http_code} t=%{time_total}s\n' \
  "https://api.telegram.org/bot123:invalid/getMe"
# HTTP=401 + {"ok":false,"error_code":401,...}  → network fine, token invalid (expected)
```

A timeout instead of 401 means egress/firewall, not a bad token — that distinction is the whole test.

## Acceptance criteria (state these, then check them)

1. Messaging the bot from the owner's account returns an answer.
2. `hermes gateway status` shows `telegram` connected.
3. A second Telegram account is refused (allowlist actually loaded).

## What the agent cannot do itself

- Restart the gateway (refused by design) — hand over the one command for the user's shell.
- Write the host's `~/.hermes/.env` from a Docker-backed session — give the `read -rsp` line instead of a literal.
- Create the bot for the user via BotFather unless the desktop QR flow is available to them.

Say which half is theirs; a plan that ends with an unperformed restart is honest, a plan that implies it happened is not.
