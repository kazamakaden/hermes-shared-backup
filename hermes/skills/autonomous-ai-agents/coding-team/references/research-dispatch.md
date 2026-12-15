# Dispatching research work

## Default entry point

`bin/deep_team.py --q "<question>"` runs the whole research seat in one command:

1. **Searcher** — `parallel_mcp` + `exa_mcp` merged, deduped by URL. No key, no cost, ~0 tokens
   (it is a search API, not a model). Measured 0.4–1.7 s for 8–18 sources and 20–50 KB of text.
2. **Writer** — the routed writer engine (see `engine-failover` for which engine fits the payload size).
3. **Critic** — `gate_text` → `sanitize` → number gate against the fetched sources → `deliver.sh`.

A research seat that sits waiting for a digest is doing half the job. Fetch first, then write, and use the
fetched sources as the number whitelist the gate checks against.

## Verify a searcher before trusting it

Run each provider on one English and one Thai question and print `seconds / source count / chars / verdict`.
Count only URLs that came back with a title and an excerpt — a provider can return a URL list with no body
and still look healthy in a row count. A pass is ≥3 sources and >500 chars per query.

## A fixed output format in a shared runner overrides the brief

A runner that appends its own instruction to every call wins over the caller's brief, because the appended
text is last. Appending "write a research report from the digest" made the model answer a *code* brief with a
five-section report and no code block at all — the run looked like a failed extraction rather than a format
collision.

- Give the runner a marker (`CODE_TASK:`) that suppresses the format block, and put the marker in the brief
  the caller writes.
- Keep the number whitelist rebuilt from the digest *that run* actually read. A whitelist carried over from a
  previous job flags legitimate figures and sends you editing a correct report.

## Reporting to chat

Post in chunks under ~1,000 characters. The Discord connector refuses an over-long body with a misleading
`requires a 'name'` error and nothing lands, so a single long report silently disappears. Send the seat list,
the sub-team, the rules and the evidence as separate messages.

## How to state a team-vs-model comparison without misleading

When Kamin asks "are we better than <model>?", the honest framing is three rows, not one:

1. **Per-job cost** — team and "that model alone" burn the *same* tokens on the same digest, so the price is
   identical: the pipeline adds a keyless searcher and code gates, both 0 tokens, not cheaper inference.
   Never write "our team is cheaper than <the model we run on>"; compare against a *different* vendor.
2. **Capability ceiling** — the team's reasoning is exactly its writer engine's reasoning. Say that plainly,
   and when quoting a rival's benchmark numbers name the benchmark (and that the tests differ), never blend
   two vendor scales into one score.
3. **What the team adds** — search grounding (sources the gate can check against), number/glyph gates that
   blocked fabrications a bare call shipped, failover so a dead engine does not stop the job, and a daily cap
   so spend is predictable. Those are reliability gains; do not dress them up as intelligence gains.

A capability comparison is only complete when both arms ran the same brief; otherwise label the other side
"not measured — no credential" instead of implying a result.
