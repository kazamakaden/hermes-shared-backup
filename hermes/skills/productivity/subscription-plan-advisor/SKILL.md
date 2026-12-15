---
name: subscription-plan-advisor
description: "Compare subscription tiers, upgrades, downgrades."
version: 0.1.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [Subscriptions, Pricing, Advice, Comparison]
    related_skills: [product-price-monitor, grounded-citations]
---

# Subscription Plan Advisor

Answer "should I buy/upgrade/downgrade this plan?" and "who is this tier for?" with verified local prices, total-value math, and a decision rule. The user is deciding how to spend money; a plausible-sounding answer built on a stale blog price is worse than no answer.

## When to Use

- "Is the ฿750 tier worth it?" / "Who is Pro for?"
- "If I upgrade, can I go back to a lower tier?"
- "Which is cheaper, X or Y?" (SaaS, AI plans, cloud storage, streaming)
- "Find me a cheap VPS under $3 — is anything worth it?" (hosting/compute: same decision, different renewal traps — see step 5b and `references/cheap-vps-sourcing.md`)
- Any follow-up in the same thread about cost, downgrade mechanics, or target audience.

Not for: tracking a price over time and alerting on a threshold — that is `product-price-monitor`.

## Procedure

### 1. Pin the plans, the locale, and the billing route

Record provider, tier names, billing country, and where the subscription is billed (direct card, Google Play / App Store, third-party reseller). Billing country changes both price and entitlements, and store-billed plans can only be changed inside that store.

### 2. Get the price from the provider, not from blogs

- Prefer the provider's own machine-readable or localized pricing source. Google One/Gemini publishes a per-country JSON feed at `one.google.com/intl/ALL_<cc>/about/feeds/pricing_<YYYY_MM_DD>.json`; a search for the plan name plus the local currency usually surfaces the current one. One fetch gives every tier's monthly price in local currency.
- The marketing/plan page is the source of truth for what is *included* (storage, credits, bundled services).
- Local tech blogs help with context (promo terms, launch news) but their numbers lag and get rounded — never quote them as the price when the provider feed is reachable.

### 3. Read JS-rendered pricing pages with the browser

`web_extract` on SPA pricing pages (portal/React dashboards) can return just "Loading...". Open with `browser_exec`, wait ~3–5 s for hydration, then read `js("document.body.innerText")` and slice from the plan heading. That returns tier names and prices reliably where extraction returns nothing.

Google Help Center pages often extract as a stub too. For per-plan tables, walk the DOM instead of innerText: `document.querySelectorAll('table tr')`, map each `td` to `innerText` and fall back to `img[alt]` — availability marks render as checkmark images, and "not included" as a placeholder hash filename, so innerText alone silently drops every ✓/✗ cell.

### 4. Convert currency with a live rate

Fetch `https://open.er-api.com/v6/latest/USD` and use the `THB` (or target) rate from the response. Never assume ~32 or ~33. State the rate used so the reader can sanity-check the math.

### 5. Compare total value, not headline price

- **Bundle math:** price the components separately. A tier that includes 5 TB of storage can be cheaper than the pure storage plan at the same capacity — that comparison often decides the answer and users never think of it.
- **Usage scenarios:** give 2–3 concrete consumption levels (light / real use / heavy) with the monthly cost at each, instead of one blended number.
- **Pay-as-you-go vs flat:** token/API pricing is per million input and output tokens, with cache-hit vs cache-miss and peak vs off-peak rates differing by 2x. Compute with the actual rate card.
- **Bundled services** (streaming, home, credits, compute units) count toward value; name them, but do not invent standalone prices unless verified.
- **Multipliers are not capacity.** Rebuild absolute capacity from the base allowance every tier already gets plus the tier bonus (e.g. 50 Flow credits/day ≈ 1,500/month is included at every tier). A tier marketed as "5x" can be only ~1.5x total capacity, which reverses the value-per-unit answer. Quote total monthly output AND cost per output unit, then say what the extra capacity actually buys (burst days, higher daily ceiling).
- **Separate pools stay separate.** Distinct credit systems on the same account (video credits vs in-app compute) deplete independently, and the same action may draw from both. State which pool each number comes from before comparing tiers.

### 5b. Infrastructure purchases (VPS, hosting, domains)

Same discipline as a subscription, plus traps that only exist for servers:

- **Aggregators are leads, not sources.** Price-comparison sites (stackrates.ai, vpsscouter.com, kuraberu.app) stamp each figure with a check date and are the fastest way to build a shortlist — but every pick is affiliate-monetised. Open the provider's own plan page and confirm the number before quoting it.
- **Promo pages often render specs without prices.** RackNerd's specials page lists vCPU/RAM/disk and hides the price in the cart entry (`my.racknerd.com/cart.php?a=add&pid=…`); confirm via the cart, the provider's pricing page, or a second dated source.
- **Normalise to a 12-month total, then check the specs per line.** A monthly line and an annual special are frequently different products (same RAM, different disk/bandwidth/CPU), so a "85–90% cheaper on annual" headline is part discount and part smaller box — quote both totals and name the spec difference. Providers with one flat monthly price (InterServer $3/mo, no annual rate) are the zero-discount option: their 12-month total matches a comparable annual special, so recommend them when the user is unsure about committing.
- **Read the VAT row and the payment screen for the user's country.** EU hosts expose a VAT selector — "Rest of World 0%" means a Thai buyer pays the listed EUR figure, while an EU buyer adds 19–25%. Low-end hosts also run automatic fraud screens (MaxMind rejections) and one documented case demanded biometric KYC after payment and withheld service: tell the user to pay with a name matching the account, no VPN at checkout, and to take one monthly cycle before any long prepay.
- **Quote the renewal price next to the first-term price.** "From $3/mo" on a 1–3 year prepay is a term average; some providers renew at 2.2–2.6x, others don't publish a renewal price at all. Compare effective cost over the period the user will actually keep the box.
- **A "$X/MO billed $Y/year" figure is a term average, not a monthly payment option.** Annual-only lines have no monthly path; asking to pay monthly moves the user onto a different product line with different specs and a much higher price (CloudCone SSD VPS 2 is $46/yr = $3.83/mo equivalent, while its monthly-billed SC2 line is $10.34/mo for less disk and traffic). Before answering "monthly or yearly, which is cheaper", establish whether a monthly option exists at all, then compare 12-month totals of the two plans the provider actually sells.
- **Check the region actually sells that plan.** A datacenter list covers every product the provider offers there, not the cheap special: RackNerd's Singapore facility sells shared/dedicated hosting, not its $22/yr VPS. Choose the DC by latency to the user's country (Singapore ≈ 30–50 ms from Thailand, US/EU 200 ms+), and say which trade-off you made when the cheap plan is US-only.
- **Size to the workload, not to the price.** 1 GB runs a static site, proxy, or small bot; an agent stack (Hermes + tooling) needs ≥2 GB and is comfortable at 4 GB, with 1–2 GB swap below that. Say plainly what the plan cannot run instead of implying parity.
- **Check whether a sale is imminent before recommending a long prepay.** Black Friday (late Nov) and New Year are when low-end providers cut hardest, with offers announced ~1–2 weeks ahead. If the user isn't in a hurry, give today's best option plus the sale date.
- **Annual prepay is a bet on the provider.** Tell the user to keep backups off the box, and name providers with a public data-loss record so they can be avoided.

### 6. Explain upgrade/downgrade mechanics separately from price

These are the questions that follow the first answer:

- **Downgrade is deferred:** the current plan stays active until the end of the paid cycle; the lower plan starts next cycle. No refund for the remainder (upgrades usually get prorated credit).
- **Cancel ≠ downgrade:** cancelling drops to the free tier, not the tier below. Say this explicitly — it is the most common misconception.
- **Trials/promos block downgrades** until they end.
- **Storage shrink is the real risk:** when capacity drops (e.g. 5 TB → 400 GB → 15 GB), over-quota accounts lose uploads, Gmail send/receive, and files go read-only. Tell the user to clear data before the cycle rolls over.
- Family/group members inherit the new tier's benefits and limits.

### 7. Answer shape

- End with a **decision rule** the user can apply alone: "if A or B, the higher tier pays for itself; otherwise take the cheaper one."
- Split into **who it fits** / **who should not buy it** / **rule of thumb**. Someone asking "who is this for" wants the negative case as much as the positive one.
- Reply in the user's language. On Discord, bullets and bold labels only — no tables.
- When the user narrows the use case ("video only", "images only", "just storage"), recompute capacity
  and per-unit cost for that one output unit instead of restating the general recommendation — the
  cheaper tier often wins once the workload is single-discipline.
- State your own capability limits plainly (e.g. no configured image-generation model) instead of implying parity with a product that has the feature.
- When the user pushes back on a price gap ("why must I pay X more"), re-derive the difference line by line — RAM, cores, disk type, traffic, region, backup — and say plainly when the extra money buys them nothing. Withdrawing your own earlier suggestion is the expected answer; defending it is not.
- When a purchase gets re-questioned ("what does this actually help me with?"), answer for the workload the user already named. Do not turn it into a business or monetisation plan: someone asking what a server does for their own job is not asking how to resell services, and a revenue pitch reads as not listening. If the purpose is genuinely unknown, spend one line asking whether it is personal workflow or something sold to others before planning anything.
- **A re-asked comparison is a failed decision, not a request for more options.** When the user comes back with the same pair ("X vs Y", "who wins", "but my question is…"), they did not get an answer they can act on. Reply with exactly one winner, the single constraint the verdict is anchored to (commitment length, budget, region/latency, or the workload they already named), one line for when the other option wins, and nothing else — no new candidates, no "or you could wait for the sale", no offer to build something. Adding options to a re-ask reads as evasion.
- Read intent before length: a question that is curiosity rather than a purchase decision ("will X affect me?", "I'm not buying, just asking") gets 3–5 lines and no follow-up offer to track, monitor, or set up anything. A shopping question gets the full comparison, because the user is about to spend money on it.

## Pitfalls

- Quoting a blog's rounded price when the provider publishes an exact local price — the gap is often enough to flip a recommendation.
- Comparing ฿X/month with $Y/month without a dated FX rate.
- Quoting an aggregator's "from $X/mo" as the price when it is a 2–3 year prepay, or when the renewal steps up — the term-average is the number the user pays.
- Assuming the cheap plan is buyable in the region the user needs because the provider lists a datacenter there; region pages cover all products, not the special.
- Recommending a 1 GB box for an agent/LLM workload, or pricing a VPS without saying which datacenter region the price applies to (latency decides usefulness for half of all cheap plans).
- Presenting "cancel" as the way to reach the tier below; it lands on free.
- Recommending a downgrade without checking that the user's stored data fits the smaller quota.
- Estimating agent/API cost from chat-sized token counts; every tool call resends the context, so real sessions run several times higher, and cache hits are what keep them cheap. Instead of estimating, read the ledger: `~/.hermes/state.db` table `session_model_usage` holds per-call tokens and cost, and dsh session logs hold per-turn usage — see `references/agent-vs-subscription-costs.md`.
- Presenting Hermes's `estimated_cost_usd` as the bill. It is computed at **off-peak** rates; work done 01:00–04:00 and 06:00–10:00 UTC Mon–Fri bills at 2x. Give the range and say which end is which, then check the provider's balance endpoint for what actually remains.
- Quoting a marginal per-token cost when the user is paying for fixed infrastructure too (VPS, proxy, storage). Ask for or accept their infra figure, add it, and label it as user-supplied — the user's mental model is all-in monthly TCO.
- Inventing a message count for a flat subscription to answer "who gets more usage". Providers publish multipliers and caps ("at least 5x Free per 5-hour session", weekly caps) and explicitly decline to give fixed counts; compare calls/tokens/dollars against published caps and features, and say plainly that the count is undisclosed.
- Calling a free tier a bargain before checking its two disqualifiers: the data-training clause (consumer free tiers often say usage improves their products) and whether the model you actually want is excluded from the free column. An unpublished rate limit (Gemini free RPD is visible only inside AI Studio) means the limit cannot be verified — for an always-on agent that is a disqualifier, not a saving.
- Answering "can you do X?" about your own setup by assuming the feature list — check the live tool list, and if a capability needs a provider key, say so and offer to set it up.
- Quoting a tier's bonus multiplier as if it were its capacity — the shared base allowance compresses the gap, so compare absolute totals and cost per output unit.
- Hunting for a fixed "images/videos per month" number on compute-based plans (Gemini app): none is published. Give the official relative multipliers (Plus 2x, Pro 4x standard) plus clearly labelled user-reported ballparks, and never dress a forum figure as official.
- Treating video generations as free of the image quota — on Gemini app both draw the same compute budget and video is the heaviest consumer, so a heavy video month shrinks image output.
- Comparing features before filtering by the user's hard cap. When they state a budget ("$8/month as a student"), list only the options that fit, and give every other tier as a multiple of that cap in one line each (2.5x, 12.5x, 25x). A feature-by-feature comparison of a plan they cannot afford invites a purchase that will not happen, and they come back and ask again.

## Verification

- [ ] Every price traces to the provider's own page or feed, at the billing locale in question.
- [ ] FX rate and date are stated.
- [ ] Bundle/standalone comparison done where the tier includes another paid product.
- [ ] Capacity expressed as absolute monthly output + cost per output unit, not as the marketed multiplier.
- [ ] Any usage figure that Google does not publish is labelled as user-reported, not official.
- [ ] Downgrade vs cancel distinction stated when upgrade mechanics came up.
- [ ] Answer ends with a decision rule and names who should not buy.
- [ ] Infrastructure: price, renewal term, and datacenter region each confirmed on the provider's own page, not an aggregator.
- [ ] Monthly and annual options compared as 12-month totals, with any per-line spec difference flagged.
- [ ] VAT treatment and payment-screen risk stated when the user's billing country differs from the host's.
- [ ] Cheap plan's workload ceiling stated (what it cannot run), not just its price.

## References

- `references/google-ai-plans-th.md` — Google AI tiers, Thailand pricing, and the two usage pools (app compute vs Flow credits) with credit costs (re-verify before quoting).
- `references/cheap-vps-sourcing.md` — how to shortlist and verify cheap VPS plans: aggregators worth reading, provider map, renewal traps, latency from Thailand, sizing rules.
- `references/agent-vs-subscription-costs.md` — how to measure real agent spend (Hermes `state.db`, dsh logs, provider balance) and price the same workload across providers and flat subscriptions.
- `scripts/hermes_usage_report.py` — run `python3 hermes_usage_report.py <path-to-state.db>` for totals by model/task/day/session, per-session percentiles, and a peak-vs-off-peak re-price of the same tokens.
