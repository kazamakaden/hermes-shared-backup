# Audience, taste and marketing evidence — source map

Use for "do people still pay for X", "what's trending", "how do we market to generation Y" questions.
Every source below is a survey or a platform count; none of them is behavior unless it is a purchase or a
view figure. Keep the two apart in the answer.

## Match the claim to the instrument

| Question | Instrument that answers it | What it cannot tell you |
|---|---|---|
| Is there money in it? | market-size estimate (Omdia, Media Partners Asia), filings, app revenue splits | whether a newcomer can earn any of it |
| Do users actually pay? | payer share **among users of that app**, average weekly spend, paywall/episodic share | population-level willingness to pay |
| What do they watch? | dated view/subscriber totals, platform top-title lists, trend trackers | why they watched; lists are selection-biased and often label-filtered ("AI-labelled titles only") |
| What makes them buy? | stated-preference survey with n and polled base | real purchase; stated intent runs far above conversion |
| How do they feel about AI-made content? | attitude survey (unfollow/block rates, trust shares) + comment-corpus studies | whether the reaction holds for a specific brand |

## Bases that change the answer

- "Teens 13–17" vs "Gen Z adults" vs "US adults" vs "Gen Z in one market" are four different numbers.
  Quote the polled group inside the sentence.
- Payer share is conditional: "69% of microdrama app users pay" is not "69% of people pay".
- Platform-published hit lists over-represent the labels the platform wants to show (e.g. AI-labelled titles).
- A stated-preference ranking ("positive comments 34% would make me try") is not the same instrument as a
  conversion list ("detailed reviews lead 35% of purchases"); report them as two findings, never merged.

## Durable patterns worth checking against new data

- Proof beats production value: reviews/comments outrank creators, and creators outrank brand posts.
- Small creators beat celebrities on trust in most 2026 consumer surveys; treat as a lead, re-verify.
- "AI slop" backlash is measurable and uneven by generation (unfollow/block rates fall steadily from
  Gen Z to boomers) — the youngest group punishes hardest while also being the most fluent user.
- Backlash targets *pretending*: objecting to AI people/voices scores much higher than objecting to AI used
  for brainstorming — so "AI-assisted, human-delivered" is a different claim than "AI-generated".
- Supply flood is not demand: a category can publish hundreds of titles a day and still convert well under
  1% to a hit; report both numbers.

## Delivery shape that worked

One file in `/shared/out/<topic>.md` with sections (headline numbers → mechanism → what to do → sources),
then a ~6-bullet Thai chat summary quoting only numbers from the file, `MEDIA:` attached, closing with the
Agent Ka card line. The file is gated with the scraped-number snippet in `team-research-pipeline.md`.
