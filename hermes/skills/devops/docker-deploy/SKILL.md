---
name: docker-deploy
description: "Containerize and debug apps with Docker."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [docker, containers, compose, deployment, dockerfile, devops, debugging]
---

# Docker & Deployment

Small images, reproducible builds, and debugging by reading logs instead of
rebuilding blindly.

## When to Use

- Writing a Dockerfile or compose file for an app.
- "It works locally but not in the container."
- Shrinking an image, fixing build times, or wiring health checks.

Check first whether a daemon exists: `docker info` — inside many sandboxes it
does not, so write and review the files here and run builds on the host/CI.

## Dockerfile: the default shape

```dockerfile
# syntax=docker/dockerfile:1
FROM node:22-slim AS build
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM node:22-slim AS runtime
ENV NODE_ENV=production
WORKDIR /app
COPY package*.json ./
RUN npm ci --omit=dev && npm cache clean --force
COPY --from=build /app/dist ./dist
USER node
EXPOSE 3000
HEALTHCHECK --interval=30s --timeout=3s --retries=3 \
  CMD node -e "fetch('http://127.0.0.1:3000/health').then(r=>process.exit(r.ok?0:1)).catch(()=>process.exit(1))"
CMD ["node", "dist/server.js"]
```

Rules: copy dependency manifests before source (cache), pin base image tags,
run as non-root, one process per container, no secrets in `ENV` or `ARG`,
and add `.dockerignore` (`node_modules`, `.git`, `*.log`, `.env`).

## Build and run

```bash
docker build -t app:dev .
docker build --progress=plain --no-cache -t app:dev .   # see the failing step
docker run --rm -p 3000:3000 --env-file .env app:dev
docker run --rm -it --entrypoint sh app:dev              # poke inside
docker logs -f <container>; docker exec -it <container> sh
docker stats --no-stream; docker image ls | head
```

## Compose

```yaml
services:
  api:
    build: .
    ports: ["3000:3000"]
    env_file: [.env]
    depends_on:
      db:
        condition: service_healthy
    restart: unless-stopped
  db:
    image: postgres:17-alpine
    environment:
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes: ["pgdata:/var/lib/postgresql/data"]
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 10s
      retries: 5
volumes:
  pgdata:
```

```bash
docker compose up -d --build && docker compose ps
docker compose logs -f api
docker compose config          # rendered config, catches YAML mistakes
docker compose down            # add -v only when you mean to wipe data
```

## Debugging table

| Symptom | Check |
|---|---|
| Exit code 137 | OOM: raise memory or reduce workers |
| Exit 1 immediately | `docker logs`; run `--entrypoint sh` and run the CMD by hand |
| `ECONNREFUSED db:5432` | Service name/port, `depends_on` health, bind address `0.0.0.0` |
| Works on host, fails in container | Missing env var, path case, or `localhost` vs service name |
| Build uses stale code | `.dockerignore` too broad, or cache: `--no-cache` |
| Slow build | Reorder COPY, use cache mounts `--mount=type=cache,target=/root/.npm` |
| Huge image | Multi-stage, `slim`/`alpine`, `--no-install-recommends`, clean caches |

## Deploy notes

- Tag immutably (`app:2026-11-12-a1b2c3`), not just `latest`.
- Push, then pull on the target; deploy the digest you tested.
- Keep secrets in the platform's secret store, injected as env at runtime.
- Run migrations as a separate one-shot step, not on container boot of every replica.
- Health check must fail on dependency loss, or restarts never happen.
- Architecture: `--platform linux/amd64` when building on Apple silicon for x86 hosts.

## Pitfalls

- `COPY . .` before `npm ci` busts the cache on every edit.
- Volumes shadow the image's directory — bind-mounting over `node_modules`
  hides installed deps.
- `localhost` inside a container is the container, not the host.
- `latest` base images silently change; pin and update deliberately.
- A container that exits is not "crashed" until you read the exit code.
- **Published ports (`-p 9000:9000`) bypass the host firewall.** Docker writes its
  own iptables chain ahead of ufw's, so a `ufw allow/deny` rule does not protect a
  published port. For admin UIs bind loopback (`-p 127.0.0.1:9000:9000`) and reach
  them through an SSH tunnel (`ssh -L 9000:127.0.0.1:9000 user@host`).
- **Changing port bindings means recreating the container, and data lives in the
  volume, not the container.** Rename + stop the old one, `docker run` the
  replacement against the *same named volume*, prove the data is intact, and only
  then `docker rm` the old container — never `rm` first.

## Verify

- [ ] Image builds from a clean cache
- [ ] Container reports healthy; app answers on the mapped port
- [ ] Runs as non-root and reads only the env it needs
- [ ] Data survives `down` + `up` (volume check)
