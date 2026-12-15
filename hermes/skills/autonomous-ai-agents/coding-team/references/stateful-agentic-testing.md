# Stateful / multi-turn engine tests (agentic gaps)

Single-shot orders (`handoff.sh <engine> order.md`) cannot measure memory across steps: every call starts blank. A
"long agentic" test needs an accumulating `messages` array, which means calling the OpenAI-compatible endpoint directly
from Python (`groq`, `cer`, `zai`, `gem` style endpoints) instead of going through `handoff.sh`. Label the engines you
tested this way as "multi-turn" and the single-shot seats as "not measured" rather than as failures.

## Harness shape (`bin/agentic_long.py` on the host)

- Fixed turn list `(tag, question, expected_value)` where each turn **depends on the previous answer** — one running
  total, a percentage of it, a count, a new total, a difference, then a JSON recap of all five. Six turns is enough to
  separate "holds state" from "recomputes from the last message".
- Per engine: append `{"role":"user"}`, call, append `{"role":"assistant","content": out}`, then the next question.
  `temperature: 0`, `max_tokens` ≥800.
- Grade each turn by the **last number in the reply** after stripping the `handoff` tail; grade the recap turn by
  `json.loads` on the longest `{…}` block and comparing all fields with a 0.01 tolerance.
- Accept an engine filter from `argv` so a rerun costs one engine, not the whole matrix.
- Write `logs/agentic_long.md`: a summary table plus the raw reply per turn, so a wrong answer can be quoted.

## Rules that keep the result honest

- **A rate-limit reply is "not measured", never ❌.** `Requests per minute limit exceeded` from Cerebras means the turn
  never ran; scoring it as a capability miss turns a quota into a fake finding. Print the provider error next to the
  row and exclude it from the total.
- **A rate-limited *install* is a parking decision, not a hire.** An engine that answers `429 … rate-limited upstream`
  on every probe stays wired in `handoff.sh` and out of `route.sh` — say "wired, parked".
- **Compare a frontier model only as far as you can measure it.** With no vendor key the competitor's column is
  aggregator-sourced (index, coding, agentic delta, SWE-bench range) and every table must say so; the honest sentence
  is "this shows our free seats hold state for 6 turns — it does not show we match the frontier on repo-scale work".
- **State the cost of the switch.** Dropping the paid seat demotes the depth leader (dsh-pro 84% → groq 78%) and the
  level ladder (98.8% → 89.7%); quote both numbers when reporting free-only mode so Kamin sees what he traded away.
