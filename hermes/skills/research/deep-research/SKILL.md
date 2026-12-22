---
name: deep-research
description: "Cited multi-source research with confidence levels."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [research, citations, synthesis, web, sources, verification, report]
---

# Deep Research

Answer a question by reading widely, then say only what the sources support —
with links good enough that a reader can check you.

## When to Use

- Comparative or state-of-the-art questions ("what's the best X for Y in 2026").
- Anything where being wrong is expensive: pricing, law, health, vendors, APIs.
- A report, brief, or recommendation that needs evidence, not vibes.

Live-service game questions ("what's in the gacha", "when does the next chapter drop",
"what's the meta", "which unit is worth it / gives the most back") split two ways: a **status**
question is a lookup (3–5 fetches, then answer), a **forecast** question earns the duration-series
work. "Worth it / refund / rerun" questions are a third shape — a selector pick, a banner pull and
a dupe conversion are three different answers, and the community-sentiment read is part of the
answer. See `references/live-service-games.md` for the banner/patch source hierarchy, that
three-way split, how to cite community threads, the KST→ICT time conversion, the content-farm
trap, and the season-cadence forecast method.

Short factual lookups do not need this skill; one search and one extract.

## Workflow

### 1. Scope into sub-questions (5 minutes, saves an hour)

Restate the question in one sentence, then split it into 3–6 answerable
sub-questions. Note the constraints that decide the answer: date range,
 geography, budget, technical environment, definition of "best".

If the user's question is ambiguous in a way that changes the answer, ask once
— then proceed with the stated assumption.

### 2. Search in parallel, broadly first

- Run independent queries together; vary phrasing, not just keywords.
- Mix source types: official docs/changelogs, regulator or standards bodies,
  primary data, reputable press, practitioner write-ups.
- Include a negative query ("X problems", "X alternatives") to surface
  counter-evidence early.
- Use `site:`, `filetype:pdf`, and exact-phrase operators where the backend
  supports them.

### 3. Extract, don't skim

Fetch the page with `web_extract` and keep the passage that answers the
sub-question plus its publication date. For JS-heavy or blocked pages, escalate:
`browser_exec`, then the `blocked-page-recovery` skill.

**Save every fetched page to disk before analysing it.** Write the extracted text
to `<workdir>/pages/<slug>.md` as each batch returns, then read and grep from
there. A long research run can run out of turns or time out mid-sweep; disk
copies are what let you still synthesise and cite from real text instead of
abandoning the work or reciting from model memory.

**Pass 2–3 URLs per `web_extract` call, not the maximum.** A shared/keyless
backend rate-limits (HTTP 429) partway through a batch of five, so half the
batch comes back empty and you burn a round-trip re-fetching. Small batches plus
retry-on-429 finish faster than one big call.

**When `web_extract` is rate-limited, 404s a live URL, or returns a truncated
page, fall back to plain HTTP + local tag-stripping** rather than giving up on
the source:

```bash
python scripts/fetch_text.py <url> [<url> ...] --outdir /workspace/<task>/pages   # writes <slug>.txt, prints size
```

Pass `--outdir` explicitly: the script defaults to `pages_txt` relative to the
current directory, and running it from the skill directory dies with
`OSError: [Errno 30] Read-only file system` because the skills tree is
read-only. Give it a writable path under the task workdir.

**Judge a fetch by its length, not by exit status.** An extract that comes back
as navigation chrome and one paragraph — roughly under ~2 KB of body text, or a
Bookshelf/StatPearls page whose content starts at "Clinical Significance" — is
blocked or JS-rendered, not thin. Do not retry the same URL: use the PMC mirror
(`pmc.ncbi.nlm.nih.gov/articles/PMC…` for the same paper), the publisher PDF, or
another primary source. Two empty attempts at one host is the signal to switch
sources, not to escalate.

This works because most primary sources (specs, vendor docs, gov sites, survey
reports, blog indexes) serve complete HTML to curl. Survey pages in particular
carry their chart numbers inside the markup, so the curl+strip text contains the
exact percentage tables that the extractor summary drops; grep for
`Programming, scripting, and markup languages` or `Respondents` to reach them.

**Try the publisher's Markdown twin before writing a stripper:** appending `.md`
to a survey or docs path (`.../technology/data` → `.../technology/data.md`) often
returns the full table, where extracting the HTML page truncates at the table
header and silently loses every numeric row. Check the returned length — a table
that ends right after `| | Respondents | Percent |` is a truncated extract, not
an empty dataset.

Record for every source: URL, title, publisher, date, and the specific claim it
supports. A source that only repeats another source is not a second source.

When the user wants a citation-bound second reader over the curated set (NotebookLM / Gemini Notebook),
follow `references/notebooklm.md`: it covers the unofficial CLI, the httpOnly `SID` cookie that makes a
Chrome extension export unusable, the working create/use/source/ask sequence, and the grounding check
that proves the sources are actually read.

On Kamin's VPS the whole research request is scripted end to end — brief + digest files, `bin/research.py`
run on the host over SSH, a 3-URL NotebookLM grounding check, then the `check_output.py` number gate and a
short Thai chat summary with the report attached. Follow `references/team-research-pipeline.md` for the exact
commands and paths.

**When one API call should do the sweep** — a hosted deep-research endpoint instead of your own search loop —
the verified free providers, request shapes, spend units and measured latencies live in the `coding-team`
skill's **deep-research-seat** reference. The short version: Exa `type=deep` is the fast default (~5–16 s,
10 sources, no `answer` field — score it on `results[]`), Linkup search is the high-quota backup, Tavily
search is the instant shallow answer, and Valyu is a slow lane (~157 s for a full cited report). Time an async
provider (task id + poll) from submit to `completed`, never the first response, or the comparison reverses.
Read the licence as part of the price: a CC-BY-NC free key cannot carry client work however fast it is.

For technology-comparison questions ("which language / stack / framework for
X"), start from `references/web-stack-sources.md`: it maps each claim type to the
canonical primary source and explains the site-share vs developer-survey trap
that makes two correct numbers look like a contradiction.

For audience/taste/marketing questions ("do people still pay for X", "what's trending", "how do we
reach generation Y") use `references/audience-and-market-evidence.md`: which instrument answers demand,
payer share and purchase drivers, the bases that change the number, and the durable backlash patterns.

For personal health / habit questions from the user about himself (sugar, sweet drinks, caffeine, sleep,
ADHD) use `references/evidence-based-habit-advice.md`: the association-vs-cause framing, the taper plan
shape, the ADHD pushback ("I can't because I have it"), and the deliverable format (Thai answer + plan
file + CSV log, both gated).

### 3b. Cap the sweep, and start drafting before you feel ready

Six to ten opened sources is enough for a report on a defined question; the
marginal source past that rarely changes a section's conclusion. Budget the
sweep explicitly: finish extraction, then write — do not let a ninth search
delay the deliverable.

Write `<workdir>/report.md` section by section as evidence lands: heading and
sub-question first, claims with their citations filled in as extracts arrive,
open gaps marked `TODO`. Saving pages without saving prose is only half the
insurance — a run cut off by turn or time limits then still hands the user a
draft they can read, whereas a report that lived only in context leaves them
with a summary of what was not finished. Append later sources into the existing
draft rather than restarting it.

### 4. Rank and reconcile

Source hierarchy when they disagree:

1. Primary/official (spec, docs, filing, dataset, changelog)
2. Independent measurement or audit
3. Reputable secondary reporting
4. Blog/forum/anecdote — signals only, never the basis of a claim

When sources conflict: report both, say which is more authoritative and why,
and give the date. Facts have expiry dates, especially prices and "current
version" claims.

**Check that the two numbers count the same population before calling them a
conflict.** Site-share trackers (what percentage of *websites* run X) and
developer surveys (what percentage of *developers* use X) routinely disagree by
an order of magnitude for the same technology, and both are correct. Label each
figure with its population and date — "X% of sites that declare a server-side
language" vs "X% of 30k+ surveyed developers" — and never average or rank across
the two.

A third base exists and is the easiest to confuse: **within-language** survey
figures. "38% of Python developers use FastAPI" (PSF/JetBrains) and "18.5% of
all surveyed developers use FastAPI" (Stack Overflow) are both true and cannot
be ranked against each other. Name the base inside the sentence that uses the
number, not in a footnote — three bases total: % of sites, % of all developers,
% of developers of that language.

### 5. Synthesise

- Answer first, in 2–4 sentences, with the confidence level.
- Then the evidence, grouped by sub-question, each claim carrying an inline
  markdown link and a date.
- Distinguish **fact** (sourced), **inference** (your reasoning from facts), and
  **unknown** (could not verify). Never blur them.
- Numbers get units, currency, and the date they were true.
- Name what would change the answer.

### 6. Confidence levels

| Level | Meaning |
|---|---|
| High | 2+ independent primary sources agree; recent |
| Medium | One primary source, or secondaries agreeing without primary |
| Low | Single secondary source, undated, or extrapolated |
| Unverified | Found only in low-quality or circular sources |

State the level for the headline claim. "Low confidence" is a complete answer
when the evidence is thin.

## Output template

```markdown
**Answer.** <2-4 sentences>. Confidence: high/medium/low.

## What the evidence says
- <claim> — [source](url), <date>
- <claim> — [source](url), <date>

## Where sources disagree
<both positions, which is stronger, why>

## Unknowns / what would change this
- <gap>

## Sources
1. <title> — <publisher>, <date> — <url>
```

## Delivering the report

- Post it where the user asked, not in the thread you happen to be replying in —
  if they name a channel/target, use that target explicitly.
- Write in the language the user writes in. For Kamin (Thai) the chat reply is **Thai-only prose**:
  translate the mechanism into Thai ("สมองหลั่งโดพามีน" not "dopamine reward system", "ความอยาก" not
  "craving", "ยับยั้งตัวเอง" not "impulse control", "อาการถอน" not "withdrawal") and keep English only
  for proper nouns, product/source names, and quoted titles. He pushes back ("can you write thai?") when
  bare English jargon carries the argument — an English term in parentheses is a fallback for a word with
  no Thai equivalent, not the default, and never let the key sentence be the English one.
- A Thai-only rewrite after that pushback is not an apology plus the same text: drop the jargon, shorten
  to the load-bearing points, and keep the numbers with their base.
- If the report exceeds the chat message limit, send one short summary message
  plus the full markdown as a file attachment. Do not shred the report across a
  dozen fragment messages.
- **Verify every post by its returned message id, and keep any fragment under ~900 characters.** A chat connector can
  fail on a ~1,000-character payload in a way that does not read as an error, so the long post simply never arrives;
  re-sending the same content as a shorter message publishes it. Sequence: one summary message, at most two or three
  fragments, the artifact attached, and the returned id recorded for each — if you cannot show an id, it is not posted.
- Version numbers and market-share figures get the retrieval date next to them
  ("PHP 68.8% — W3Techs, 12 Nov 2026"), because the reader's copy will outlive
  the number.

## Pitfalls

- Circular sourcing: five articles quoting one press release is one source.
- SEO listicles that rank for the question but contain no data.
- Stale pages presented as current; check the date, not the ranking.
- Quoting a summary of a study instead of the study.
- **A famous statistic is often a misread effect size, not a finding.** When one number is repeated
everywhere ("99% more likely to succeed"), open the original and check what was actually computed: an
odds ratio quoted as a probability inflates the effect by an order of magnitude (the real difference was
~3%), and the original author may already have conceded the misstatement in an interview. Prefer the
meta-analysis over the single famous paper, and report the construct-level effect beside the facet-level
one — a combined scale that predicts little (r≈.15) can hide a usable facet (r≈.20), and the practical
advice differs completely depending on which you cite.
- Ignoring the counter-query because the first results agreed with you.
- Paywalled abstract mistaken for the full finding.
- Confident prose over a low-confidence evidence base — say so instead.
- Treating a vendor's own marketing page as the primary source for that vendor's
  adoption; pair it with an independent tracker or survey.
- **Two "intelligence indices" with the same name are not comparable.** Each publisher re-normalises its own
  eval suite, so one model reads 72.7 on BenchLeader and 65 on Artificial Analysis on the same day, and both are
  correct on their own scale. Quote the index name beside the number, never average them, and never rank a model
  from one board against a model from another. The same applies to effort settings: a row means nothing without
  its effort label (`max`, `high`, `xhigh`), because a max-effort score costs several times the tokens of the
  high-effort score on the same model.
- **A regression report and a "no regression" tracker can both be right.** One instrumented dataset (answers
  needing correction rising from ~5% to ~25% on identical inputs) and two public leaderboards (within normal
  variance) describe different populations: one task family under one harness versus a broad average. Report the
  scope of each measurement — population, harness, window — instead of adjudicating a winner, and never cite the
  dramatic number without the scope beside it.
- **Vacancy counts are not outcome rates.** When the question is "will this get me a job / is this worth
  learning", the data that exists is demand-side (postings mentioning a skill, median advertised salary,
  share of role postings) while the user is asking a success-rate question. Say the two apart in the
  report: demand proves a market exists, not that an applicant with that portfolio gets hired.
- **A vendor survey of N executives measures attitudes, not population rates.** "Six in ten employers say
  they fired X" is a self-reported belief from a few hundred hiring managers; it cannot be quoted as a
  national firing rate, and the employee side of the same story is absent from that dataset. Name the
  instrument and the N in the sentence that carries the number.
- **A social share link is not a dead source just because the extractor times out.** `facebook.com/share/p/…`
  answers `CRAWL_LIVECRAWL_TIMEOUT` to `web_extract`, yet the public post body renders for a browser session even
  with a login modal on top: open it with `browser_exec`, wait ~6 s, and read `document.body.innerText` — the post
  text, reaction counts and the truncated link preview all come back. Outbound links in those posts are wrapped as
  `l.facebook.com/l.php?u=<urlencoded>`; read `a.href` for anchors containing `drive.google`/`docs.google` and
  decode the `u=` parameter instead of retyping the visible truncated URL. A Drive attachment fetched with
  `curl -L "https://drive.google.com/uc?export=download&id=<id>"` arrives as the real file, and a PDF that
  `read_file` rejects with `NeedsOcrError` is a scan, not an empty document — see the `pdf` skill for the
  no-rasterizer viewer route.
- Guessing a URL slug for a blog post or report instead of reading the link out
  of the index page — a 404 on a guessed URL is not evidence the source is gone.
- **A "% of the world" question has no direct survey; build the funnel and label the arithmetic.** Measures
  exist for layers (AI app users, tried an agent, uses one regularly, pays, runs agents weekly) but the
  product of two layers is your inference, not a finding. Compute each layer in code against a stated
  population, name the source and date of every layer, and say where the smallest layer comes from a single
  vendor's own report. Never convert a developer-survey percentage into a population share — the base is
  different and the result reads as measured when it is not.
- **Supporter/member counts are not usage.** "N+ organizations support the standard" is self-reported,
  counts no deployments or traffic, and is often the only number available; pair it with an independent
  census (providers probed, hosts answering, cards that parse) and with how practitioners actually
  delegate (proprietary protocol and direct API calls routinely outrank the standard in surveys). Say
  plainly that no deployment count exists rather than presenting the supporter count as adoption.
- **A hit count is not a hit rate — always put the base beside the views.** "This format reaches millions"
  answers nothing until you find the flood it swims in: the daily output of the category and how few of
  those titles clear the threshold (e.g. 470 new AI short dramas per day against ~0.5% of 221,900 passing
  100M views). Ask for the success-rate denominator whenever the user asks "what's trending / what works",
  and note when it comes from a platform-side count rather than a survey. Same shape for willingness to
  pay: give market size, payer share among *users of that app*, and the price they actually pay, because a
  revenue headline with no payer base reads as "everyone pays".
- **Practitioner belief about audience taste is not a measurement of it.** When an industry survey reports
  what a generation feels, check whether the same instrument asked that generation: ad executives\'
  expectation and the measured audience answer diverge by tens of points, and the executive number is the
  one quoted in trade press. Prefer the directly-surveyed group, state who was polled (adults vs the
  generation vs users of the platform), and when both exist report the gap as the finding.
- **"No I mean like …" is a re-scope, not a repeat.** When the user restates the question after your
  answer, they are narrowing to a subset ("animation, but the kind people actually pay for") — lead with
  that subset and its payer evidence, and do not re-summarize the broader answer you already sent. Check
  which of the earlier numbers actually answer the narrower class before reusing them.
- A product name you cannot find is usually a mishearing, not a non-existent product.
  exact-phrase search on the string the user typed (plus a conclusion of "no such thing") is one
  search too few: go to the vendor's own release/announcement index and a model-comparison aggregator
  and look for recently shipped names in that family. "Gemini Hydragon/Hydragen" was Gemini 4
  *Hydrogen*; the father names were Argon and Carbon. Ask for a link or a screenshot only after the
  vendor-index search, and when you do correct the spelling, say the two names side by side so the user
  can confirm you are talking about the same thing.
- A game's marketing homepage treated as a source for its event/banner/banner-date data —
  those pages carry lore and store links only; if the page has no "patch notes"/"banner"/
  "extraction" text at all it cannot answer the question, so go to the notice feed instead.
- Game-data content farms: SEO tier-list/meta articles invent unit names and mix rarities.
  Use them as leads only, and confirm every name against the wiki index or publisher notice —
  a name absent from the wiki's categories does not exist.
- Launch facts drift: price, editions, file size, preload window, and unlock time all change between
  announcement and release, and content farms republish the superseded set. Anchor on the publisher's
  own support/price page plus the newest dated report, then discard the whole cluster that disagrees —
  a launch-guide site can be correct on the date while being a full price tier and 60 GB behind on
  storage. Where the publisher has not published a detail (unlock hour, review embargo), label it as
  unconfirmed instead of adopting the consensus of secondary sites.
- Publishing-cadence arithmetic done in the head, or a timezone silently dropped: KST
  deadlines are UTC+9 (ICT is UTC+7, so −2h), and a multi-month gap computed by eye is
  exactly where a plausible wrong date comes from. Compute dates with code and show the gap.
- Letting a long sweep consume every turn without writing to disk — the report
  draft as much as the source pages: progress that only exists in context is
  lost, half-gathered evidence tempts you into citing from memory, and hitting
  the turn limit leaves the user an apology instead of a deliverable.

## Verify

- [ ] Every factual claim has a working link
- [ ] At least two independent sources for the headline claim
- [ ] Dates checked; time-sensitive claims labelled
- [ ] Disagreements and gaps stated, not smoothed over
- [ ] No source used that you did not actually open
- [ ] Every percentage names its base population (sites / all developers / developers of that language)
