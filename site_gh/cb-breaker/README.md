# cb-breaker — a tiny SQLite API circuit breaker

One ~150-line Python file, stdlib only, that stops every caller from hammering a
rate-limited or dead API. State lives in a single SQLite file so cron jobs,
scripts and agents share one view of provider health.

## Cooldown rules

| Status | Cooldown |
|---|---|
| 401 / 402 / 403 | 6 hours |
| 429 | 15 minutes |
| other errors | 2 minutes |

## CLI

```bash
python3 breaker.py check groq      # exit 0 = allowed, exit 2 = cooling down
python3 breaker.py fail groq 429   # start a 15-minute cooldown
python3 breaker.py ok groq         # clear cooldown
python3 breaker.py status
python3 breaker.py reset groq
```

## Library

```python
from breaker import Breaker

b = Breaker("/var/lib/myapp/breaker.db")
if b.allow("groq"):
    try:
        resp = call_groq()
        b.success("groq")
    except APIError as e:
        b.failure("groq", e.status)   # 401/402/403/429 -> auto cooldown
```

Set `BREAKER_DB=/path/breaker.db` or pass the path; default is `~/.breaker.db`.

## Why

Free-tier LLM APIs fail in bursts: 401 on a rotated key, 402 on empty credit,
429 on quota. Without a shared breaker every cron job retries into the failure
and burns time. With it, one caller records the failure and the rest fail over
immediately.

MIT licensed. Single file, no dependencies.
