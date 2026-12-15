# Generating team docs and org diagrams

Use when he asks "how many agents do we have / what are their roles / show me with an image".

## One data structure, all outputs

Keep a single `SEATS` list in the generator (`bin/team_chart.py`): `(number, seat, role, engine, status, tier)`.
The script writes `TEAM_INFO.md` (table), `out/team.html` (dark grid page) and the PNG. Never maintain the markdown
and the picture by hand — the second edit always lands in one and not the other.

## Publish the count as a breakdown, never as one number

A single "we have N agents" is always wrong here, because four different things are counted. Print all of them:

- **seats** in the roster (13) — and split them: active / retired / blocked (11 / 1 / 1)
- **non-team persona** that has a card but is not a seat (the dog-story writer) — 1
- **agent cards** on disk (`agents/*.md`, 19 — includes engine cards and the two head-seat cards)
- the sub-team split (CODING + RESEARCH, PLANNER shared)

Compute every count in code from the list; a hand-counted total in the prose is the number that goes stale.

## Rendering the image

1. Generate HTML (inline CSS, no external fonts required beyond a Google Fonts import that degrades gracefully).
2. Capture **full height**: the default viewport clips a tall page. Override the device metrics
   (`Emulation.setDeviceMetricsOverride` with width ≈1320, height ≈ page height, `deviceScaleFactor: 2`) before the
   screenshot, then confirm the reported page height equals the viewport or the bottom row is missing.
3. Copy the PNG into the shared mount (`out/team_info.png`) immediately — the browser harness screenshot path is
   per-run and is gone on the next call, so a `cp` that runs later fails with "no such file".
4. Check the file size is non-trivial (hundreds of KB); a 0-byte or tiny PNG means the capture ran before layout.

## Roster drift

The hand-written roster (`TEAM_ROSTER.md`) rots: engine names change, seats retire, and its table then contradicts the
running system. Do not chase it row by row — generate `TEAM_INFO.md` as the source of truth and prepend a dated banner
to the roster that points at it and states the current chain and tier split. One pointer beats twenty stale rows.

## Verify before sending

- Counts: recompute from the list and print them in the message (seats / retired / blocked / non-team / cards).
- Image: PNG exists, non-zero, correct pixel size; attach it as `MEDIA:/shared/out/<name>.png`.
- Content: every seat row shows engine and tier, so the picture answers "what are they on right now" and not only
  "what do they do".
- Never hardcode a count in the generator. The card total printed in the KPI row and in `TEAM_INFO.md` must be
  `len(list(agents_dir.glob("*.md")))`; a literal "19" kept rendering after a card was archived and put the picture
  and the folder in disagreement.

## Removing or reviving a seat

"Remove X, I won't use it any more" and "count X as an agent" are both roster edits, and both go through the same
sequence — eyeballing the output afterwards is not the check:

1. **Archive, never delete.** `git mv agents/<n>_<SEAT>.md _archive/<date>/` keeps the card recoverable and the diff
   honest; an interpreter one-liner that unlinks the file is refused by the yolo guard anyway (`interp-delete-protected`),
   and `git mv` is the verb that works.
2. **Drop the entry from the single `SEATS` list**, then regenerate all three outputs in one command — editing the
   markdown by hand is how the picture keeps a seat the doc removed.
3. **Re-derive the count**, don't adjust it: after the removal above the honest line is "13 seats in the registry
   (12 active, 1 retired) · 0 non-team personas · 18 cards". State which of those numbers answers his question, because
   "how many agents" can mean any of them and the four numbers must not drift into one.
4. **Reviving is also a count change.** A seat parked as `blocked` because the vendor's key cannot serve it can often
   run on a keyless provider (`exa_mcp` 0.4 s / 6 sources, `parallel_mcp` 0.9 s / 10 sources) — probe it, flip the
   status to active, and announce the new active count rather than leaving "blocked" in the table.
5. **Verify in the DOM before capturing.** `document.querySelectorAll('.card').length` must equal the seat count and
   `document.body.innerText` must not contain the removed name; three numbers from the KPI row as a list catch a stale
   page in the same call. Then capture at a fixed viewport (`width 1320`, height covering the footer so the gate line is
   not clipped, `deviceScaleFactor: 2`) with `document.body.style.overflow='hidden'` to keep a scrollbar out of the shot.

## The picture and the shell do not share a filesystem

The browser harness writes its screenshot into its own tree: a shell-side `ls` of the copied PNG can answer "no such
file" while the file is present and the chat attachment (served by the gateway) works. Do not re-capture or debug the
browser on that evidence — copy the shot to the shared mount inside the browser call that produced it, then confirm
from whichever side will serve `MEDIA:` and report the byte size.
