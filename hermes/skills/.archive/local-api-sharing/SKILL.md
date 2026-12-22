---
name: local-api-sharing
description: "Use when a service must be reachable: tunnels, VPS deploy."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos]
metadata:
  hermes:
    tags: [api, tunnel, demo, hosting, cors, render, github-pages, testing]
    category: software-development
    related_skills: [webapp-testing, github, docker-deploy]
---

# Letting the user actually reach a service you run

## When to Use

Use when you have started something (an API, dev server, dashboard) inside your terminal
sandbox and the user wants to click it, test it, or share it — "can you run it locally for
test", "give me a URL", "deploy it for me", "how do I run this website on my VPS". The
service lives in a container the user cannot see; your job is to produce a path from their
browser to that process and prove it works.

## Step 1 — establish what is actually reachable

Never assume the port is public. From inside the container:

```bash
curl -s localhost:3000/api/v1/health                      # the app itself
ssh root@172.17.0.1 'curl -s http://<container-ip>:3000/…' # the docker host
ssh root@172.17.0.1 'ss -ltn | grep :3000; ufw status'     # published ports / firewall
```

A 200 on the bridge IP plus **no host listener** means: reachable from the host, not from the
internet. That distinction decides the delivery path below.

**Prove reachability from outside, not from the box.** A curl from the host to its own public
IP is a hairpin request: it succeeds even while the provider or a loopback-only bind keeps the
rest of the world out. Fetch the URL through a third-party reader instead
(`https://r.jina.ai/http://<public-ip>:<port>/health`, or any external checker) — that request
originates off-network, so a 200 there is the only evidence you can honestly call "public".

## Step 2 — pick the path

| Situation | Deliver |
|---|---|
| User is technical, wants a quick look, has SSH to the box | SSH local-port-forward |
| User wants to click buttons, not type curl | self-contained HTML console (Step 4) |
| User must use it from a phone / other network, or "no more VPS" | free cloud deploy (Step 5) |
| The user's own VPS is the machine your sandbox already runs on | publish on the host via docker + open the firewall (Step 6) |

## Step 3 — SSH tunnel, said precisely

```bash
ssh -N -L 3000:172.17.0.3:3000 root@<PUBLIC_IP>
```

- **Say "run this on YOUR machine, not on the server".** A user already logged into the VPS
  pastes the command into that shell and gets `Could not resolve hostname` — the tunnel is a
  client-side thing.
- Use the **public IP**, not a hostname: their shell may not resolve the VPS nickname.
- Give the exact next click (`http://localhost:3000/api/v1/health`) so success is unambiguous.

## Step 4 — the HTML console (the thing that actually gets used)

Ship one self-contained `.html` file: no build step, no CDN, inline CSS/JS, Thai labels.
Minimum features that make it usable:

- **API Base URL field at the top, persisted**: `localStorage` + `normalizeBase()` (add scheme
  if missing, strip trailing slashes) and a single `/api/v1` prefix appended only when absent,
  so `host/`, `host///`, `host/api/v1` and `host/api/v1/` all resolve to one correct URL.
- A request log showing **method, full URL, HTTP status, elapsed ms, pretty JSON** — the user
  reads that instead of asking you what happened.
- Buttons for the real flows (login as each role, create, each state transition, list/filter),
  each wired to an id the previous response filled in, so no copying ids by hand.
- A connection pill + "test connection" button so a wrong base URL is one click from obvious.

Deliver it as an attachment from a bind-mounted path (`/root/...`, not `/tmp`) and tell the
user to save + open it. `file://` works when the API sends `Access-Control-Allow-Origin: *`
(the `cors()` default) — verify the preflight instead of assuming:

```bash
curl -s -o /dev/null -D - -X OPTIONS $B/tickets \
  -H "Origin: https://OWNER.github.io" \
  -H "Access-Control-Request-Method: POST" \
  -H "Access-Control-Request-Headers: authorization,content-type" | grep -i access-control
```

**Verify its logic without a browser.** If the browser harness declines `file://` or
private-address URLs, extract the page's `<script>` and run it in Node with stubs — the URL
builder is pure and that is where the bugs are:

```js
const js = fs.readFileSync('index.html','utf8').match(/<script>([\s\S]*)<\/script>/)[1];
const sb = { document:{ getElementById: id => (els[id] = els[id] || mk()) },
             localStorage:{ getItem:k=>store[k]??null, setItem:(k,v)=>{store[k]=String(v)} },
             location:{ protocol:'https:', origin:'https://u.github.io' }, performance:{now:()=>0} };
vm.runInNewContext(js + ';globalThis.__t={normalizeBase,apiBase,endpoint,saveBase,usePreset};', sb);
```

Assert the matrix: default, trailing slash, triple slash, already-`/api/v1`, no scheme, custom
path, path without leading `/`, empty path, no `[^:]//` in the result, save → reload keeps the
value, reset restores the default. Then let the user do the click-through.

## Step 5 — free cloud deploy (when localhost is no longer enough)

Commit a blueprint so the user clicks once instead of filling a form:

```yaml
# render.yaml
services:
  - type: web
    name: <app-name>
    runtime: node
    plan: free
    region: singapore
    branch: main
    buildCommand: npm ci --omit=dev
    startCommand: npm start
    healthCheckPath: /api/v1/health
    envVars:
      - { key: NODE_ENV, value: production }
      - { key: AUTH_SECRET, generateValue: true }
```

Then hand over `https://render.com/deploy?repo=<repo-url>` and include the deploy-button
markdown in the README. **You cannot create the service for them** — it needs their account
authorisation; check for credentials once (`env | grep -iE 'render|railway|fly|koyeb'`) and,
when there are none, prepare everything and say plainly which single click is theirs.

When they send the URL back, verify it yourself: health with a wake-up retry loop (free tiers
sleep), the full happy-path flow, one RBAC rejection, and the CORS preflight from the static
page's origin. Then point the console's default base URL at the deployed host and re-verify
the hosted page serves the new default.

## Step 6 — publish on the user's own VPS

When the box you are running on **is** the user's VPS (sandbox container on the same docker
host), no credential handshake is needed: the host answers on the docker gateway and the
container's root key is usually already authorised there. Confirm that first, then deploy on
the host — the sandbox itself has no docker socket, the host does:

```bash
ssh -o BatchMode=yes root@172.17.0.1 'whoami; hostname'   # key auth works, no password
cp -r /shared/<app>/. ...                                # /shared is bind-mounted onto the host
ssh root@172.17.0.1 'mkdir -p /root/<app> && cp -r /root/hermes_shared/<app>/. /root/<app>/'
ssh root@172.17.0.1 'docker rm -f <app> 2>/dev/null; docker run -d --name <app> \
  --restart unless-stopped -p 8080:8080 -v /root/<app>:/app -w /app node:20-alpine node server.js'
ssh root@172.17.0.1 'ufw allow 8080/tcp'
```

- Prefer a zero-dependency server (Node built-in `http`, `node:20-alpine`) and mount the code:
  nothing to `npm install` at deploy time, and `docker restart <app>` picks up edits.
- `--restart unless-stopped` is what brings it back after a VPS reboot — say that out loud,
  along with what the demo lacks (no HTTPS, no auth, in-memory counters reset on restart).
- **UFW defaults to DROP.** A host with only `22/tcp` allowed serves nothing new until you add
  the port rule, and a service bound to `127.0.0.1` stays unreachable no matter what the
  firewall allows — check `ss -ltn` for the bind address, not just `ufw status`.
- Verify in layers: `curl 127.0.0.1` on the host → container reachable → public fetch (Step 1).
  Then hand over the daily commands (`docker logs -f`, `docker restart`, `ufw delete allow
  8080/tcp` to close it again) and the HTTPS follow-up: domain A record → Caddy/nginx reverse
  proxy on 80/443 → stop publishing the app port directly.
- Ship a short README next to the app with these commands; the user will run them long after
  the chat scrolls away.

## Pitfalls

- **State the free-tier behaviour up front** — sleep after ~15 min idle, 30–50 s first request,
  in-memory data reset on restart. Otherwise the user reports it as a bug five minutes later.
- **Never leave the sandbox URL hardcoded in the page.** The port dies with the process; the
  base-URL field plus `localStorage` is what makes the artefact survive.
- **Kill the local server when the user says stop** (`pkill -f "[n]ode src/server.js"` — the
  bracket stops the pattern matching your own shell) and confirm with a probe, not with intent.
- **Keep the tester out of the graded repo.** Dev tooling in its own public repo (Pages from
  `main`/root) keeps the submission's structure matching the brief.
- **Re-probe after every restart:** in-memory backends lose their sample data, so a list that
  was populated five minutes ago is empty — say so before the user "discovers" it.
- **Disclose the access level behind a silent deploy.** Reaching the host on a pre-authorised
  root key means you can do anything on that machine, which the user never consciously granted
  for this task. After deploying, say plainly that the sandbox key holds root on the host and
  how to revoke it (drop the key from `authorized_keys`, or re-scope ssh to a normal user).
- **Do not promise a screenshot you cannot hand over.** Browser-harness `capture_screenshot()`
  paths can live in the browser's own container and be unreadable from the terminal sandbox;
  check once, and if the path is not there, deliver the live URL and quote the in-page text you
  verified (status pill, API latency) instead of hunting for the file.
