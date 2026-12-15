# Roster, counts and the team image from one data structure

Requests like "how many agents do we have", "who is on the team", "write all team", "show me a picture of the
roles" are the same job: one authoritative seat list rendered twice (document + image). Build it so the two can
never disagree.

## Structure

- One `SEATS` list in `bin/team_chart.py`: `(number, seat, role, engine, status, tier)` with status in
  `active | retired | blocked | extra`.
- The script writes both `TEAM_INFO.md` (tables) **and** `out/team.html`. Every KPI is computed from the list —
  active/retired/blocked/extra counts, seat total — and the card count comes from `len(glob('agents/*.md'))`,
  never a hardcoded number. A hardcoded "19 cards" goes stale the first time a card is archived.
- `retired` / `blocked` / `extra` seats stay in the list only while they are still part of the answer; a seat the
  owner has permanently cut is deleted from the list, not left as a faded card.

## Render the image

1. `python3 bin/team_chart.py` → HTML on the shared mount.
2. Open it with the browser tools (`file:///shared/out/team.html?v=N` — bump `v` to defeat cache).
3. Size the viewport to the real page, or the last row and the footer are clipped:
   `cdp('Emulation.setDeviceMetricsOverride', width=1320, height=document.documentElement.scrollHeight + 18,
   deviceScaleFactor=2, mobile=False)` then `capture_screenshot()`.
4. Verify in the DOM before shipping: `document.querySelectorAll('.card').length` equals the expected seat count and
   `document.body.innerText` does not contain any seat that was just removed. A screenshot alone cannot prove absence.
5. Copy the PNG to `/shared/out/team_info.png` and attach it with `MEDIA:`; keep the HTML so the owner can open it.

The browser and the shell may not see the same `/shared`: a PNG written from the browser session can be missing from
`ls` in the shell and vice versa. Attach the path the gateway can serve; do not "fix" it by copying twice.

## Removing or retiring a seat

- Archive the card and any persona file (`git mv agents/NN_SEAT.md _archive/<date>/`), do not delete them.
- Add one line to every central doc that still lists the seat: `TEAM_ROSTER.md`, `TEAMS.md`, `TEAM_INVENTORY.md`,
  `personas/00_INDEX.md` — "removed permanently, do not reference as a seat".
- Leave the engine in `route.sh` / `handoff.sh` **blocklists**: those protect old ORDERs from resurrecting it, and a
  grep hit there is the guard, not an oversight.
- Re-count and re-state: the answer is "N seats in the register, M active", never just "N agents" — the owner will
  ask why the number moved.

## Claiming a seat is usable

A seat is only "active" when a real run proves it. Reviving a blocked research seat meant swapping the dead paid API
for keyless MCP providers and recording one measured run each (0.4 s / 8 sources, 0.9 s / 10 sources); the roster then
said 12 active instead of 11. State the evidence next to the seat, and update the image in the same pass — a document
that says active while the picture shows blocked is worse than no picture.

## Posting the roster to chat

Discord posts go out in chunks: build the answer as several short messages (seat list, sub-team, rules, removals,
measured evidence) instead of one long block — a single oversized `tool_call` payload comes back as a wrapper error
and nothing is sent. Verify each message id before claiming the roster was delivered.
