# Search-first research pipeline (searcher → writer → critic)

**The rule: a research seat searches for itself.** Handing a research job a digest someone else prepared is not a
research run — it is proof-reading, and it is the failure Kamin rejects outright ("searching and researching is the
same thing; I did not hire them to sit and wait for work"). Every research order starts with a live search.

## Pipeline

```
python3 bin/deep_team.py --q "<question>" [--provider both|exa_mcp|parallel_mcp] [--slug <name>]
```

1. **SEARCHER** — keyless MCP, both by default, merged and URL-deduped:
   `mcp.exa.ai/mcp` → `web_search_exa` (0.4–0.8 s, 6–9 sources) and `mcp.parallel.ai/mcp` → `web_search`
   (0.8–1.3 s, 10 sources). Both answer Thai queries directly; no key, no quota to track. Merge both — one provider
   alone misses sources the other ranks.
2. **WRITER** — `research.py` on the host with the merged digest and a 5-section Thai brief. Engine comes from the
   role chain (`bin/role_route.py --role writer --digest <file>`): gemini → groq → deepseek, where the digest-size gate
   drops groq when the payload exceeds its TPM wall.
3. **CRITIC** — `gate_text.py` (junk/foreign glyphs/repetition) → `sanitize.py` (strip foreign script, neutralise
   comparative claims) → `critic_run.py --nums-file <digest numbers>` → `deliver.sh` (the only path that sends, and it
   writes the trace itself).

Outputs land in `research/<slug>.report.md` plus `<slug>.nums.txt` (the whitelist built from that run's digest).

## Measured cost (quote per job, not per million)

| Run | Searcher | Writer | End-to-end |
|---|---|---|---|
| both MCP | 1.3–1.7 s · 18–26 sources · 41–50 KB digest | deepseek-flash 25–51 s · 8–15 KB Thai report | ~30–80 s |

The job consumes ≈18.6k tokens (≈14.4k in / ≈4.2k out) ≈ **$0.0047** on deepseek-flash (~$0.0026 with a cache hit on
the digest) against ≈**$0.28** for the same tokens on a frontier model — that ~60× gap, not a benchmark score, is the
argument for this stack.

## Pitfalls

- **Rebuild the number whitelist from the digest the run actually read.** A whitelist carried over from the previous
  job flags correct figures and sends you editing a correct report.
- **Never neutralise fabricated figures in place.** Replacing numbers with placeholders turns section headings
  (`3.1`, `4.2`) and mid-sentence clauses into soup; the artifact then passes the number gate while being unreadable.
  Regenerate once with a stricter brief — "copy every figure verbatim, no arithmetic, no rounding, write ไม่พบข้อมูล
  when the source is silent" — and only then, if it still fails, mark the run NEEDS REVIEW instead of delivering.
- **The fabrication vector is conversion, not invention.** Given sources that spell figures as words ("a hundred and
  fifty seats", "thirty dollars") a writer silently digitises them and computes totals the source never states
  (`$18,000/year` derived from a dead-seat remark). Forbid arithmetic in the brief and keep the whitelist as written.
- **Strip foreign glyphs in the sanitiser, before either gate runs.** Search sources leak a stray CJK/Cyrillic glyph
  into Thai text; a length-tolerant gate passes it and the strict per-character gate then rejects the same artifact,
  so the report flip-flops FAIL→PASS depending on which gate ran first.
- **Read the verdict out of the run, not out of intent.** A finished run is `engine=`, `urls=`, `critic=PASS` printed
  by the pipeline; "the pipeline is wired to gate" is not evidence that this job was gated.

## Reporting to Kamin

Lead with the three measured lines (search s/sources, write s/chars, critic verdict) and the per-job cost; state the
fabrication risk plainly when it fired, and say which arm won rather than calling the stack "better" — a pro writer
measured 2.97× the wall time for 43% less text at identical gate results, so "pro" is not the upgrade it sounds like.

Send a long report as 2–4 messages of roughly 600–900 characters each. A single oversized message to the chat tool
fails with a misleading `requires a 'name'` error that has nothing to do with the arguments — split the text and resend
instead of debugging the payload shape. Keep multi-part posts in reading order (seat list → sub-team → rules → evidence)
so a partial delivery still reads correctly.
