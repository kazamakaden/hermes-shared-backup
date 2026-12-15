# Persona stack — three voices on one agent (procedure + measured results)

Used when Kamin asks Agent Ka to be several people at once (Sinek, Ogilvy, Halbert), or when a
copy/writing job needs more than one lens.

## Verdict

A single answer that contains three personas is the **worst** arrangement measured. Voices belong in
separate passes; the reply Kamin reads carries **one** voice.

## The 3-pass protocol

1. **Sinek pass** (≤6 lines): what this piece serves (why), who benefits, what is lost if it fails.
   No numbers, no selling in this pass.
2. **Ogilvy pass** (list): facts that are verifiable · claims with no evidence → mark `[ต้องวัด]` ·
   the single promise of the piece · what must not be written. This pass holds a **veto**.
3. **WRITER pass (Halbert)**: headline + offer + reason to act now, using only facts the Ogilvy pass
   approved.
4. **Ogilvy merge**: one answer. Halbert's wording survives only if no unapproved claim rode along.

Prompt lines that the measurement proved necessary:

- `ห้ามเพิ่มข้อเท็จจริงใหม่ ใช้เฉพาะใน FACTS` in the checking pass.
- `ห้ามใช้คำเปรียบเทียบ (ที่สุด/ดีกว่า/เร็วขึ้น/คุ้มที่สุด) ถ้าไม่มีตัวเลข` in the writing pass.
- Keep the FACTS block explicit and short (product, audience, price, what is delivered, what is NOT
  known yet). The unknown line is what stops invented proof.

## Measured results (Groq `openai/gpt-oss-120b`, Thai brief, five calls, 7.6 s total, $0)

| Arrangement | Calls | Reply chars | Claims not in FACTS |
|---|---|---|---|
| Ogilvy alone | 1 | 231 | 0 — but no hook, no reason to act |
| 3-pass (Sinek → check → write) | 3 | 329 + 944 + 518 | 1 superlative in the final copy; **the checker itself invented 2 facts** (an "≈8 hrs" estimate, a "PDF" format) |
| Three voices in one answer | 1 | 997 | ≥2, incl. an invented personal testimonial, and it returned three unusable posts instead of one |

Interpretation: the 3-pass shape wins on structure per unit of risk, Ogilvy-alone wins on cleanliness
but does not sell, and the single-answer form is where fact discipline collapses.

## External evidence this rests on

- Multi-persona self-collaboration exists but the synergy was shown only on GPT-4, not smaller models
  (arXiv:2307.05300) — do not assume it transfers to DeepSeek/Groq.
- At equal thinking-token budgets, a single agent matched or beat multi-agent setups on multi-hop
  reasoning; a sequential pipeline survived heavy context contamination better (arXiv:2604.02460).
- Separate the writer from the checker; doing both in one call loses (Anthropic, building effective
  agents).
- Persona drift appears within ~8 conversation rounds (arXiv:2402.10962).

Scope caveat to state when reporting: none of that literature tested DeepSeek, Groq, or Thai. The
numbers above are the on-box measurement; the papers are the reasoning about why.

## Why the header beats the persona (2×2, 72 calls, $0)

Arms: A nothing · B role only · C ORDER header only · D role + header, crossed with two bug-finding tasks
(easy: ZeroDivisionError; subtle: mutable default `tags=[]`), 2 reps, 4 seats (groq, openrouter, dsh, dsh-pro).

| Arm | FORMAT ok (easy / subtle) | Bug found (easy / subtle) | chars |
|---|---|---|---|
| A nothing | 75% / 75% | 100% / 100% | ~555 |
| B role only | **50% / 43%** | 100% / 100% | 620 / 743 |
| C header only | **100% / 86%** | 100% / 100% | 550 / 888 |
| D role + header | 71% / 71% | 100% / 86% | 746 / 739 |

Mechanism, from sources worth quoting to Kamin:

- **A task-specific specification beats a generic one.** Swapping task-specific prompts for a generic
  "better" template cut extraction pass rate 100% → 90% and RAG compliance 93.3% → 80% (arXiv:2601.22025).
  A header names what *this* job must deliver; a persona is a reusable rule that says nothing about it.
- **There is a rule-count ceiling.** Perfect-response rate collapses to 0% by N=80 instructions for every
  model, every rendering format, both placements (arXiv:2607.19257 — preprint, not peer reviewed). A persona
  line arrives with silent rules (tone, persona's habits, expansion) that compete with the job's own rules.
- **Rendering style is not the lever.** No model showed a reliable markdown advantage, so do not polish the
  header's looks; what wins is having measurable `DONE`/`FORMAT` fields at all.
- **Placement matters as much as format, and its direction is model-specific** — restate `FORMAT` at the end
  as well as the top instead of betting on one position.

Reporting discipline: neither task separated the engines on accuracy (all 100%), so the honest result is
"every seat is reliable at this size", never "model X is smarter". Say the accuracy axis was saturated, and
that both papers tested Claude/Gemini/Qwen in English — the DeepSeek/Thai link is inference, not measurement.

## Rerun the measurement

```bash
ssh root@172.17.0.1 'cd /root/hermes_shared && set -a; . /root/.hermes/.env; set +a; python3 bin/persona_ab_test.py'
```

Writes `logs/persona_ab_<stamp>.md` containing every prompt sent and every reply received, plus a
per-call table (wall time, prompt/completion tokens, chars, `[ต้องวัด]` count). Add or remove entries in
`CALLS` to test a new arrangement; keep the FACTS block identical across arms or the comparison is void.

## Round 2 — the whitelist rerun (what changed and what it proved)

Script: `bin/persona_ab_test2.py`. Same three arms, but every prompt now carries a numbered whitelist
(`F1..Fn`, including an explicit "what is NOT known" line), the checker is told `ห้ามเพิ่มข้อเท็จจริงใหม่`,
comparative vocabulary is banned, and the writer pass receives the checker's actual output (chaining).

| Arm | Calls | Reply chars | Flags |
|---|---|---|---|
| Ogilvy alone | 1 | 543 | clean, no hook, no reason to act |
| 3-pass with chaining | 3 | 587 + 609 + 374 | clean; the writer reused the reviewer's promise verbatim |
| Three voices in one answer | 1 | 382 | clean but limp: Halbert collapsed into a single CTA |

Conclusions to carry forward:

- **The whitelist is what fixes the checker.** Round 1 invented an "≈8 hrs" duration and a "PDF" format;
  round 2 quoted F1–F5 only. Never dispatch a checking pass without an explicit allowed-facts list and a
  "do not add new facts" sentence.
- **Chaining is the load-bearing part of the 3-pass win**, not the number of personas: feeding the reviewer's
  output into the writer prompt is what keeps the merged answer honest.
- **Removing the lie can also remove the punch.** With rules enforced, the single-answer three-voice arm stopped
  fabricating and lost its hook; the sequential arm kept both. Judge arrangements on structure per unit of risk,
  and say so plainly instead of declaring a winner on one weak axis.
- **Auto-flags produce false positives on the reviewer pass** — it quotes banned words to forbid them and its
  `F1..F5` labels parse as stray numbers. Either exclude the reviewer arm from flagging or read the flags by
  hand; a harness that flags its own meta text looks exactly like a model failure.
