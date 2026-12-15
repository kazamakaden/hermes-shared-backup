# Spec-first code generation (make an LLM write to team standard)

Attach a written standard to every code request instead of re-explaining rules in the prompt. Two layers:

- `spec/HOUSE_RULES.md` — the owner's non-negotiables, ~15 lines: allowed stack and pinned versions, banned
  constructs, API response shape, minimum tests, Definition of Done, language of the report. This file wins over any
  language spec when they disagree; if they genuinely conflict, stop and ask instead of guessing.
- `spec/<LANG>_STACK.md` — one per language, seven fixed sections: (1) pinned versions + build/test/lint toolchain,
  (2) 5–8 hard rules, (3) project layout, (4) error-handling pattern, (5) test framework + minimum cases,
  (6) lint/format/type-check that must pass, (7) pre-delivery checklist. Fixed sections make the files verifiable
  (`grep -c '^## '` == 7) and comparable across languages.

## Wiring

- One loader decides what the model sees: `load_manual(lang)` returns HOUSE_RULES + that language's spec; the caller
  guesses the language from task keywords when `--lang` is absent. Every code path (single-shot codegen, benches,
  multi-role) calls the loader — a manual that only one entry point reads is not a team standard.
- Keep generation separate from verification: a generator script builds `brief = manual + task`, sends it, and saves
  the raw reply; compile/test/scan run afterwards on the saved files, never inside the prompt.

## Cost and mode (a manual is input tokens on every call)

Price the manual before shipping it into every path, and ship two sizes:

| mode | contents | tokens |
|---|---|---|
| full (code paths) | HOUSE_RULES + one `<LANG>_STACK.md` | ~3,180 |
| minimal (writing/research paths) | only the report/DoD section (~1.2k chars) | ~430 |

~3,180 tokens is +84% on top of a trimmed research digest (~3,800 tokens), so attaching the full manual to a
prose job is pure waste — the rules that bind prose fit in the minimal slice. Measure with `chars/2.8` for Thai
files rather than guessing, and expose the choice as a loader parameter (`load_manual(lang, mode=...)`) so each
entry point states which size it takes.

Cost per generation on the cheap tier is ~$0.0005 for the full manual ($0.00001 on a cache hit), and it is repaid
the first time it prevents a regeneration (~2× a job). Two multipliers worth knowing: the manual is a **stable
prefix**, so putting it above the task and sources in that order keeps the provider's prompt cache warm; and a
compact rules block (~100–150 tokens, one line per rule) held a small coding task as well as the full spec in a
side-by-side attempt, so routine jobs can run on the compact form while the full manual is reserved for
project-standard work. Compression evidence: gisting-style rewrites of an always-on prompt cut ~6,000 → ~1,500
tokens with no measured quality loss, and negative constraints ("never X") outperform positive directives, which
is why the banned-construct list earns its tokens more than prose style guidance.

## Measured effect (9-assert coding bench, 5-section report brief)

| | no manual | manual + spec |
|---|---|---|
| unit tests produced | 0 | 4 (Rust) / 13 (Python, pytest) |
| doc comments | 0 | 8 |
| error handling | bare status codes | `thiserror` + `anyhow` + `IntoResponse` |
| compiles | yes | yes |
| cost / file | ~$0.0007 | ~$0.0013 (4–6 s) |

So the manual buys **tests and structure**, not intelligence — say that plainly rather than claiming better code.

## Compliance scoring ("how much did it follow the script")

A green scan answers "no banned construct"; it does not answer "does this look like the code we asked for". Score a
contract instead — `{lang, files[], symbols[], min_tests}` — and report one percentage:

- four checks, equal weight: required files present · required symbol names present (`\b<name>\b` in the body) ·
  test count ≥ `min_tests` · scanner finds no violation; pass at ≥90%,
- read the contract from a file next to the spec (`spec/contracts/<stack>.json`) so the same scoring runs on a
  later regeneration, and score the *files on disk*, never the chat reply,
- a real run scored 75%: filenames 1/1, symbols 3/3, tests 3/3, one scanner hit (`.expect()` in `main()` at bind).
  That is the honest shape of a first pass — the number, not a verdict.

Keep the three checks separate from the assert bench (does it run?) and from the compiler (does it compile?): a file
can follow the contract and fail to compile, and that combination is exactly what points at the spec's missing pin.

## Pitfalls

- **A spec that omits the dependency list guarantees a compile failure.** Asking for `thiserror`/`ts-rs`/`tower` in the
  rules while `Cargo.toml` lacks them produced 10 unresolved-crate errors on otherwise-correct code. Put the exact
  dependency block in section 1 and treat "spec = code + Cargo.toml/package.json" as one unit.
- **A token cap sized for the answer will truncate multi-file output mid-character.** A 4,000-token cap cut an HTML
  file mid-rule and a Rust run mid-UTF-8 (the wrapper then failed with a `utf-8 codec` error that looks like a dead
  engine). Multi-file or HTML output needs ~9,000 with thinking off.
- **Mechanical rule checks only cover what is a pattern.** A scanner can prove "no `unwrap`/`any`/`print`/`unsafe`/
  `innerHTML`", and it must exempt test modules (`#[cfg(test)]` onward) or every generated test fails the code check.
  Design rules (naming, layering, whether a schema is sane) still need a human or a vision pass — do not present a
  green scan as a review.
- **A golden example does not stop version drift — the compiler does.** With `axum 0.7` pinned and a 0.7 golden
  example in the same file, a generated service still emitted `axum::Server::bind` (the 0.6 API), imported `tower`
  at file scope while it was only a dev-dependency (`E0432`), and held `std::sync::Mutex` across `.await` (`E0277`).
  Treat the spec as a prior, not a guarantee: the golden example must show the bootstrap *and* the test module
  (`tokio::net::TcpListener` + `axum::serve`, `tower::ServiceExt::oneshot` imported inside `#[cfg(test)]`), and
  even then route the output through `cargo check` before believing it.
- **The repair loop must run the profile you gate on.** Feeding `cargo check` errors back fixed the binary in one
  round (2 → 0 errors) while `cargo test` still failed with 13 errors — the tests use a different import surface, so
  `cargo check` was never evidence. Repair and gate on `cargo test --no-run` (or `cargo test`), and state the bound
  (≤2 rounds) before starting, or "AI fixes its own errors" quietly becomes an unbounded spend.
- **Exempt the bootstrap from the no-`expect` scan, or the scan becomes noise.** Bind/serve in `main()` legitimately
  needs `expect`; flagging it makes every generated service FAIL a rule the team actually accepts. Scan request
  handlers strictly, allow `main()` bootstrap, and keep the test-module exemption.
- **Split multi-file output on the marker line, not on fences.** A model asked for two files frequently answers with
  one outer fence and `// FILE: a.py` / `// FILE: b.py` markers inside it; splitting on the markers and then hunting a
  fence within each chunk yields an empty first file, which the test run reports as a syntax error and reads as a
  model failure. Parse line by line — a line matching `^\s*(//|#)\s*FILE:\s*(\S+)` opens a new file, every following
  line belongs to it — strip any leading/trailing fence line per file, and assert every expected path is non-empty
  before running the compiler or test suite. If the check cannot run because the parser produced nothing, report the
  result as unmeasured instead of scoring the model.
- **Generate at scale on the free arm with pacing.** Writing 10 language specs back-to-back on a free engine hit the
  org TPM wall after five files; ~45 s between calls completed the rest. Batch generation needs a sleep, a per-file
  skip-if-exists, and a section-count check per file, or the run reports "done" with half the files empty.
