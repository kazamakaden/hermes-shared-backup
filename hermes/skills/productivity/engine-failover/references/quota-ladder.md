# Quota ladder — counters, thresholds, skip file

Use when a chain must not walk into a paid engine or a dead quota wall unattended.

## State

One JSON file per local day, e.g. `growth/quota/2026-11-15.json`:

```json
{ "gemini": 17, "groq": 10, "deepseek": 4, "deepseek_usd": 0.012 }
```

Key by the operator's local date (`UTC+7` for Bangkok) so the reset lands at local midnight without a cron job —
there is no "re-enable" step to forget.

Limits come from env so a plan change needs no code edit: `GEMINI_DAILY_LIMIT=20`, `GROQ_DAILY_LIMIT=300`,
`DEEPSEEK_DAILY_USD=0.50`, `WARN_AT=0.7`, `BLOCK_AT=0.8`. Infinite-limit engines (local harnesses) still get a row so
`status` shows them as USE.

## Ladder

| share of limit | state | action |
|---|---|---|
| < 70% | USE | normal |
| 70–79% | WARN | keep going, but pick a non-blocked engine first |
| ≥ 80% | STOP | write to skip file; do not call |

Meter token-billed engines by **dollars** (`<engine>_usd`), not calls — a call count says nothing about a balance that
drains in fractions of a cent per request.

## Commands

```bash
python3 bin/quota_guard.py check gemini        # exit 0 = usable, 3 = at/over 80%
python3 bin/quota_guard.py add gemini          # +1 after a real call
python3 bin/quota_guard.py add deepseek 0.003  # +1 and +$0.003 measured spend
python3 bin/quota_guard.py status              # table: used/limit, %, state, what is blocked today
python3 bin/quota_guard.py skipfile            # (re)write growth/quota/skip.txt
```

## Runner side (the half that actually saves the request)

In the engine runner, before the loop:

```python
skip = set()
f = pathlib.Path("/root/hermes_shared/growth/quota/skip.txt")
if f.is_file():
    skip = {ln.strip() for ln in f.read_text(encoding="utf-8").splitlines() if ln.strip()}
for name, fn in ENGINES:
    if name in skip:
        errors.append(f"{name}: skipped (quota)")
        continue
```

Blocking in the dispatcher only decides which script runs; the script's own chain still fires every engine in its list.

## Pitfalls

- **Counters that only see routed work undercount.** A script calling an engine directly must call `add` itself, or
  `status` reports 0% while the provider is already returning 429.
- **A limit that is lower than the counter hides the cliff.** When the counter says 2/20 and the provider says 429, the
  model-level quota is tighter than the plan page — pin the observed ceiling into the limit, not the advertised one.
- **`check` must return a distinct exit code** (e.g. 3) so callers can branch on it without parsing text.
- **Write the day file under the live mount.** In a container, a helper resolving `/root/hermes_shared/...` reads a
  stale snapshot and reports a fresh day with zero usage.
