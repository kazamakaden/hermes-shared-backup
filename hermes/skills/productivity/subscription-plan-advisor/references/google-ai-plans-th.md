# Google AI plans (Thailand)

**Re-verify every price before quoting.** Pull the country pricing feed
`one.google.com/intl/ALL_th/about/feeds/pricing_<YYYY_MM_DD>.json` (search "Google AI plans" + local currency
if the filename is unknown) and confirm the tier contents on
`one.google.com/intl/th_th/about/google-ai-plans/`. The values below are what the feed and plan page
returned when last captured, kept for structure and for the comparison logic.

## Tier ladder (THB, monthly, individual)

- Free — 15 GB, baseline Gemini.
- Google AI Plus — ~฿189 (promo: prepay 6 months ≈ ฿95/mo). 400 GB or 2 TB variant, sharing with up to
  5 family members, Gemini Flash + Deep Research, image/music/video models, Notebook extras.
- Google AI Pro — ~฿750. 5 TB (was 2 TB; upgraded at the same price), Gemini top model + Pro models,
  higher limits, Flow/video, Antigravity + AI Studio, Colab 200 compute units/mo, US$10 Google Cloud
  credit/mo, Android Studio limits, YouTube Premium Lite, Google Home Premium Standard.
- Google AI Ultra — two tiers in TH (~฿3,500 and ~฿7,500): ~5x Pro limits, 20–30 TB, full Ultra features.

Storage-only Google One for comparison: 2 TB ≈ ฿350, 5 TB ≈ ฿875. **The 5 TB storage plan costs more
than AI Pro, which includes 5 TB plus the whole AI stack** — that single fact usually decides "is Pro
worth it" for anyone with a large photo library.

## Usage limits: two separate pools

Gemini publishes no fixed "images per day" number. Both pools below must be quoted together, because
users conflate them and the multipliers differ (2x vs 5x).

### Pool 1 — Gemini app compute (images, video, music and chat share it)

- Official multipliers vs the no-plan baseline: **Plus 2x, Pro 4x, Ultra 5x or 20x of Pro.**
  So Pro is only **2x Plus** in the app, not 5x.
- Refreshes roughly every 5 hours with an additional weekly ceiling; limits are compute-based, so long
  chats, Deep Research and media generation each burn very different amounts (video burns most).
- Context window by tier: free 32k, Plus 128k, Pro/Ultra 1M tokens.
- Feature gates (free → Plus → Pro): Nano Banana 2 image generation is on **all** tiers; "Redo images
  with Nano Banana Pro" needs **Plus+**; video generation needs **Plus+**; scheduled actions and
  Tasks-in-Gemini are **Pro+**; music generation is on all tiers.
- User-reported ballparks for NB Pro images (unofficial, varies by load): free ~2/day, Plus ~35/day,
  Pro ~100/day. Label them as user-reported.

### Pool 2 — Google Flow credits (video in Flow)

- Base allowance for **everyone**, subscribed or not: **50 credits/day**, no rollover (≈1,500/mo when
  used daily). Non-subscribers are blocked from video generation around 14:00–17:00 UTC peak, but can
  still generate images.
- Monthly bonus by tier: Plus **+200**, Pro **+1,000**, Ultra $100 **+10,000**, Ultra $200 **+25,000**.
  The 5x marketing claim lives here only.
- Costs per generation: Veo 3.1 Lite 4/6/8s = **10** (Ultra 5); Veo 3.1 Fast = **20** (Ultra 10);
  Veo 3.1 Quality 8s = **100** (all tiers); Omni Flash 1.2 = **3 credits/second at 720p** (1/s at 360p),
  so 10s = 30 and the 15s subscriber-only length = 60; extending = 3/s at 720p.
- 1080p upscale is **free for any subscriber**; 4K upscale is **Ultra only** (50 credits flat ≤10s).
- Delisted models retire on a schedule — check the Flow help page for the current model list rather
  than quoting a model that has been retired.

### Capacity math worth doing in the reply

Totals ≈1,700 (Plus) vs ~2,500 (Pro) credits/month, so roughly: Lite 8s 170 vs 250 clips, Fast 8s 85 vs
125, Quality 8s 17 vs 25, Omni 15s 28 vs 41. Recompute against the days actually used (50 × days +
bonus), and state that assumption with the numbers. Per-clip cost is **lower on Plus** (≈฿1.1 vs ≈฿3.0
for Lite 8s), so the higher tier only pays when the user needs burst capacity in a single day (daily
credits cannot be banked), a higher daily ceiling, or extra non-video bundles.

## Mechanics that get asked about

- Downgrade: choose a lower plan under "ตัวเลือกการดาวน์เกรด" / "Downgrade options" on
  `one.google.com → Manage membership → Change plan`. Current plan stays active to the end of the paid
  cycle; the new plan starts next cycle; no refund of the remainder.
- Cancel: drops to the free 15 GB tier at cycle end — not to AI Plus. Most users who "want Plus instead"
  must downgrade, not cancel.
- Upgrading is immediate and prorated, so "start on Plus, upgrade if you hit limits" is the low-risk
  recommendation and is worth stating explicitly.
- Monthly bonus credits do not roll over to the next month.
- Cannot downgrade while a free trial or promo period is running.
- Store billing (Google Play / App Store) must be changed in that store, not on the web page.
- Over-quota after shrink: uploads blocked, Gmail send/receive stops, excess files become read-only.
  Tell the user to clear data below the new quota before the cycle rolls over.

## Who each tier actually serves

- Plus: daily chat, image generation up to ~30/day, occasional video (≤~5 clips/day), 400 GB–2 TB
  storage, students (free for 1 year). Best value per baht for single-discipline creators.
- Pro: anyone already over 400 GB, anyone hitting the Plus limit several times a week, developers using
  Antigravity / AI Studio / Colab, video creators who batch-produce or send client work, households
  sharing with 5 people. Wins on 2x app limits, 5x Flow bonus, 1M context, Pro-only models and
  Tasks-in-Gemini. Do **not** sell it on 15s clips or 1080p upscale — Plus has both.
- Ultra: 4K upscale, >25 Quality 8s clips/month, 20 TB+, users who need the highest limits
  continuously.
