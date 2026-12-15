# Hermes on LINE (Messaging API)

LINE ships as a **bundled platform plugin** — no core edits, no custom webhook service. If the plugin directory exists, setup is config + env + a public HTTPS URL.

## 0. Probe before promising anything

```bash
ls "$HERMES_HOME/hermes-agent/plugins/platforms/line/"     # adapter.py, __init__.py, plugin.yaml = supported
awk '/^gateway:/,/^[a-z_]+:/' "$HERMES_HOME/config.yaml"   # existing platform blocks
grep -c '^LINE_' "$HERMES_HOME/.env"                        # 0 = not configured yet
ss -ltn | grep -E ':(80|443|8646)\b'                        # 8646 = adapter default, 80/443 for the proxy
```

The authoritative page in the installed tree is `website/docs/user-guide/messaging/line.md`; `hermes gateway setup` also offers LINE interactively. If the plugin is absent in an older build, that is a version question — check `docs/llms.txt` before proposing to hand-write an adapter.

## 1. Secrets into `.env` (never config.yaml)

```env
LINE_CHANNEL_ACCESS_TOKEN=...      # long-lived token from Messaging API tab
LINE_CHANNEL_SECRET=...            # Basic settings tab; HMAC-SHA256 webhook verification
LINE_PUBLIC_URL=https://<host>     # required for image/voice/video sends
LINE_ALLOWED_USERS=Uxxxxxxxx       # at least one allowlist entry, or LINE_ALLOW_ALL_USERS=true (dev only)
LINE_HOME_CHANNEL=Uxxxxxxxx        # cron / notification delivery target
LINE_HOST=127.0.0.1                # bind loopback when nginx terminates TLS in front of the adapter
LINE_PORT=8646                     # adapter default; must match the nginx proxy_pass target
```

Write with mode 600. A channel secret or token that was pasted in chat is already compromised — finish setup, then rotate the token in the console; never echo either value back in a message or log.

## 2. Enable the platform

```bash
hermes config set gateway.platforms.line.enabled true
```

Use `hermes config set`, not a hand edit: a stray indent in `config.yaml` takes the live gateway down with it.

## 3. Expose HTTPS (LINE rejects plain HTTP)

Adapter listens on `0.0.0.0:8646`, webhook path `/line/webhook`, health `/line/webhook/health` (returns `{"status":"ok","platform":"line"}`). Pick the cheapest option that gives a **stable hostname**:

| Situation | Use |
|---|---|
| No domain, own the VPS | **`<ip-with-dashes>.sslip.io` + nginx + certbot.** `sslip.io` resolves that hostname to the IP (verify with `getent hosts`), Let's Encrypt issues for it, nginx `proxy_pass http://127.0.0.1:8646`. Stable, free, no DNS account. |
| Domain already on Cloudflare | **Cloudflare named tunnel** — fixed hostname, no open inbound ports |
| Quick smoke test only | `cloudflared tunnel --url http://localhost:8646` or `ngrok http 8646` — the hostname changes on restart, so the webhook URL in the console goes stale. Never leave this as the production answer. |

Opening 80/443 means `ufw allow 80,443/tcp`; confirm the box's default policy first (a `DROP` default with only 22 open is common).

## 4. Restart, then verify the behaviour

Editing config or `.env` does nothing until the gateway reloads. **The gateway cannot restart itself** — hand the user the command for their own shell and say that this is the step you cannot perform:

```bash
systemctl --user restart hermes-gateway
```

Then check the log for `LINE: webhook listening on ...:8646/line/webhook (public: https://…)`, and `curl -s https://<host>/line/webhook/health`. Only after that hand over the webhook URL.

## 5. Console steps (user-side, in this order)

1. Messaging API tab → Webhook URL = `https://<host>/line/webhook` → **Verify** (expect 200).
2. Toggle **Use webhook** on.
3. Disable **Auto-reply messages** and **Greeting messages** — left on, they answer before the bot and look like duplicate replies. The greeting is the OA speaking, so a reply that arrives while the allowlist is still empty is not your agent.
4. Add the bot as a friend from the QR on the same tab.

## 6. Allowlist without guessing IDs

Start with the allowlist empty (and `LINE_ALLOW_ALL_USERS` unset), have the user send one message, then grep the gateway log for `LINE: rejecting unauthorized source` — the rejected source dict carries the `U…` id. Write it to `LINE_ALLOWED_USERS` and restart.

The shortcut — `LINE_ALLOW_ALL_USERS=true` — is a 10-minute debugging window at most: with an open bot, anyone who finds it can spend the owner's model credit.

Group (`C…`) and room (`R…`) ids work the same way via `LINE_ALLOWED_GROUPS` / `LINE_ALLOWED_ROOMS`; 1:1 users need no extra config once allowlisted.

## 7. Two people, two agents — one channel, several profiles

A second person (family, client, teammate) does not need a second LINE channel. One adapter can hand each `U…` id to a different **profile**, giving that person their own memory, skills, sessions and model.

```bash
hermes profile create mom --clone      # --clone copies config/.env/SOUL/skills and leaves bot tokens behind
grep -c '^LINE_' ~/.hermes/profiles/mom/.env   # expect 0: the channel token must live in one profile only
hermes config get model                        # run inside the new profile to confirm model/provider
```

Then one route, in the **default** profile's `config.yaml` (a list — hand-edit and validate per the body's config invariant):

```yaml
gateway:
  profile_routes:
    - name: mom-line
      platform: line
      profile: mom
      user_id: Ub269b…        # specificity: user_id (16) outranks thread/chat/guild
```

**Every routed person's id must stay in `LINE_ALLOWED_USERS`.** The allowlist is the ingress gate on the shared adapter; `profile_routes` only decides which agent answers. Move the id out of the allowlist and into the route alone, and that person is silently ignored. Routes load at gateway start, so this needs the same user-run restart as any other config change.

## Behaviour worth stating up front

- **Reply-token budget:** the reply token is single-use and dies ~60 s after the inbound event. Past `LINE_SLOW_RESPONSE_THRESHOLD` (default 45 s) the adapter spends it on a "still thinking → Get answer" Template Button and delivers the cached answer on the postback (still free); `LINE_SLOW_RESPONSE_THRESHOLD=0` always falls back to the metered Push API. Long tool-loop answers are therefore *slower but free*, not dropped.
- **No Markdown:** bold/italics/fences get stripped, 5,000-char bubble cap, chunked at ~4,500 across up to 5 bubbles, no message editing.
- **Media needs `LINE_PUBLIC_URL`:** the Messaging API takes URLs, not uploads; the adapter serves files from `/line/media/<token>/<filename>`.
- **"already in use by another profile"** means the same channel token is bound to a second running profile — stop it or use a second channel.
- **Invalid signature on Verify** is nearly always a stale/wrong secret, or a proxy that rewrote the request body (`proxy_request_buffering` on, or a transforming middlebox). Check `/line/webhook/health` first to separate "unreachable" from "signature".
