# Comparing two versions of the same model (alias vs pinned ids)

Use when the vendor ships a new checkpoint and the owner asks "should we switch?" or "test old vs new".

## 1. First check whether the switch already happened

DeepSeek serves a stable alias (`deepseek-flash`), so a new checkpoint ships behind the **same model id**:

```bash
curl -s -H "Authorization: Bearer $KEY" https://api.deepseek.com/models
```

The response carries `name`, `context_window`, `effort.supported_levels` and a `client_metadata.deepseek-harness.badge`
(e.g. `1214`) — that badge plus the vendor changelog is the proof the alias points at the new version.
Pricing unchanged means there is **nothing to configure**: no model id edit, no `/model` switch, no restart.
Say that plainly rather than offering a migration. An availability line on a third-party provider's changelog
(Workers AI, a cloud marketplace) is only evidence that the checkpoint exists — the alias on the vendor API
is evidence your stack already runs it.

## 2. To A/B old vs new you need pinned ids

- Query every provider's model list from the host `.env` keys: OpenRouter lists both
  `deepseek/deepseek-v4.1-flash-1017` and `…-1214`, so one provider can serve both sides.
- Cloudflare Workers AI **free plan answers 403** for deepseek models ("not available on the Workers Free
  plan") even though the changelog announces them — check the plan before building a harness on it.
- Compare both versions through the **same provider** and state that provider in the report; a cross-provider
  comparison mixes serving differences into the model delta.

## 3. Reuse the team's own scorers

Do not write new graders. Load the existing test modules with `importlib.util.spec_from_file_location` and
call their `score(...)` with `extract_code(...)` / `parse_files(...)` (branch on `hasattr(mod, "parse_files")`).
For orders designed for the research pipeline, wrap them as
`"CODE_TASK:\n" + order_text + "\nไม่มีข้อมูลเพิ่ม\n"` — the `CODE_TASK:` marker makes `research.py` pass the
prompt through without appending its six-section report instruction, which is also the token-saving trick
(input was ~1.7k tokens for five orders). Use `temperature: 0`, request `usage.include`/`include_usage` and
log one JSON line per run (suite, pass/total, seconds, tokens in/out, cost).

## 4. Reading the failure mode: empty content with `finish_reason=length`

A model that spends its whole `max_tokens` on hidden reasoning returns `content: ""` and
`finish_reason: "length"` — the scorer then says `no code block`. That is **not** a wrong answer and not a
crash; record it as incomplete, raise `max_tokens` (e.g. 8k → 32k) and re-run **only that model** so the
token comparison stays fair. Measured on five orders: the older checkpoint needed 43k output tokens across the
five (one suite still unfinished at 32k) where the newer finished 67/67 in 10.5k output tokens — at the same
per-token price the older one is ~4× more expensive per finished task. Report tokens and seconds together with
pass/total; a score-only table hides exactly the thing the owner is being charged for.

## 5. Reasoning effort lives on the model, not on Hermes

`/models` returns `effort.supported_levels` and a default (DeepSeek: `low|high|max`, default `high`). Hermes
accepts more names and maps them. Higher effort multiplies output tokens — the same "thinks longer than its
budget" failure as above — so recommend `high` as the standing level, `low` for chat, and `max` per-run only;
never leave `max` configured. A live chat only changes with `/reasoning <level>`; `hermes config set` affects
new sessions, so say both halves.
