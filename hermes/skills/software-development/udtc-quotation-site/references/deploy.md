# Deploying Project-pdf (Netlify → Render)

## Netlify (old site, deploys paused — do not plan around it)

- The owner decided to move the site to Render because the Netlify account's deploy credits are exhausted;
  Netlify stays online only as a warm standby. Aim new work at the Render service.
- Site `udontechnicalcollege.netlify.app`, team `kaminsunta`, builds from `kazamakaden/Project-pdf` `main`.
- Check what is actually live without a token:
  `curl -s https://api.netlify.com/api/v1/sites/udontechnicalcollege.netlify.app` → `published_deploy.commit_ref`;
  `curl -s "https://api.netlify.com/api/v1/sites/<site_id>/deploys?per_page=6"` → per-commit `state`.
- A run of `state: error` with `error_message: null` can mean the **account is out of deploy credits**
  ("operational credits" keep sites online but pause production deploys), not a code bug. Prove the code
  with `npm ci && npm run build` before touching anything, then ask the owner to trigger a deploy or
  upgrade — build logs are not public (`/deploys/<id>/log` → 404), so never loop on local rebuilds.
- `VITE_*` vars are baked at build time; changing one needs a fresh deploy, not a restart.

## Render blueprint (migration path)

- `render.yaml` — web service, `runtime: node`, `plan: free`, `region: singapore`,
  `buildCommand: npm ci && npm run build:render`, `startCommand: node server/index.mjs`,
  `healthCheckPath: /`, `autoDeploy: true`, `NODE_VERSION=22`.
- `server/index.mjs` — Express that (a) serves `dist/`, (b) forwards every `/api/*` request into the
  existing `netlify/functions/*.ts` handlers via their `handleApi(event)` signature, (c) falls back to
  `index.html` for SPA routes. No API rewrite needed, so Netlify can stay as a warm standby.
- Scripts: `build:render` = `npm run build && npm run build:api`; `build:api` bundles the three
  functions into `server/api/*.cjs` (gitignored).
- Env needed in Render: `MONGODB_URI`, `MONGODB_DB`, `VITE_GOOGLE_CLIENT_ID`, `VITE_ADMIN_EMAIL`,
  `GOOGLE_CLIENT_ID`, `ADMIN_EMAIL` (`VITE_API_URL` stays empty — same origin).
- Import flow for the owner: Render → service → Environment → **Add from .env** → paste
  `.env.render.example`; or regenerate that block from an existing file with
  `node scripts/env-to-render.mjs .env` (warns about missing keys). Guide: `docs/deploy-render.md`.

## "แสดงข้อมูลสำรองที่ฝังมากับเว็บ" — triage order

The banner means the browser could not read/write MongoDB and fell back to the bundled seed. Two
independent layers can be broken at once; check both before touching code.

1. **Is the app even deployed?** Probe in this order —
   `curl -s -o /dev/null -w "%{http_code}" https://<service>.onrender.com/{,/index.html,/api/health/db,/api/products}`.
   All four `404` (body `Not Found`) = the process is not this Express server at all (old commit, static
   site, or failed build). `/api/health/db` answering JSON while `/api/products` fails = code is fine and
   the DB is the problem. Re-read `x-render-routing` on the response headers to tell "no server" from "route missing".
2. **Is the DB reachable?** Reproduce the driver error from the sandbox instead of asking the owner to read
   logs: drop a throwaway `t.mjs` **inside `/root/build/Project-pdf`** (a file in `/tmp` dies with
   `ERR_MODULE_NOT_FOUND` for `mongodb`) that connects with `serverSelectionTimeoutMS: 10000` and prints
   `err.name | err.message`; `node t.mjs`, then delete it. Seeing the same
   `ssl3_read_bytes:tlsv1 alert internal error — SSL alert number 80` that the browser showed proves it is
   the Atlas **Network Access allowlist** (source IP not listed), not the URI, not the password, not the code.
   Fix is one line for the owner: Atlas → Network Access → add `0.0.0.0/0` (Render free egress rotates).
3. **Do not declare the cluster dead from a DNS lookup.** `socket.gethostbyname('<cluster>.<id>.mongodb.net')`
   returning "No address associated with hostname" (and no `dig` in the sandbox) does not mean the cluster is
   gone — `mongodb+srv://` resolves through SRV records and the driver reached Atlas fine while A lookups failed.
   Only the driver's own error message is evidence.

## Pitfalls that cost a cycle each

- **A Render "Static Site" cannot serve this app.** A static service only ships `dist/`, so `/`, `/api/*`
  and SPA deep links all answer a 10-byte `Not Found`. Express's own 404 is `Cannot GET /` — a short
  `Not Found` body means the process is not the Express server at all; `curl -sI` on it returns
  `x-render-routing: no-server`, i.e. Render has no running instance behind that URL. Create a **Web Service**
  (`npm ci && npm run build`, start `node server/index.mjs`); the service type cannot be changed after
  creation, so recreate it.
- **Free Render instances have no Shell**, so DB problems must be diagnosable from a browser: keep a
  `GET /api/health/db` route that returns the URI shape (`present`, `scheme`, `hasSrv`, `host`, password
  masked) plus the real driver error, and ask the owner to open it.
- **MongoDB Atlas TLS alert 80** (`ssl3_read_bytes:tlsv1 alert internal error`) on Render is a URI /
  handshake problem, not code: use `mongodb+srv://`, URL-encode special characters in the password,
  and allow `0.0.0.0/0` in Atlas → Network Access (Render's outbound IPs rotate).
- **Adding a host needs its OAuth origin.** Admin login fails until `https://<service>.onrender.com`
  is in the Google OAuth client's Authorized JavaScript origins.
- **ESM bundle kills CJS-only deps.** Bundling the functions with `--format=esm` throws
  `Dynamic require of "child_process" is not supported` from `google-auth-library`. Bundle with
  `--format=cjs --out-extension:.js=.cjs` and load them from the ESM server with
  `createRequire(import.meta.url)`.
- **esbuild version must satisfy Vite's peer range** (`^0.27 || ^0.28`); declaring an older esbuild
  fails `npm install` with ERESOLVE before any build runs.
- **`.env.*` is gitignored**, so a new template needs an explicit exception line
  (`!.env.render.example`) or `git add` refuses it.
- Local smoke test for the server: `PORT=10099 UDTC_ALLOW_LOCAL_DB=1 NODE_ENV=production node server/index.mjs`,
  then check `/` returns HTML, `/api/products` returns JSON, and a deep link returns 200.
- **Verify the real DB end-to-end from the sandbox before blaming hosting**, and seed it as a side effect:
  `MONGODB_URI='<atlas-uri>' MONGODB_DB=udtc PORT=10101 node server/index.mjs`, then
  `curl -s localhost:10101/api/health/db` (expect `ok:true` + db name) and `curl -s localhost:10101/api/products`
  — a non-empty catalogue proves read AND write, because the repo seeds itself on first read and writes the
  `meta.catalog-seed-v1` marker (re-reading afterwards does not duplicate). Kill the process when done.
- **`Invalid namespace specified: /<db>.<collection>`** in the banner = the database name arrived with a
  leading slash: `MONGODB_DB=/udtc` in the dashboard, or a `MONGODB_URI` that ends in `/` with the db name
  missing from the path. The connection is fine at that point — set `MONGODB_DB=udtc` (no slashes) or put
  the name in the URI path (`...mongodb.net/udtc?retryWrites=true&w=majority`) and redeploy. This error is
  also good news: it proves the host is running `server/index.mjs` and reached Atlas.
- Render free instances sleep after ~15 min idle (first hit ~30–50 s); say so when handing the URL over.
- **Hand the owner ONE command, never a multi-line paste.** Chat redacts `KEY=`-style patterns (breaking
  quotes and `grep` lines) and multi-line pastes turn into `>` continuations or
  `syntax error near unexpected token '('`. Write the work as a script into the shared tree
  (`/shared/out/<task>.sh` in the sandbox = `/root/hermes_shared/out/<task>.sh` on the VPS), `bash -n` it,
  read secrets at runtime from `/root/.hermes/.env`, and give him `bash /root/hermes_shared/out/<task>.sh`.
  The sandbox's `/root` is NOT the VPS's `/root` — only `/shared` (and `/workspace`) are the same filesystem.
- Env values for Render live in the dashboard, not in a file; after changing any `VITE_*` value the owner
  must redeploy, not restart.
