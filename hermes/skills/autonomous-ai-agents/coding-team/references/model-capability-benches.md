# Capability benches: prove code, front-end, vision and Thai with machine-checkable answers

Engine behaviour that decides these benches (reasoning-effort levels, output caps vs thinking budget, the
8k-token Groq ceiling, quota fallthrough) and the token levers in cost order: `references/engine-operating-limits.md`.

A prose deliverable passes every style gate at any model, effort or tier, so it proves nothing. Before
claiming a capability (or promoting an engine/tier for it), run a bench where the answer is checkable by
code, and report score + wall time + tokens + dollars per run.

## Compiled-language bench (Rust, and any `cargo`/`tsc` stack)

Reading Rust is worthless as evidence — the borrow checker and imports decide. Run the compiler.

- `apt-get install -y rustc cargo` gives rustc/cargo 1.85.1; `cargo check` on an axum 0.7 + tokio + serde
  project is ~56 s cold, seconds after.
- **Build in `/root/<crate>`, never `/tmp`** — `/tmp` is noexec here, so every build script dies with
  `could not execute process … build-script-build (os error 13)`.
- Order of evidence: `cargo check` → `cargo clippy -- -D warnings` → `cargo test` → actually start the binary and
  curl the endpoints. A generated axum service passed all three and then answered `[]`, `{id:1,…}`, `404`
  correctly via curl; that is what "works" means.
- **`cargo check` passing is not the gate — `cargo test --no-run` is.** A generated axum service compiled cleanly as a
  binary and then failed with 13 errors in the test profile (different imports: `tower` is a dev-dependency and may
  only be imported inside `#[cfg(test)]`; `http_body_util` is needed to read a body). Score the profile you will ship.
- **Know the three error codes that mean "old API / wrong mutex / misplaced dep", because they are the recurring ones:**
  `E0433`/`E0432` unresolved crate (`axum::Server` is 0.6 — 0.7 uses `tokio::net::TcpListener` + `axum::serve`;
  `use tower` outside the test module), `E0277` `MutexGuard` cannot be sent between threads (use `tokio::sync::Mutex`
  and never hold a guard across `.await`), `E0599`/`E0433` missing test-only crate. Report them by code in the bench
  output; "doesn't compile" alone sends the next session hunting the wrong file.
- Node side: `npm run build` and `tsc --noEmit` are the gate for TS. Generated UI is only "done" after build +
  the browser checks in the front-end section above.

## Spec-driven codegen (giving the model the house rules as a file)

Two-layer manual — owner's `spec/HOUSE_RULES.md` plus one 7-section `spec/<LANG>_STACK.md` per language, wired
through a single loader, the 10-language generation run and the rule scanner: `references/spec-first-codegen.md`.

Attaching a project-standard markdown (`spec/RUST_TS_STACK.md`) to the brief changes output measurably: the
same task went from 107 lines / 0 tests / 0 doc comments to 235 lines / **4 passing `#[tokio::test]`** /
8 doc comments / a `thiserror` error type, for ~$0.0013 and 6 s.

- The spec must list the **dependencies it assumes**. Naming `thiserror`, `anyhow`, `ts-rs`, `tower` in the
  conventions without pinning them in `Cargo.toml` produced 10 × `E0433` and read as "the model writes broken
  code" — add the crates in the same change.
- Pin versions in the spec (`axum 0.7`, `sqlx 0.8`, `ts-rs 10`) and ban `.unwrap()`/`.expect()` on request
  paths, mandate one `IntoResponse` error enum, an API status-code contract, and ≥3 tests. Those four rules moved
  the numbers; prose style guidance did not.
- Generate with a cap ≥9,000 tokens and thinking off for whole-file output, or the file is cut mid-rule.

## Rules that apply to every bench

- Fix the output contract inside the brief (function names, argument order, return shape, exit codes). An
  ambiguous shape scores a correct implementation as a failure: a list "aligned with ops" made a working LRU
  simulator read `9/9` only after the brief stated *put returns None*, and the earlier `8/9` was read as a model bug.
- Keep the bench script and the assertions in the repo (`bin/*_bench.py`) so the same run is repeatable next month.
- Print `engine=`, wall seconds, output chars and the score on one line. A row without `engine=` is not a result.
- Announce the wall time **before** a long run. A pro@max coding bench took 414 s and the user's reply was
  "why it so long? did you no understand" — the work was right, the silence was the problem. Quote the
  expected minutes, cap the arm (`--max-rounds`, small input, thinking off), and prefer several 20–50 s runs
  over one 400 s run. Never leave a long bench as the only thing the turn produces.
- One FAIL that comes from your own check is fixed in the check, then re-scored — never reported as a model failure.
- Convert chars to tokens for the cost line: `chars/3.5` for Latin-heavy input, `chars/2.5` for Thai output.

## Code bench (assert harness)

- Ask for 2–4 small pure functions plus one error path, code-only in a single block, then import the block and
  run assertions in a subprocess. Include an invalid-input case: `raise ValueError` on `roman_to_int("IIII")`
  is the cheapest signal that the implementation validates instead of pattern-matching.
- Extract with a fence regex that tolerates an **unterminated** fence (````(?:python)?\n(.*?)(?:```|$)`): a
  truncated generation otherwise yields "no code block" and reads as a model failure when it was a token cap.
- Multi-step agentic shape worth benching: the model writes a script that reads a file named by env, aggregates,
  prints JSON, and exits non-zero with `{"error": …}` on a missing file. Score three things separately — runs
  clean (rc=0), values match, error path returns rc=1 + JSON. That is the cheapest honest proxy for "can it do
  dependent steps", since the harness itself is one call.

## Front-end bench (real browser, not code reading)

Kamin's stated priority for build work is **"system done first, beautiful later"**: compliance, compile and
interaction correctness outrank visual polish, and he will postpone the aesthetic pass deliberately. Bench and
report in that order — structure and interaction checks first, then layout/contrast — and do not spend a turn on
styling while the system is still failing its own contract.

Generate one self-contained HTML file (no CDN), then open it with the browser tool and score 8–10 checks:
`form present`, `list/table present`, `select present`, `no horizontal overflow at 1280 and 375`, `ids unique`,
`images have alt`, `Thai text renders`, `interactive targets ≥28px`, `contrast ≥3:1` (compute from computed styles).

- **Run interaction checks before structural counts.** Clicking "add" is what creates the per-row delete buttons;
  a `buttons ≥3` check run before the click reports a false FAIL on a working page.
- Interaction probe: set input value + dispatch `input`, click the submit button, then assert row count grew and the
  summary counter moved. A page that only *contains* markup is not a tested page.
- Single-file HTML needs a big cap: at ~4,000 tokens with thinking on the stylesheet is cut mid-rule and the browser
  renders the literal fence as the page (score ≈ 0). ~9,000 with thinking off produced a complete page in 8 s.
- Keep the screenshot as evidence and attach it; the score alone does not show layout damage.

## Vision bench (deterministic image, closed questions)

- Generate the image yourself with a tiny pure-python PNG writer (zlib + struct, no PIL): solid rectangles in
  known colours, one circle, one light strip, dark background. Ten lines of code beats hunting for a font.
- Put the file where the **runner** reads it (the host path the engine wrapper opens), not merely where the browser
  tool wrote it — a browser container's `/shared` is not always the same directory the model call reads, and the
  symptom is the model politely answering "I cannot see an image".
- Verify the bytes are a real image before blaming the model: an HTTP 400/403 saved as `.png` is HTML, and the API
  answers `You have uploaded an unsupported image`.
- Ask 4 closed questions (count and colour order, shape position, strip colour, background colour) and score exact
  matches. A vision path that passes 4/4 in ~4 s at ~$0.0002/image is usable for screenshot QA of generated pages.
- Multimodal payload is OpenAI-shaped: `content: [{type:"text"}, {type:"image_url", image_url:{url:"data:image/png;base64,…"}}]`;
  drive the image path from a file the runner reads so text-only jobs are unaffected.

## Thai-language bench

- Objective checks only: Thai character ratio ≥90%, no banned comparatives (ดีกว่า/คุ้มค่า/การันตี/100%), line-count
  within the asked range, no foreign-script glyphs. Argumentative prompts drift to 50–60% Thai with English jargon
  (latency, token cost) — flag that as a style miss, not a failure, and add the term to the sanitiser if it recurs.
- Nuance, tone and persuasion are not machine-checkable; say so instead of scoring them. Structure + rules pass is
  the deliverable of this bench.
