# Personal habit / health answers (with ADHD-aware framing)

When Kamin asks about his own habit — sugar and sweet drinks, caffeine, sleep, screen time, "why do I
keep doing X" — the deliverable is not a research report: it is a short Thai answer plus a one-page plan
he can run, written to `/shared/out/<topic>_plan.md` with a matching CSV log template, both gated.

## Step 1 — Frame the evidence honestly (do this before any advice)

- **Association ≠ cause.** "Higher SSB intake ↔ more ADHD symptoms (OR 1.23, meta-analysis, n≈461k)" is a
  correlation in children/adolescents, not evidence that sugar causes ADHD. Say the direction of the
  relationship out loud; a controlled-human null (sugar/caffeine had no effect on effort or performance
  after sustained attention, double-blind n=61) belongs beside it.
- **Withdrawal ≠ baseline need.** The "brain fog when I stop sugar" is the withdrawal/adaptation window:
  intense cravings fade in ~3–6 days, focus/mood symptoms can run ~3–4 weeks. State plainly that no
  peer-reviewed human timeline study exists — the numbers come from small surveys and clinical anecdote.
- **Separate acute from chronic.** Acute glucose swings do measurable harm (cognitive impairment at
  ~15–18 mmol/L; glycaemic variability tracks worse cognition); chronic high intake carries a modest
  risk signal (HR 1.23 for cognitive disorders, low certainty; umbrella reviews link high sugar/SSB to
  worse executive function and attention). "Sugar helps me think" is short-term mood, not cognition.
- **Label low-certainty claims as such** and never promise improvement ("you will think better").
- **Medication boundary:** ADHD stimulants change appetite and craving timing. Tell him to track when the
  dose is on/off and consult his prescriber — never suggest adjusting a dose, and never present diet as a
  replacement for medication in moderate/severe ADHD.

## Step 2 — Answer the pushback without dismissing it

When he says "I can't because I have ADHD":
1. Agree that ADHD makes it harder and give the mechanism (reward/dopamine system, slower inhibition,
   impulsivity → fast-gratification foods; sweet drinks are low-satiety so the dose stays unseen).
2. Refuse the false trade-off: the fog is the rebound, not the fuel; the aim is *stable* glucose, not
   zero sugar.
3. Change the method, not the goal — external structure instead of willpower:
   - remove the cue (don't stock it; limit to one type at home),
   - pre-decide (what's in the house, what gets ordered, a glass of water first, a 10-minute delay),
   - WIP = 1: one change at a time, never cold turkey (gradual taper has milder withdrawal and better
     completion),
   - external reminders, body-doubling, structured meals every 3–4 h so hunger doesn't stack into craving,
   - HALT check (Hungry / Angry / Lonely / Tired) instead of "resist".
4. Protein-at-breakfast: say it is mechanistic (tyrosine → dopamine precursor); **no controlled trial has
   tested protein timing in ADHD** — recommend it as sensible, not as proven.

## Step 3 — The plan file (what actually goes in `/shared/out/`)

- Week 0: measure only — log drink type/qty/time, fog score 1–10 (morning/noon/evening), focus hours,
  sleep hours. No changes. Baseline drives the taper numbers.
- Weeks 1→4: −25% → −50% → 1 per day (choose the time he likes) → 2–3 per week as planned treats.
  Keep the same drinks while reducing strength rather than banning whole categories.
- Stop rules: severe headache/palpitations/marked mood drop for 3+ days → step back half a step or pause;
  fog persisting past 4 weeks on stable sugar → check iron/B12/thyroid/meds/sleep apnea with a doctor.
- Success criterion in numbers: fog not worse + sweet intake down ≥40% + focus hours same or better.
- Offer to retune the taper if he gives the real current intake (glasses/day and type).
- Hedge line: plan is not a substitute for medical advice.
- Deliver: ~6 Thai bullets + `MEDIA:` for both the plan `.md` and the log `.csv`. Gate the plan file with
  the scraped-number snippet from `team-research-pipeline.md`; the chat bullets quote numbers, so gate
  those too.

## Pitfalls

- Mixing English jargon into the Thai answer — this is the exact reply that produced "uhh can you write
  thai?", and the same jargon-heavy answer is then repeated in the Thai rewrite. Translate the mechanism:
  "สมองหลั่งโดพามีน", "ความอยากจัด", "อาการถอน", "อาการถอย".
- Telling him "just cut it out" or handing over cold turkey — he already knows; a plan that ignores ADHD
  gets rejected and is wrong on the evidence too (abrupt withdrawal is harder).
- Promising memory/focus gains, or quoting an observational HR as if it were a proven effect.
- Moralising (lazy, no discipline) — it is a reward-system and environment problem with a strategy fix.
- Forgetting the CSV log template: a plan without a daily 2-minute record can't tell improvement from a
  good week.
