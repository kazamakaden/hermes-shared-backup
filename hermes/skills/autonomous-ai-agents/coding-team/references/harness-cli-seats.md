# CLI harnesses as engines: dsh, Pi, Ness

Three terminal coding harnesses that back existing seats — they are engines, not new seats. Seat count stays fixed;
the split is **plan → dsh, code → Pi, multi-step/batch → Ness**. Wrappers live at `/shared/bin/{dsh,pi,ness}.sh` and
take `("prompt", workdir)`.

## Install (idempotent, free — no subscription)

```bash
npm install -g @deepseek-ai/dsh                                  # DeepSeek Harness
npm install -g --ignore-scripts @earendil-works/pi-coding-agent  # Pi; Node >= 22.19
pip3 install ness-agent                                          # Ness; Python >= 3.12
```

`bash /shared/bin/harness_setup.sh` checks all three, then smoke-tests each with one short request. Re-run it instead
of hand-installing; it skips anything already present and never replaces the host's `dsh`.

Host and sandbox versions can differ (e.g. the host carrying an older dsh than the sandbox) — report both rather than
assuming the box you are probing is the box that runs the work.

## Invocation

```bash
dsh headless "task"                     # one task, print, exit (profiles: dsh web | dsh tui | --profile <name>)
pi  --provider deepseek --model deepseek-flash --print "task"
ness --print --model deepseek-flash --base-url https://api.deepseek.com/v1 --api-key "$KEY" "task"
```

- **Pi's `--model` must be a catalog id, not the provider's API name.** The catalog under
  `@earendil-works/pi-ai/dist/providers/data/<provider>.json` lists ids such as `deepseek-flash` / `deepseek-v4-pro`;
  passing `deepseek-chat` still hits the API but warns `Model "..." not found for provider ... Using custom model id`.
  Read the catalog once instead of guessing.
- **Ness is 0.x**: an error body with a string `code` crashes its pydantic unmarshaller (`int_parsing`) and hides the
  real HTTP status. Wrap it and read the tail, or use Pi/dsh for anything where the error text matters.
- Pi has no sub-agent and no plan mode in the box; Ness carries plan/act modes and git worktrees; dsh carries the
  profile/plugin stack. Route multi-branch work to Ness and planning to dsh, not the other way round.

## Proving the wiring without a real secret

Run one request with a deliberately invalid key and assert on the provider's own auth error:

```bash
DEEPSEEK_API_KEY=sk-invalid pi --provider deepseek --model deepseek-flash --print "say ok"
# 401 Authentication Fails ... = transport, endpoint and header are correct
```

"No API key found" means the variable never reached the process; a 401 string means it did. That distinction is the
whole test — do not report a harness as wired when the only evidence is a config file you wrote.

## Keys when the consumer runs in the sandbox

The sandbox cannot read the host's `/root/.hermes/.env`, so copying the key by hand is a dead end no matter what the
owner authorises. Resolve `env var → /shared/kb/<name>.key` in the wrapper (`/shared/bin/keylite.sh`; strip a
`NAME=` prefix, take the last non-empty line) and give the owner structural one-liners that never contain a
key-shaped string:

```bash
mkdir -p /root/hermes_shared/kb
awk '/^DEEPSEEK_API_KEY/{print}' /root/.hermes/.env | tail -1 > /root/hermes_shared/kb/deepseek.key
chmod 600 /root/hermes_shared/kb/deepseek.key
```

Verify with `len=`/prefix/tail only, then run the smoke test. Wrappers exit 9 with an explicit "no key" line rather
than launching a harness that will fail upstream.

## Pitfalls

- **`--ignore-scripts` for Pi, not for dsh.** dsh needs its native postinstalls (`node-pty`, `koffi`); Pi explicitly
  does not require lifecycle scripts.
- **Never point a harness at a directory you have not chosen.** `cd` is part of the wrapper for a reason: all three
  edit and run files in their working directory.
- **A harness that answers `ok` on a one-liner is not yet a worker.** Acceptance is measured on the first real ORDER
  (does the plan arrive in the required FORMAT, does the patch apply), not on the probe.
