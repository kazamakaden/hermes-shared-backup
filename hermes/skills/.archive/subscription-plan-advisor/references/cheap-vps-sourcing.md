# Sourcing a cheap VPS (budget ≈ $1–5/month)

Re-verify every price before quoting it: the provider map below is a snapshot, and low-end hosting repricing is constant.

## 1. Build the shortlist from an aggregator that stamps its check date

- `stackrates.ai` — per-provider pages, cheapest-by-RAM/location/budget lists, renewal and term shown, honest about affiliate links.
- `vpsscouter.com` — "cheapest N GB RAM" tables; labels term length and renewal behaviour per plan, which is the part blogs drop.
- `kuraberu.app`, `badsky.net`, `vpshub.org` — location-first lists (e.g. "VPS in Singapore") when the user needs a region.
- `lowendtalk.com/categories/offers` (and its Telegram mirrors) — live promos from small providers: cheapest, highest churn.

All of these are affiliate-monetised. They rank, they do not verify for you.

## 2. Confirm on the provider's own page

- Specs come from the plan page; the **price** frequently only exists in the cart entry (`my.racknerd.com/cart.php?a=add&pid=…`). RackNerd's specials page shows vCPU/RAM/disk with no prices at all.
- Normalise the term: "$3/mo" on 12/24/36-month prepay is a term average. Record upfront total, term, and renewal (unpublished, same, or 2.2–2.6× higher).
- Confirm the datacenter sells **that** plan. Marketing region pages list every product (shared, dedicated, DRaaS), not the cheap special.

## 2b. Term math: monthly vs annual

- Convert every option to a 12-month total in one currency, then show per-month cost and the saving. Users ask this directly ("1 year vs 1 month, which is cheaper") and the answer is arithmetic plus a risk note, never a vibe.
- Verify the specs before calling it a discount: a provider's standard monthly plan often carries more disk and less bandwidth than its annual special (RackNerd 1 GB: $17.99/mo with 50 GB and 1 TB vs $21.99/yr with 20 GB and 3 TB), so the headline "90% cheaper" mixes a real discount with a smaller box.
- A single-price provider (InterServer $3/mo) has no annual rate at all — that is the pick when committing is the risk, not the cost.
- Annual prepay always wins on arithmetic (≈15% at AlphaVPS, 85–90% at RackNerd vs its own monthly line); the decision is purely risk: money locked 12 months, provider churn, no mid-term migration. Say that out loud instead of implying annual is simply better.
- **"$X/MO billed $Y per year" is annual÷12, not a purchase option.** CloudCone's SSD VPS line is annual-only; that provider's monthly billing is a different line entirely (SC2 hourly: 2 vCPU/2 GB/40 GB at $10.34/mo, against $46/yr ≈ $3.83/mo for 4 vCPU/2 GB/60 GB/7 TB). When the user asks "the $4/month or the yearly?", first check whether a monthly purchase exists at all, then compare the monthly-billed equivalent that does — quoting the divided figure as a monthly option invents a plan that cannot be bought.

## 3. Provider map (snapshot — cheap tier only)

- **RackNerd** — annual specials, renew at the same price; ~$22/yr 1 GB, ~$36/yr 2 vCPU/2 GB/35 GB/5 TB. VPS in US + EU only; its Singapore facility is shared/dedicated hosting, not VPS.
- **InterServer** — 1 slice $3/mo *billed monthly*, 1 core/2 GB/40 GB/2 TB, US (New Jersey). Price is on the VPS page itself.
- **Webdock** — €2.15/mo, 2 GB, EU (DK/FI), monthly, before tax.
- **netcup** — €1.85/mo 1 GB/30 GB, EU, 12-month prepay, before tax.
- **AlphaVPS** — C2G €2.99/mo or €30.50/yr (2 vCPU/2 GB/30 GB NVMe/5 TB) — the cheapest *trustworthy* 2 GB annual; C4G €3.99/mo or €40.70/yr (4 GB). 7 EU+US cities, VAT 0% for non-EU buyers, 14-day refund. No Asian region.
- **CloudCone** — annual-only SSD VPS line, US (LA): ~$28/yr 2 vCPU/1 GB/30 GB/4 TB, ~$46/yr 4 vCPU/2 GB/60 GB/7 TB. Its monthly/hourly SC2 line runs ~2.5–3× the annual rate for less disk, so "monthly CloudCone" and "annual CloudCone" are not comparable products.
- **Time4VPS** — headline $2.50/mo on a 1-year term; renewal not published (assume ~2×).
- **Singapore ≤ $4** — Webhosting24 $2.99 (1 GB, 6-month prepay), UpCloud Starter $3.50 (1 GB, most reliable), HostHatch 2 GB $4.
- **4 GB tier (the realistic cheapest)** — OVHcloud VPS-1 (2027 range) 2 vCore/4 GB/40 GB NVMe/500 Mbps **daily backup included**: $4.54 US, S$5.78 SG. AlphaVPS C4G €3.99/mo or €40.70/yr (2 vCPU/40 GB NVMe/5 TB, 7 EU+US sites). RackNerd 4 GB $59.99/yr (3 vCPU/60 GB/7 TB). HostHatch SG 4 GB ≈ $6. Anything advertised under ~$4.50 for 4 GB is a 2-year term whose renewal roughly doubles (AccuWeb $4.83 → $9.73).
- **Festival promos are the real floor** — Diwali/Black-Friday/New-Year offers from HostNamaste/PawnHoster-class hosts hit $18–30/yr for 1–2 GB. Their offer pages carry their own end date and go stale within days of it, so read the date before quoting, and only surface them as "if the user has no deadline".
- **Avoid / treat as disposable** — providers with a public data-loss record (DediRock is the recurring example in aggregator notes); anything sold as a one-off "lifetime" or flash deal.

## 4. Latency from Thailand

Singapore ≈ 30–50 ms · Japan/HK ≈ 60–90 ms · US west ≈ 200–230 ms · EU ≈ 250 ms. For an interactive workload (SSH, agent, chat proxy) the region outranks an extra gigabyte of RAM sitting in Amsterdam.

Region footnotes override the marketing line: OVHcloud's APAC zones (Mumbai/Singapore/Sydney) sell "unlimited traffic" but set a monthly quota — 500 GB on VPS-1 — and throttle to 10 Mbps past it, which changes the verdict for anything media-heavy.

## 5. Sizing rules

- 1 GB — static site, reverse proxy, WireGuard, one small bot.
- 2 GB — app server, small Postgres/MySQL, n8n/Coolify; a Hermes-style agent runs but is tight.
- 4 GB — Hermes + tooling comfortable; CPU-only ollama wants 8 GB+.
- Add 1–2 GB swap on any 1–2 GB box; state the ceiling instead of implying the plan will run everything.

## 6. Timing

Black Friday (late Nov) and New Year are when these providers cut hardest, and offers appear ~1–2 weeks ahead. If the user has no deadline, quote today's best option and name the sale date rather than pushing an annual prepay now.
