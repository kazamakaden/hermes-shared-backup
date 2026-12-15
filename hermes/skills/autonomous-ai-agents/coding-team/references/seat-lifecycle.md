# Retiring a seat or purging a persona

When the owner says a seat or persona is gone "for good", a doc edit is not enough: the registry lives in
five places, and two of them are generators that will resurrect the seat on the next run.

## Order of operations

1. **Registry of record — `TEAM_ROSTER.md`.** Strike the row (`~~NN~~`, RETIRED + date, and which seat absorbed
the work), then recompute **every** count line in the same pass: total seats, the `TEAM CODING x + TEAM RESEARCH y`
breakdown, and the `WHO IS WHO …` MAIN PROMPT block that gets copied into each turn. A struck row under stale
counts re-teaches the seat to the next session.
2. **Persona index — `personas/00_INDEX.md`.** Remove the row, then delete `personas/<NN>_*.md` and any companion
notes file for that persona.
3. **Agent card — `agents/<NN>_*.md`.** Delete it.
4. **Generators own a second copy of the roster.** `gen_agents.py` (tuples) and `bin/team_chart.py` (SEATS list)
both hardcode seats. Patch both, or the next regeneration brings the seat back and silently undoes steps 1–3.
5. **Generated artifacts — `TEAM_INFO.md`, `out/team.html`.** Never hand-edit: run `bin/team_chart.py` and confirm
`grep -c '<seat>'` returns 0 or only the retirement note.
6. **Always-loaded instructions — `AGENTS.md`.** Update the header count line and add the supersede note. This file
is protected: ask once, plainly, and never retry the write through another path after a refusal.
7. **Router text.** Any `echo` or comment naming the seat should describe the *work* instead (`research+searcher`),
so logs stop teaching a seat that no longer exists.
8. **Re-home the work in the note.** Say which seat or pipeline step now does the job (e.g. source-finding became a
step of the researcher: keyless MCPs → writer → critic). Without that line a later session rebuilds the seat.
9. **Verify with one grep** across registry, index, cards and chart: nothing may remain except the dated retirement
   note. Then re-read the count arithmetic — enumerated seat list and headline number must agree.
10. **The agent's own memory holds a roster line.** Memory is injected every turn, so a stale "N seats + 1 extra"
   entry contradicts the registry a second later and re-teaches the purged seat to the next session. Patch that entry
   in the same pass as step 1 — the char budget usually needs one stale entry folded away to make room.

## Pitfalls

- **Deleting files without patching the generators is the classic half-retire.** The chart is regenerated far more
often than a persona is deleted, so the seat reappears within a day and the registry disagrees with itself.
- **Counts drift on the same edit.** Recount from the enumerated list rather than adjusting a previous total, and
put the arithmetic where a reader can check it (`coding 9 + research 2 = 11`).
- **Keep exactly one mention per retired seat** — the dated note — and make it say what replaced it. Zero mentions
and a future session re-proposes the seat; many mentions and it looks alive.
- **A generator can refuse long after it was written.** An agent-card generator read its roster from a `/tmp` spec
  file, so regenerating after a purge raised `FileNotFoundError` and left every card stale. Patch the affected card
  by hand, leave the unaffected ones untouched, and state in the report that the generator did not run — a
  half-regenerated roster is harder to audit than a hand-patched one.
- **Git is the archive.** Do not keep a shadow copy of a deleted persona; a revival is `git checkout HEAD -- <path>`.
- **A retirement is not a routing change.** The `kind:` that used to feed the seat usually still has to work; keep
the code path and describe it under the surviving seat instead of deleting the branch.
- **Seat numbers are not contiguous once seats are purged.** Recompute the headline from the surviving rows every time
  instead of patching the old total: two retirements in two days left a "13 seats" line beside an enumerated list of
  11, and the mismatch was only caught by counting the rows out loud.
