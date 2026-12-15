# Seat split — who carries what work

Owner policy. Applies to every dispatch on this team; `route.sh`'s kind map and the ORDER header implement it.

| Work | Seat | ORDER `kind:` |
|---|---|---|
| Heavy / large code: SQL, Rust, TypeScript, Go, C++, Java, refactor, migrate | paid 120B seat (SambaNova `gpt-oss-120b`) | `sql` `rust` `typescript` `ts` `golang` `cpp` `java` `hardcode` `bigcode` `refactor` `migrate` |
| Boring: rename, format, summarize, classify, strict JSON, short functions | free seats, groq → cer → cf | `code` `json` `rename` `format` `summarize` `classify` |
| Any multi-step loop | **the main agent only** — it owns the counter and calls a seat one step at a time | `agent` |
| Thinking / judgement | the main agent; dsh-pro is a fallback, not a seat | `deep` |
| Thai writing, copy, posts, ads | **the main agent writes it**; free seats may draft or do mechanical rewrites only | `thai` `copy` `ad` `writing-th` `post` `content` |
| Frontend: HTML, CSS, React, Vue, Tailwind, landing pages | gemini (Gemini 4 Hydrogen) | **dsh-pro, automatically, when gemini stops answering** | `frontend` `ui` `css` `html` `react` `vue` `tailwind` `landing` |
| Research / finding | the SEARCHER pipeline (`bin/deep_team.py`: keyless MCPs → writer → critic). The paid coding seat is never used here | `research` `report` |

The paid coding seat is scoped in `route.sh` at two points, and both are required: the kind map remaps an
out-of-scope `ENGINE` to a free seat, and a `case "$KIND"` filter deletes the seat from `CHAIN` for those kinds —
remapping alone leaves it as the second hop, so a writing job whose primary fails hands the work to the seat that
was excluded. Prove each direction per kind: an out-of-scope kind shows a chain with no such seat plus an echo
naming the scope remap, and an order whose header *names* the seat but whose kind is out of scope still gets
remapped. The reason Thai copy is the main agent's: with the house writing guide loaded the seat passed the number
and style gates while inventing benefits that were absent from the facts, and no digit or word-list gate can see an
unsupported sentence.

The frontend class carries its own fallback branch, because the router's generic "dead primary → free default"
remap would hand a visual deliverable to a chat seat: set a class flag in the kind map and branch to dsh-pro *before*
the generic remap, then give both engines their own chain case so the dry run reads `gemini dsh-pro` normally and
`dsh-pro gemini` when the primary is the one down. Mechanics: `engine-failover` → "A work class whose fallback is
pinned needs its own branch".

The paid seat earned coding duty by **executed** tests in three runtimes (SQL window query run against
seeded rows; a TypeScript file run with `node file.ts`; a Rust file compiled and run), not by a proxy score.
Measurement method: `engine-failover/references/heavy-code-qualification.md`.

## Hard rules

- **Named expensive seats are opt-in, per request.** Luna (and any person-seat outside the roster) is dispatched
  only when the owner names her in that same request; an owner remark like "she is too expensive, do not call luna"
  is a standing block on the default chain, not a temporary mood. When in doubt, run the free path and say which
  seat you skipped and why.
- **Research dispatch runs free engines only** (gemini → groq → cer → cf), with `deepseek` kept `PERMANENT` in
  `growth/quota/dead.txt`. A paid hop at the end of the writer chain spends credit the moment the free ones
  rate-limit, which is exactly when nobody is watching.

- No engine runs its own loop. The paid seat was measured at ≤3 dependent tool steps; past that it drops
  steps and returns a plausible wrong number with `finish_reason: stop`. Silent wrong numbers are the
  expensive failure, so the harness counts and gates every step.
- Groq was revoked by the owner as an agent seat. Do not re-propose it for that role, not even as a fallback
  argument. It may serve short single-shot text jobs only.
- Do not propose additional DeepSeek seats. dsh/dsh-pro are fallbacks, not seats.
- Caps on both axes in `bin/quota_guard.py` (requests *and* USD, sized from the heaviest job class it will
  carry). `PAID_DISABLED=1` must block the paid coding seat in **both** `route.sh` and `handoff.sh`; prove it
  with a dry run in each state plus one real end-to-end order that prints `success=<seat>`.
- When the owner says a seat "can't do" a role, that is final: drop the proposal, do not re-argue it later.
- The host's `AGENTS.md` is a protected file: a write is refused until the owner authorises it, and one authorisation
  covers that edit only. Ask once, plainly; when it is granted, append a dated `SUPERSEDES` block that states the new
  seat rules and which of the older seating lines it overrides — never rewrite the historical rules in place, and never
  retry the write through another path after a refusal.
