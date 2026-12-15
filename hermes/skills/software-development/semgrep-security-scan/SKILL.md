---
name: semgrep-security-scan
description: "Static security scan of a repo with the Semgrep CLI."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos]
metadata:
  hermes:
    tags: [security, semgrep, static-analysis, vulnerabilities, review, sast]
    category: software-development
    related_skills: [requesting-code-review, linux-server-hardening, systematic-debugging]
---

# Semgrep Security Scan

Static analysis that finds injection sinks, hardcoded secrets, dangerous APIs and
framework-specific bugs. Runs locally: **no account, no OAuth, no tunnel** — install
the CLI and scan. (The hosted Semgrep MCP is optional and only adds dashboards/autofix;
it needs a browser login the agent cannot perform.)

## When to Use

- Before a commit, deploy, or handover on code you did not write alone.
- Auditing an unfamiliar repo or a delegated engine's output.
- The user asks for a security review, vulnerability check, or "scan this project".
- After a dependency bump that touched security-sensitive paths.

Skip it for docs-only changes and for vendored/`node_modules` trees.

## Install and verify

```bash
python3 -m pip install --quiet semgrep && semgrep --version
```

`pip install` may warn about unrelated dependency pins; ignore it as long as
`semgrep --version` prints. Registry rules are fetched over the network at scan time,
so a truly offline box cannot use `--config p/...`.

## Scan

```bash
semgrep scan --config p/default --json --quiet \
  --exclude node_modules --exclude .git --exclude coder-logs \
  /path/to/repo > /tmp/semgrep.json 2>/tmp/semgrep.err
```

Rule packs, pick by intent: `p/default` (broad), `p/security-audit`, `p/secrets`,
`p/owasp-top-ten`, plus a language pack (`p/python`, `p/javascript`, `p/typescript`, `p/golang`).

Always exclude log/output directories. Semgrep parses JSON blobs as JavaScript and
reports a flood of `Lexical error` / `Syntax error` entries in `errors[]` that are not
findings — they drown the real result.

## Summarize, never dump

Parse the JSON and report counts, never the raw array:

```python
import json, collections
d = json.load(open('/tmp/semgrep.json'))
res = d.get('results', [])
sev = collections.Counter(r['extra'].get('severity', 'UNKNOWN') for r in res)
print(len(res), dict(sev))
for r in res[:20]:
    print(r['extra']['severity'], r['check_id'].split('.')[-1],
          f"{r['path']}:{r['start']['line']}")
```

## Triage

- **ERROR** — real sink: fix before shipping, or prove why it is unreachable.
- **WARNING** — review. `exec-detected`, `dynamic-urllib-use`, `using-http-server` are
  frequently test-harness or dev-server noise, but each needs a one-line verdict.
- **INFO** — note it, do not lead with it.
- Group by `check_id` before listing files: 6 findings from 2 rules is one fix and one
  conversation, not six.
- Quote `path:line`, never just the rule name — the user needs to open the file.

## Fixing

Make the smallest correct change and re-run the same command to confirm the finding is
gone and the count dropped only by what you fixed. Never "fix" a finding by deleting the
test or by adding a suppression comment without naming the reason.

For multi-file cleanup, hand the fix to the coding engine and use the scan as the gate:
`scripts/run_dsh.py` from `coding-subagent-bridge`, with "semgrep scan returns 0 ERROR
findings and the suite still passes" as the success condition.

## What semgrep cannot see — check by hand

Pattern matching misses logic. Spend the extra ten minutes on these four, and *prove*
a finding by running it rather than asserting it from a code read.

**1. Static file servers and path handling.** Read the handler, then reproduce:

```bash
cp -a /path/to/app /tmp/scantest && cd /tmp/scantest
PORT=18080 node server.js          # run as a background process, not `&` in a foreground call
curl -s -o /dev/null -w '%{http_code}\n' --path-as-is 'http://127.0.0.1:18080/%E0%A4%A'
ps -p <pid> >/dev/null && echo alive || echo died
```

- An unguarded `decodeURIComponent()` throws `URIError` inside the request listener; Node
  then exits and **one malformed URL kills the whole server**. Fix is a `try/catch`
  returning 400.
- `fs.readFile` follows symlinks, so `ln -s /etc/passwd public/x.txt` and a plain GET
  returns the file with 200 even when `../` traversal is blocked. Fix is `fs.realpath`
  plus a `ROOT + path.sep` prefix check (a bare `startsWith(ROOT)` also accepts a sibling
  directory named `ROOTx`).
- Confirm traversal separately (`../../etc/passwd` and `%2e%2e%2f…`) so you report what is
  actually open instead of assuming.
- **When verifying the fix, assert the property, not a status code.** Once `fs.realpath` is
  in place a path that does not exist fails with `ENOENT`, so return 404 for that and keep
  403 for a realpath that resolves outside `ROOT` — otherwise every missing file becomes a
  permission error, which is a regression a test battery full of `expect 403` will miss.
  Traversal attempts then legitimately answer 404 (the normalised path does not exist); the
  proof the escape is closed is that no outside content is returned, not that the code is
  403. Test the battery against both a missing file (404) and a planted symlink (403).

**2. Authz and information disclosure.** Enumerate every route and ask what it returns to
an unauthenticated caller. Info endpoints leaking `os.hostname()`, `cpus`, `loadavg`,
node version, or uptime are a finding even when nothing is writable.

**3. Dependencies.**

```bash
pip-audit -f json --progress-spinner off > /tmp/audit.json    # python
npm audit --json                                              # node
```

Report package · version · CVE count, and say **which environment** was scanned: the
agent's own interpreter is not the project's venv, and a container image is not the app.
CVE count alone is not severity — say which package actually processes untrusted input.

**4. Secrets.**

```bash
gitleaks git /path/to/repo --redact -f json -r /tmp/gl-git.json    # history
gitleaks dir /path/to/tree --redact -f json -r /tmp/gl-dir.json    # working tree
```

- `--redact` is mandatory: without it the JSON contains the secret values you are about
  to read into the transcript.
- Exit code 1 means findings exist, 0 means clean — do not treat 1 as a tool failure.
- Expect false positives from caches of web pages and third-party public keys; triage by
  path (`cache/`, vendored docs) before alarming.
- Check permissions of every secret file (`stat -c '%a %n'`): a `.env` or OAuth token file
  at 644 is world-readable on a shared box and is a real finding even though gitleaks
  reports the *content*, not the mode.

## Report shape

Counts first (`findings, by severity`), then one bullet per verified issue as
`path:line` + a one-line verdict — *real*, *false positive*, or *accepted risk* — then the
smallest fix. State what you did not check. Thai for this user, and attach long reports as
both `.md` and `.txt` rather than pasting them.

## Pitfalls

- **A clean scan is not proof of safety.** Semgrep matches known patterns; business-logic
  flaws and authz gaps are invisible to it. Say what was scanned and what was not.
- **Registry fetch can fail silently offline** — check `errors[]` and the stderr file before
  reporting "0 findings".
- **Generated code produces noise.** Exclude build output, migrations snapshots, vendored
  trees.
- **Secrets found in git history are still leaked** even after you delete the line; the
  answer is rotation, not deletion.
- **A stale process on the test port answers for the old build.** A previous run's server
  still bound to the port makes every result a lie — the patched file is on disk while the
  pre-patch process serves requests. Kill by PID, confirm the port is free, then start the
  new build on a fresh port. Never clean up with `pkill -f "node server.js"`: the pattern
  also matches the wrapper shell the terminal tool runs commands in, so it SIGTERMs its own
  session (exit 143) and you lose the test output you were about to read.
- Report in Thai to this user: counts first, then `path:line` bullets, then the one fix.
