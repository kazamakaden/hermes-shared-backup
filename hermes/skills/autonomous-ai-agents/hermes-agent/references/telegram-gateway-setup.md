# Connecting Hermes to Telegram (and reaching the dashboard from a laptop)

Use when the owner asks to put the agent on Telegram/LINE or to open the dashboard on a headless VPS.
The short answer is almost never the one that sounds easiest, so verify the surface before promising it.

## The QR flow is a Desktop-app feature, not a dashboard page

- `hermes dashboard` serves a **status** view of the channels. The "Create with QR" card lives in the
  **Hermes Desktop app** → Messaging → Telegram.
- Check before recommending: fetch the messaging docs page and grep it for `QR`. If the string is absent, the
  web dashboard cannot do it and pointing the owner at a menu that does not exist costs a round trip (the page
  also has no "Messaging" menu item at some versions — say "status only" instead of inventing a path).
- The web dashboard binds `127.0.0.1:9119` by default (`--port`, `--host`, `--no-open` flags exist). From a laptop:

```bash
# on the VPS (keep it running)
PATH=/root/.local/bin:$PATH hermes dashboard --no-open
# on the laptop — a tunnel, then browse http://127.0.0.1:9119
ssh -L 9119:127.0.0.1:9119 root@<public-ip>
```

- **The hostname in the root prompt does not resolve from the owner's machine.** `root@vpsXXXX` is what the VPS
  calls itself; a laptop gets `Could not resolve hostname`. Hand over the public IP and say how to confirm it
  (`bash -c "</dev/tcp/<ip>/22"` returning open) rather than letting them retype the alias.
- Probe the dashboard port before telling anyone to open it: no listener on `9119` means the step order was wrong,
  not that the tunnel is broken.

## The reliable path: BotFather + two env vars

1. Owner, in the Telegram app: `@BotFather` → `/newbot` → name → username ending in `bot` → copy the token.
2. Token into `.env` without it passing through chat — `read -rsp 'token: ' T && printf 'TELEGRAM_BOT_TOKEN=%s\n' "$T" >> /root/.hermes/.env && chmod 600 /root/.hermes/.env && unset T`.
3. **Set `TELEGRAM_ALLOWED_USERS=<his Telegram numeric id>`** (`@userinfobot` prints it). Without the allowlist
   anyone who finds the bot can drive the agent — treat it as a required step, not a hardening option.
4. Groups only: `/setprivacy` in BotFather, otherwise the bot never sees channel messages.
5. Restart the gateway **from a shell outside the gateway** — the gateway kills its own children, so the restart
   command issued from inside never completes. Then verify with `PATH=/root/.local/bin:$PATH hermes gateway status`
   (expect the platform listed as connected) and one real message in the app.

## Rules

- **A masked key in a copy-paste command is a broken command.** The transport may rewrite a key-shaped string to
  `***`; give the command without the secret (`read -rsp`) or hand a mode-600 file the user `cat`s into `.env`.
  See `secret-handling` for the verification that proves which one landed.
- **Never claim a UI path you have not seen in docs or the running app.** One wrong "click Messaging → QR" is
  read as the agent guessing, and the next instruction gets doubted too.
- **State what only the owner can do** (create the bot, restart the gateway, open a port) separately from what you
  did, and give each of his steps as a single line.
