# Choosing AI tooling to build a website

Use when the ask is "find an AI to help with websites" / "what should we use for front-end" rather than
"design this page". Answer with a route, a price and a way to verify — not a list of logos.

## Three routes, pick by who writes the code

| Route | Tools | When it wins |
|---|---|---|
| No-code builder (prompt → site) | v0 (Vercel), Lovable, Bolt, Relume, Framer, Base44/B12, Kite | Need a site fast, backend not complex, someone will click around |
| Design → code converter | Figma Make, Anima, Locofy, Builder.io Visual Copilot, `screenshot-to-code` (OSS) | A Figma or a screenshot already exists |
| Model writes code inside our pipeline | any API model + our browser/vision check loop | Must be owned, versioned, gated, cheap at volume |

Measured prices (Nov 2026, verify before quoting): v0 free tier → $30/user/mo · Lovable $25/mo (5 credits/day free) ·
Bolt ~$20/mo · Relume free plan + Pro · Figma Make included in a Full seat · Anima free 5/day then ~$20/seat ·
Builder.io free then $19+/user · `shadcn/ui` and `shadcn.io/ai` (45 chat components) are free and open source.

## Model tier that actually decides quality-per-dollar

| Model | Evidence | Price (in/out per 1M) |
|---|---|---|
| Claude Haiku 5.5 | 90.4% Vibe Code Bench at ~$0.20 of stated workload | best value point |
| Claude Sonnet 5.5 | 92.4% | $2 / $10 |
| Claude Fable 5.2 | 93.8% | $8 / $40 (~$16/workload) |
| Gemini 4 Hydrogen | coding index 77.9 | $7.50 out, free tier on our key |
| Kimi K3 | wins design-flavoured arena (1336 vs 1320) but coding index 61.4 | $15 out |
| DeepSeek V4.1 Flash | mid-tier but passes our gates | $0.15 / $0.60 |

Rules: a 3-point benchmark gap between a $0.20 model and a $16 model is not worth 80× unless the page is
client-facing revenue work. Arena Elo (WebDev 1,814 Opus / 1,838 Fable) ranks *taste* on unseen prompts — it does not
predict fit for our component list. Promo prices expire (Gemini 4 Argon $2/$10 only to 30 Nov 2026, then $4/$20), so
re-read the pricing page before committing a budget line.

## Default recommendation for our stack

1. **Free path first:** `shadcn/ui` + `shadcn.io/ai` as the component base, our deepseek writer for the glue logic and
   page content, then the browser + vision check loop (see `coding-team` → `references/model-capability-benches.md`).
   Cost lands around $0.002/page.
2. **Pay only after a measured gap:** run the same page brief through the free path and the candidate paid model, score
   both on the same 10 browser checks plus a vision review, and upgrade only if the gap is visible in the screenshot.
3. **Never claim "the page looks good" from source text.** The claim requires a rendered screenshot plus the machine
   checks; a fluent HTML reply that overflows at 375 px is a failed page.

## Pitfalls

- A builder's free tier is metered in credits per day, not requests — check the unit before promising a workflow.
- "Polished React front end" (v0) and "publishes a live site" (Framer) are different products; match to whether the
  deliverable is code we own or a hosted page.
- Generated React belongs in a repo with the tokens, not pasted into chat: the review loop needs files it can open.
