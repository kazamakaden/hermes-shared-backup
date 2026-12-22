## Hard-won rules

- **Never use the `gemini` CLI on this VPS.** Its streaming request gets 503 / hangs for minutes.
  Use `bin/gemini.py` (curl, non-streaming); REST `:generateContent` answers in ~1s.
- **Never use Python `urllib` on this VPS** for Google APIs: it hangs on the IPv6 handshake.
  Always shell out to `curl -sS --max-time N`.
- **Never pipe a fetched response straight into `python3 -`.** The yolo guard reads that as "run a script from the
  net" and blocks the command before you learn anything. Save first (`curl -sS … -o /tmp/r.json`) and parse from the
  file (`python3 -c "json.load(open('/tmp/r.json'))"`); the same body can then be re-read while debugging.
- `gemini` CLI headless also needs `GEMINI_CLI_TRUST_WORKSPACE=true` or `--skip-trust`; irrelevant
  once the REST wrapper is used, but that is the first error you will hit.
- **Do not sit through a hanging client's internal retries.** The CLI's backoff loop burned minutes per attempt
  and the user asked why it was slow. Kill it, probe the same endpoint with `curl -sS --max-time 30` at the REST
  layer, and only then decide: if curl answers, the client is the problem; if curl 429s, the key/plan is.
- **dsh needs `DEEPSEEK_API_KEY` exported** (`MISSING_CREDENTIAL` otherwise). `handoff.sh` sources
  `/root/.hermes/.env` — do not re-export by hand.
- **A dsh `--patch` replaces the whole entry config.** Passing only `model:` breaks boot with
  `Missing services: agentDefaultModel`; the patch must include `provider: deepseek-official`.
- `handoff.sh` must resolve the order path to absolute **before** `cd $WORKDIR`, or `$(cat $ORDER)`
  fails silently; `route.sh` needs the same treatment before it hands off.
- **Build prompts in Python, not in shell.** Thai prompts plus `$(cat brief) $(cat digest)` inside a
  heredoc or `printf` produce `unexpected EOF while looking for matching '` and an unusable script.
  `bin/research.py` exists for that reason: it reads the files and shells out to `gemini.py` once.
- **Patch host files with a script, not an inline ssh heredoc.** `ssh root@172.17.0.1 'python3 - <<PY … PY'` breaks
  the moment the Python body contains a single quote (the outer quoted string ends early and bash runs the second
  half as commands). Write the patch/verify script to `/shared/bin/_*.py` with `write_file`, then
  `ssh … 'cd /root/hermes_shared && python3 bin/_*.py'`.
- **An approval guard can lock the agent out of the host it manages.** Every team script here runs over
  `ssh root@172.17.0.1`; a deny rule on `ssh` itself therefore removes the ability to deploy, patch cron or post to
  Discord, and the override env var sits in the gateway process the agent cannot restart or re-env. Block the
  destructive remote payload instead (`rm -rf`, `dd of=`, `mkfs`, `crontab -e|-r`, `systemctl stop`, `chmod 777`,
  redirects into `/etc`/`/root`) and leave read/run calls alone. Say this before enabling no-approval mode — the
  the user hears "faster" and does not see the lockout coming. Setup and verification live in the `hermes-agent` skill:
  `skill_view(name='hermes-agent', file_path='references/security-privacy.md')`.
- **`set -e` plus a validator that exits 1 kills the rest of the script.** A `python3 bin/check_header.py` FAIL inside
  a `set -e` block aborted the deploy steps queued behind it, so the file was never installed and nothing said so.
  Wrap expected-FAIL probes with `|| true`, or run validations last.
- **Gemini image models are not free** on a free API key: `429 ... free_tier_requests limit: 0` for
  `gemini-*-image`, `nano-banana-*`. Text models are free; images need billing enabled.
- Free tier sends content to Google for training — keep keys, customer data and private repos out
  of CODER prompts.
- **A model's self-reported name is not its identity.** Asked "who are you" on one shared order, Groq `openai/gpt-oss-120b` answered "ChatGPT", Gemini answered only "ผู้ช่วย AI" and `openrouter/free` landed on ERNIE Bot. Read the identity from `engine=` in the log / the model id in `.env`, never from the reply; report the mismatch as a model-persona property, not a team bug.
- **A sweep must survive one bad task.** `ThreadPoolExecutor.map()` re-raises the first task exception in the
  consumer, so a single grader bug kills the whole run *before* any file is written and the session is left with no
  evidence at all. Wrap the per-task body in `try/except` and return an error row, write results incrementally, and
  redirect a long sweep to a log (`nohup … > /tmp/sweep.log 2>&1`) so a silent death is visible instead of inferred.
- Only Kamin approves `git push`; one worktree per task, and two engines never share files.
- **Version-control `/root/hermes_shared` before a multi-file edit pass, and say what "clean" means.** A day of
  router/gate/roster edits is unrevertable without it: `git init` in the shared tree, a `.gitignore` that excludes
  runtime output (`logs/ tmp/ images/ bench/ __pycache__/ _archive/`, `growth/*.jsonl`, `growth/*.md`,
  `research/*.report.md`, `research/*.digest.md`, `out/`) and every credential (`*.env`, `google_token.json`,
  `google_client_secret.json`, `*.key`, `*.pem`), then a baseline commit — 436 files / 3.3 MB here. Verify
  `git ls-files | grep -iE '\.env|token|secret'` returns nothing **before** committing; a secret in the first commit is
  in the history forever. Commit each change set with its measured result in the message, and read `git status --short`
  honestly: empty output means the tree is clean, not that git is broken — when Kamin runs it and asks "why nothing
  happens", show him `git log --oneline` / `git show --stat HEAD` instead of re-running status.
