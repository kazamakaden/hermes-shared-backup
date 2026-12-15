# Live-service game questions (banners, patch dates, meta, future releases)

Depth notes for "what's live now / when does X drop / what's the meta" questions about
gacha and live-service games. The user asking is usually a player who wants a short,
dated answer — not a report.

## Scope first: status question vs forecast question

- **Status** ("what's in the gacha right now", "is X still running") → 3–5 fetches max,
then answer. A status question does not need a sweep; an unfinished sweep reads as
being ignored, and users interrupt with "stop" while you are still collecting.
- **Forecast** ("when will the next chapter/season land", "analyse the timing") → this is
the one case that earns the duration-series work below.
- Slang/abbreviations in the question (Thai "ตู้เขียว" = "the green banner", "downtime",
"reroll tier") are often unverifiable and not worth chasing. Do not burn calls on the
term: answer the superset (every banner/pool currently open, clearly labelled) and add
one line offering to narrow it. Verified content beats a verified translation.

## "Which unit is worth it / refunds most / should I pull" questions

One garbled question ("which chartered will refund high most") usually hides three different answerable ones.
Name the reading you took in one line, answer it, and close with a single line offering the other reading —
that beats a clarify round-trip in a chat thread, and beats silently answering the wrong one.
1. **Free / limited selector pick** — which of the offered units to claim. Ranking comes from a *dated*
   community tier list; the claim window (server time) and the bundled freebies decide urgency.
2. **Banner pull** — is this banner worth jades. Says nothing about the selector; a unit can be the best
   selector pick and still not be worth pulling.
3. **Dupe / max-copy conversion ("refund")** — what a duplicate pays back once a unit is at max eidolon.
   These numbers live in the gacha-system guide page (dupe → premium currency → pulls), never in a tier list;
   quote the conversion and show it is small next to the unit's own value, which is the actual advice.
Gacha vocabulary drifts between "rerun", "refund", "revenue" for a non-native speaker — if the answer needs a
sales/revenue figure rather than a per-player return, say so and ask, instead of substituting one for the other.
Tier-list claims need the patch number *and* the list's date beside them (community lists are re-scored every
phase); a unit's tier from two lists in the same patch is agreement, not two independent sources.

## Community sentiment ("go read what they think")

- A Reddit thread URL extracted directly returns the post body plus **vote and comment counts and the top
  comments as quoted text** — that is the citable form of "what the community thinks": give the counts and
  paraphrase two or three camps (new players, veterans, meta-chasers) instead of one anecdote.
- When one thread in the batch is refused or blocked, take a *different* thread on the same topic; the batch
  usually contains several, and retrying the same URL spends a call to learn nothing.
- Separate the sentiment from the facts in the answer: tier position is a fact with a source, "most of the
  sub is excited / veterans are annoyed" is sentiment with a thread and its counts.

## Source hierarchy for game state

1. **Publisher notices** — for Steam games the news feed is the canonical patch record:
   `https://store.steampowered.com/news/app/<appid>` lists events with "Live now" /
   "Ends in N days" labels, which is the cheapest way to confirm what is live.
   Individual notice bodies are frequently images, so read the index list plus any
   wiki/aggregator that quotes the notice; do not conclude "no data" from an empty extract.
2. **In-game rates menus** ("Probabilities", "Detailed Rates") are the authority the
   publisher is legally bound to in KR/JP — say so rather than inventing a rate.
3. **Curated wikis** (wiki.gg, Fandom successors) for entity data: rarity, release date,
   season tag, duration tables. Infoboxes are reliable; stub pages are not — a page
   showing `HP 0` or a placeholder icon is a skeleton, so cross-check rarity elsewhere.
4. **Machine-generated trackers/archives** for bulk listings (banner history, patch
   timelines). Good for lists and dates, weak on type labels and rarity.
5. **Marketing/homepage sites** carry lore, characters and store links only — never
   banner or patch data. Check before treating one as a source: no occurrences of
   "extraction", "banner", "patch notes" in the page means it cannot answer the question.

## Content farms: the main accuracy trap

SEO articles ranking for "<game> tier list / meta / best team" regularly invent unit
names, mix up rarities, or paste last season's roster. Use them only for leads, then
confirm every name and rarity against the wiki or the publisher notice. When a name
appears in a farm article but not in the wiki index, it does not exist.
Signal that a source is a farm: no dates, no patch version, generic screenshots, and
units listed that the wiki's own category pages do not contain.

## Time discipline

- Korean live-service games publish in **KST (UTC+9)**; Thailand is **ICT (UTC+7)**, so
  subtract 2h. State which clock a deadline uses, and give the user's local time.
- End-of-banner times are usually 10:00 KST, not midnight — the "last day" is partly gone.
- Quote dates from the source, not from memory: patch calendars shift (delays for voice
  acting, hotfixes, anniversary events) and an old date repeated confidently is the
  most common wrong answer in this domain.

## Forecast method ("when will the next season/chapter come")

1. Collect the historical **start dates** of each prior cycle from the wiki's season/
   chapter list (they usually carry a duration column).
2. Compute the gap in days per cycle, then three estimates in code, never mentally:
   mean of all, mean of the last 3–4, and a linear regression on the last 4.
3. Convert each candidate gap into a date from the current cycle's start; present a
   **range** (e.g. 240–290 days) plus a central date, and label it clearly as an
   estimate, not an announcement.
4. Add the qualitative modifiers explicitly: a history of delays in the previous cycle,
   a bigger-than-usual chapter, pending voice work, an unstreamed roadmap.
5. Say what would replace the estimate with a fact: the next roadmap livestream, the
   publisher's PV/teaser (typically 1–2 weeks before launch), or the notice feed.

Report the arithmetic so it can be checked ("+260 days from 17 Sep ="), because the
user's follow-up is usually "why that date".

## Answer shape for this user (Thai-speaking player)

- Lead with the conclusion in one line, then 4–6 bullets; no essay, no restating the question.
- Every date carries its clock and the banner/event it belongs to; every estimate is
  labelled "ประมาณการ" (estimate) and separated from confirmed facts.
- Note the freebies/compensation notices (Lunacy, apology mail, expiry dates) when a patch
  is fresh — players act on those deadlines.
- Offer one concrete next step (shard order, team fit, reminder) instead of a generic
  "let me know if you need more".
