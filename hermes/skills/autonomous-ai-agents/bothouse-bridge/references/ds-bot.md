# DS-Bot — the dsh-native successor to bothouse

`Fei2411/DS-Bot` (Apache-2.0, ~8k★, active). A team of long-lived bots on **DeepSeek Harness**
(0.2.2-rc.1, the version on Kamin's VPS): one **Chief** bot sets up the other bots and the group chat,
bots can message each other, each bot has a persona, model and thinking level, and chat platforms are
paired from `Settings → IM` (WeChat, Feishu, DingTalk, WeCom, QQ, Telegram, **Discord**, Slack).
Compare with bothouse: same idea, but the model comes from DSH itself instead of a wrapper's provider
layer — which is exactly the layer that would not switch under bothouse.

**Status: the Docker route has been run on this VPS** — image `ds-bot:local` built in ~350 s, the
container starts, and the UI login page is reachable through the tunnel once the trusted-host/port fix
below is applied. Everything after the login screen (models, `Settings → IM → Discord`, Chief-bot team
setup) is still unverified here; say so when handing it over.

## Three install routes

1. **Desktop app** (Windows/macOS/Linux GUI) — installer from the repo's Releases. Not applicable to a
   headless VPS.
2. **DSH Web plugin** — needs Node ≥ 22.19 and pnpm:
   ```sh
   npx @deepseek-ai/dsh@0.2.2-rc.1 plugin --profile web add ds-bot
   npx @deepseek-ai/dsh@0.2.2-rc.1 web
   ```
   Opens DSH's own web UI; DS-Bot appears as a plugin with its settings pages.
3. **Docker** — the route to use on a server. From the repo root, `docker-compose.yml` publishes
   `13080:3080`, and takes `DEEPSEEK_API_KEY`, `DSH_TRUSTED_HOST`, `PUID`/`PGID`; data lands in
   `docker/data` and `docker/workspace`. `docker compose up -d --build` builds the image locally
   (`ds-bot:local`), so the first start is minutes, not seconds. Uninstalling the container does not
   delete the data directories.

## The prepared script (untested)

`/root/hermes_shared/out/install-ds-bot.sh` — clones the repo into `/opt/ds-bot`, reads
`DEEPSEEK_API_KEY` from `/root/.hermes/.env`, writes a compose file that binds **`127.0.0.1:13080`**
(not `0.0.0.0`: the web UI runs shell commands and has no auth of its own), runs `docker compose up -d
--build`, and prints the tunnel command.

Open it from the owner's Windows box with an SSH tunnel, then browse `http://127.0.0.1:13080`:

```
ssh -L 13080:127.0.0.1:13080 root@<vps-ip>
```

In the UI: `Settings → Models` (the DeepSeek key is already injected) → `Settings → IM → Discord` and
paste a bot token. The **same Discord application** can be reused if its token is reset in the
Developer Portal; otherwise create a new bot, invite it to the guild, enable Message Content Intent.

## Pitfalls to expect

- **`dsh web` guards its UI with a token in the URL, and that token is bound to the port dsh listens on.**
  Opening the bare `http://127.0.0.1:<port>/` answers `authentication required; reopen the URL printed by
  dsh web`. In Docker the URL exists only in the container log — extract it with
  `/root/hermes_shared/out/ds-bot-url.sh` (grep the log for the `?token=` line, then rewrite the
  container's `:3080` to the published host port). **Rewriting the port is not enough on its own:** dsh
  validates the Host/Origin against `DSH_TRUSTED_HOST`, so a published port that differs from
  `DSH_LISTEN_PORT` (e.g. host 13080 → container 3080) is rejected with the same message. Either publish
  `127.0.0.1:3080:3080` so the printed URL works verbatim, or keep 13080 and add `127.0.0.1:13080` to
  `DSH_TRUSTED_HOST` before restarting. Re-publishing onto 3080 fails with
  `failed to bind host port 127.0.0.1:3080/tcp: address already in use` when the host's own `dsh web`
  is running — check `ss -ltnp | grep -E ':3080|:13080'` first instead of guessing.
- Port/compose edits need `docker compose up -d` (it recreates the container); "up 1/1 Started in 0.4s"
  with no error means the old container was reused, so confirm the mapping with `docker compose ps`.
- One command instead of five: `/root/hermes_shared/out/ds-bot-once.sh` clones, writes the compose file,
  builds, waits for the port, and prints the token URL rewritten to the published port — hand the owner
  that single line.
- Budget the disk before building: base image + DSH + plugin ≈ 1.2–2.0 GB, build cache ≈ 0.5–1 GB
  (12 G was free on this VPS). Run `docker system prune -af` once the container is up.
- Discord linking needs a bot token that was never pasted into chat; a burned token must be reset
  before it goes into any settings field.
- A bot answering "which model do you use" is guessing — read the model picker in the bot's detail page
  or the DSH profile, never the chat reply.
- If `docker compose up` fails on build, read the tail of
  `docker compose -f /opt/ds-bot/docker-compose.yml logs --tail 20` before changing anything; the
  compose file lives in the repo, so a hand-edited copy diverges on the next `git pull`.

## Removing it — there are TWO installs, and "still running" usually means the other one

The same product can be installed as a Docker container and as a DSH-Web plugin, each with its own port and
process. Deleting the container/image then leaves a UI that still answers, and the owner reports "it's still
running" while every container command reports success. Identify before deleting:

```
ss -ltnp | grep -E ':3080|:13080'          # which process owns the port the browser is on
docker ps -a --format '{{.Names}} {{.Image}} {{.Status}}'
docker system df                          # what the images/cache actually cost
```

- **Plugin install** (typical: shown at `127.0.0.1:3080`, sidebar reads `DS Bot`, conversations with a Chief
  bot): remove with `npx @deepseek-ai/dsh@<same-version> plugin --profile web remove ds-bot`, or
  `Plugins → ds-bot → Uninstall` in the UI, then stop the `dsh web` process (`Ctrl+C`, or `pkill -f "dsh web"`).
  Removing the Docker container does nothing to this install.
- **Docker install** (published on its own host port, e.g. 13080): `docker rm -f` the container, then
  `docker rmi -f <image>`, then `rm -rf /opt/ds-bot`, then `docker builder prune -af`.
- **Why an image refuses to delete:** `docker rmi` fails with "image is being used by running container" while
  any container (even a stopped-then-recreated one) references it. Order matters: `docker rm -f $(docker ps -aq)`
  first, then `docker rmi -f`, and use `docker image prune -a` for the unnamed leftovers.
- Never run `docker system prune --volumes` or `docker volume prune` as part of cleanup without saying so:
  volumes hold application data, and the disk win is small next to the images/cache.
