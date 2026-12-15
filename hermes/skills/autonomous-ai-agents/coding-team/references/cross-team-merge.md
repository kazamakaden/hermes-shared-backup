# Merging two workstreams through one coordinator

Use when two sub-teams produced partial results on the same goal ("team coding + team research work together, the
merge is deepseek pro's job") and the deliverable is one answer, not two reports.

## Procedure

1. **Both sides must exist as files first.** A merge of in-memory summaries loses the numbers; pass the produced
   artifacts (`--code out_coding.md --research out_research.md`) and label each side inside the digest with its own
   `=== side ===` header, or the coordinator cannot quote which team said what.
2. **Cap each side before merging** (~12k chars per side). One verbose side otherwise crowds the other out of the
   prompt and the merge silently becomes a summary of the longer input.
3. **Route the merge to the judgement seat, and force the lane.** A merge is arbitration, not formatting: write the
   skip file so free engines are excluded (`growth/quota/skip.txt` = `gemini`, `groq`) and the model file picks the
   reasoning tier. A free engine given two conflicting sides will agree with both.
4. **The brief must demand four things by name** — conflicts between the sides, which side is right and why, what is
   still missing, and a closing `NEXT:` list of three ordered actions. Without the explicit `NEXT:` line a merge
   returns a status report that reads fine and decides nothing.
5. **Retry once on a harness/engine error** before calling it failed. A merge run came back `BRIDGE-ERR` after 60 s and
   the identical call answered in 116 s on the retry with a 4.5k-char result; treating the first error as terminal
   throws away a working job.
6. **Log the engine that actually answered**, plus both input file names, so the merge is reproducible from the ledger.

## Output shape that proved useful

- Executive summary that states plainly when the two sides cover **different scopes** — "no conflict found" is a
  legitimate and useful verdict; inventing a conflict to look thorough is the failure mode.
- Findings list where every number is traceable to one of the two inputs; a merge must not introduce a third source.
- Gaps list, then `NEXT:` — three items, ordered, each one actionable by the team that owns it.

## Verification

- Numbers in the merged answer must appear in one of the two inputs (score it, do not eyeball it).
- `NEXT:` present with exactly three items.
- Both source paths appear in the log header, so a later session can re-run the merge without reconstructing it.
