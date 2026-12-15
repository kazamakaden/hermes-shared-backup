# Usage and Cost Audit — what the agent actually bills

Answers "how much do I spend per chat / per day?" with real numbers from local records, not estimates from prose. Works for the Hermes session itself and for `dsh` (DeepSeek Harness) runs, which bill the same DeepSeek key.

## Sources (all verified on a live box)

1. **Per-call usage — `$HERMES_HOME/state.db`, table `session_model_usage`.** One row per (session, model, billing_provider, billing_base_url, billing_mode, task): `api_call_count`, `input_tokens`, `output_tokens`, `cache_read_tokens`, `cache_write_tokens`, `reasoning_tokens`, `estimated_cost_usd`, `actual_cost_usd`, `cost_status`, `cost_source`, `first_seen`, `last_seen`. `task` is `''` for main turns and otherwise labels side calls — `background_review`, `approval`, `title_generation`. Confirm the column list before aggregating:
   ```python
   sqlite3.connect(DB).execute("select sql from sqlite_master where name='session_model_usage'").fetchone()
   ```
2. **Remaining balance:** `curl -s https://api.deepseek.com/user/balance -H "Authorization: Bearer $DEEPSEEK_API_KEY"` → `balance_infos[].total_balance` (separate `granted_balance` / `topped_up_balance`). Pull the key out of `.env` without printing it: `set -a; . ~/.hermes/.env; set +a`.
3. **Price list:** https://api-docs.deepseek.com/quick_start/pricing — the rendered page strips the model names out of the price table; fetch the markdown (`…/pricing.md`) or raise `char_limit` to ~30000 so the `deepseek-flash` / `deepseek-v4-pro` columns survive.
4. **`dsh` per-turn usage:** `~/.dsh/sessions/<path-key>/session-<uuid>/session.v4.jsonl.zstd` on the host. `zstd -dc` every file into one jsonl and read `data.usage` on `assistant/message` events — `inputTokens`, `outputTokens`, `cacheReadTokens`, `cacheWriteTokens`, `totalTokens`. There is no `type: usage` event; grep the dumped JSON for `inputTokens`. Prices are the same DeepSeek rates, so cost = tokens × price.

## Procedure

1. Query the usage table on the host (it is WAL-active; either run the query there, or copy `state.db` **plus** `state.db-wal` and `state.db-shm`, otherwise the newest turns are missing). Use `python3 - <<'EOF'` with a single-quoted heredoc; piping the ssh output through `head` masks the real exit code when the script raises.
2. Aggregate in five cuts and print all of them: totals; by model; by `task`; by day (UTC, from `last_seen`); and the **per-session distribution** — count, mean, median, p90, max, and buckets (`<$0.01`, `0.01–0.03`, `0.03–0.10`, `>0.10`). A "per chat" question is a per-session question: the mean is skewed by a few long sessions, so the median is the number the user actually feels.
3. Recompute cost independently from tokens × the published price list and compare against `estimated_cost_usd` before quoting it (see the off-peak trap below). Report cache-read tokens on their own line.
4. Compute cache hit ratio as `cache_read / (cache_read + input)`. It is routinely ~95–98%, which is why input barely bills and output dominates.
5. For `dsh`, sum `totalTokens`/`outputTokens` per session and price them with the same table; state plainly that the figure is projected from tokens if no balance delta exists for that window.
6. Report per-chat and per-day as ranges, name the exact source (table, path, endpoint), and name the pricing window in force at the time of the answer.

## Pitfalls

- **`estimated_cost_usd` is off-peak-only.** On a live DB the flash total matched the off-peak recompute exactly (cache-hit $0.003 / miss $0.15 / output $0.60 per 1M) while the peak recompute was ~2× that. Peak is 01:00–04:00 and 06:00–10:00 UTC, Mon–Fri, excluding Chinese public holidays. Quote the stored figure as the floor, ×2 as the ceiling, and say which window the session is in — never present the stored number as the bill.
- **Never add `cache_read_tokens` into `input_tokens`.** Cache reads are ~30× cheaper per token; merging them inflates the input side and buries the real driver, which is output + reasoning tokens.
- **`task` rows are real spend, not noise.** `background_review` and `approval` calls are billed like main turns; dropping them undercounts by roughly 20% on an active day.
- **`dsh` writes usage twice per step** (event-level `usage` and a copy inside the assistant message). Dedupe per (session, turn, step) or the token total doubles.
- **Balance is not a meter.** `total_balance` only moves in cents and includes grants; use it to answer "how much runway is left", never to derive per-call cost.
- **This user wants Thai, numbers over adjectives, and both the per-chat and per-day figure** — plus what is still unmeasured called out at the end rather than quietly omitted.

## Runnable report

`subscription-plan-advisor` ships `scripts/hermes_usage_report.py` — `python3 hermes_usage_report.py <state.db>` prints the five cuts above plus a peak-vs-off-peak re-price of the same tokens. Use it instead of re-hand-writing the aggregation, and keep the hand-written pass for the follow-up questions (per-day split, task breakdown, comparisons).

For turning the measured numbers into an all-in monthly figure (fixed VPS/server cost, per-chat and per-call allocation) and comparing against flat subscriptions or other providers' rate cards, that same skill's reference `agent-vs-subscription-costs.md` is the continuation.
