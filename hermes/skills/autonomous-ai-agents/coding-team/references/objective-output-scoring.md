# Objective output scoring (never score on prose)

Fluency hides every regression. Before claiming a config, model or seat is "better", build a bench whose
score comes from executing something: unit asserts, a real browser, an error path. Prose reports pass every
style gate at any effort level and at any model tier, so they prove nothing about quality.

## 1. Code bench (covers code + spec-following)

- Ask for the code only, then run asserts over it: several normal cases per function, one edge case
  (empty input, invalid input must `raise`) and an error path.
- **State the exact return contract in the brief before scoring.** `lru_sim` returning only `get` results
  instead of a list aligned with `ops` (with `None` for puts) is a correct reading of an ambiguous brief and
  scored 8/9 — read that as a spec bug in the bench, not a model failure. Fix the brief, re-run every arm.
- Extract the fenced block tolerantly: `re.search(r"```(?:python)?\n(.*?)(?:```|$)", body, re.S)` — a reply
  cut by `max_tokens` has no closing fence, and a strict pattern then reports "no code block".
- Report `SCORE n/m = %` plus wall seconds; a score without a time lets a 7× slower arm look equal.

## 2. Agentic chain (covers "no harness" doubts)

Test the orchestration, not the model's autonomy: **write → run → verify values → error path**, each step
reported separately.

1. brief a script with a stated external input (env var path, CSV columns) — `CODE_TASK:` marker, see below;
2. run it with a known fixture and compare the parsed output to expected values;
3. run it again against a missing/broken input and require the documented exit code and error payload.

Three green steps is the honest claim ("our pipeline does multi-step work"); it is not a claim of
long-horizon autonomy, which stays with the vendor's own agent harness.

## 3. Harness marker: `CODE_TASK:`

A research wrapper that appends a report-format instruction to every prompt will override a code brief — the
model writes a Thai five-section report about `digest` instead of a function. Put `CODE_TASK:` as the first
line of any code brief and have the wrapper skip its report scaffolding when it sees that marker. Without the
marker the bench reads 0% and looks like a model failure.

## 4. Front-end loop (only path to a defensible UI claim)

1. Generate one self-contained HTML file (inline CSS/JS, no CDN) from a concrete component list: form with
   required input, 3-option select, add button, list/table with per-row delete, summary counters, clear-all
   with confirm, 375px-no-scroll requirement.
2. Write it to `out/<tag>.html` (never leave it only in a chat reply) and open it with the browser at
   `file:///...` — a screenshot plus DOM queries are the evidence, not the source text.
3. Run a JS check list and score `passed/total`:
   - buttons/links ≥3 with a handler, `type`, or `data-act`;
   - `form|input`, `table|ul|ol|[role=list]`, `select` present;
   - `documentElement.scrollWidth <= innerWidth + 1` at 1000px **and** at 375px;
   - every `img` has `alt`; `id` values unique; Thai text present in `body.innerText`;
   - interactive targets ≥28px;
   - contrast ratio ≥3:1 from computed colour/background.
4. Interaction test beats static checks: set the input value, dispatch `input`, click the add button, then
   count rows. **Count buttons after adding a row** — the row's delete button is what makes the count ≥3, and
   measuring before the add produces a false FAIL.
5. Keep the screenshot for human review; still report the machine score separately.

Pitfalls that cost runs:
- `max_tokens` too small truncates the file mid-CSS; the browser then renders the literal ` ```html ` fence as
  the page and the score collapses to ~50%. Use thinking-off + ~9,000 for HTML, and re-open the saved file to
  confirm it ends in `</html>` before scoring.
- The browser tool writes screenshots into its own filesystem view; copy the PNG through the same helper into
  the shared dir before attaching it, and verify the shell can see the file (a path that lists in one tool can
  be missing in the other).

## 5. Thai depth rubric

For each sample compute and report: Thai-character share of the body, CJK/other-script count (must be 0),
line count vs the brief's limit, and a scan for banned comparatives/guarantees (`ดีที่สุด`, `ดีกว่า`,
`การันตี`, `100%`).

- 90%+ Thai with the line cap met is a pass.
- Argumentative prompts drift to English jargon (measured 55% Thai on a counter-argument task) — flag it and add
  a "use the Thai term when one exists" clause to the brief; do not silently accept it.
- A comparative word that appears only because the prompt names the concept being argued still trips the gate:
  quote it or rephrase before delivery.

## 6. Trust the artifact, not the log line

- Rename or clear the output file before each call; a refused call returns in ~0.3 s and the harness will
  happily re-read the previous run's artifact as a fresh result.
- A bridge refusal (`ok:false`) or a missing `engine=` line is "not measured" — give it its own row and keep it
  out of the quality table.
- Rebuild any allowed-number whitelist from the digest that run actually read, and exempt section markers
  (`3.1`) and version triples (`2.1.145`) in both the gate and any neutraliser.

## 7. Reporting

Quote per-job cost and wall time next to the score, and say what the number does not prove. "9/9 on our bench
at $0.0005" is a claim about that bench; it is not a claim about SWE-bench or about work we have not run.
