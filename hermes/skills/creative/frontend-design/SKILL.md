---
name: frontend-design
description: "Distinctive UI design - palette, type, layout choices."
version: 1.0.0
author: Nous Research (adapted from Anthropic's frontend-design)
license: Anthropic (see LICENSE.txt upstream)
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [design, frontend, ui, typography, layout, aesthetics, css]
    category: creative
    related_skills: [claude-design, popular-web-designs, theme-factory, p5js]
---

# Frontend Design

## When to Use

Load this when you are about to design or restyle a user interface and the aesthetic decisions are open:
- a landing page, marketing page, portfolio, or product dashboard
- "make it look good", "design this", "give it a visual identity", "it looks generic/AI-generated"
- choosing a palette, typeface, layout, or motion treatment for new UI

Skip it for pure implementation work on an existing design system (follow their tokens instead), for backend or data tasks, and for one-off diagrams or charts. Pair with `theme-factory` when a preset palette is wanted, `claude-design` for single-file HTML artifacts, and `popular-web-designs` to study a real design system before writing CSS.

When the question is *which AI tool or model* should build the site (builders, design-to-code converters, model
price-vs-quality, free path vs paid upgrade), read `references/ai-frontend-tooling.md` before answering — it carries the
selection table, measured prices and the verify-before-claiming rule.

When the brief is a Thai SME one-page site mockup built from a Facebook page (fact harvesting, LINE-CTA section order, placeholder photos, headless-chromium preview screenshots), load `sme-landing-mockup` instead — it fixes the content and delivery, this skill still governs the visual choices.

When the target stack is shadcn/ui and the brief asks for hover animation or animated icons, read
`references/shadcn-motion-and-icons.md` — verified registry install forms, the Tailwind v4 / Motion requirements, and
the rule that every install command must be traced to a registry page rather than invented.

Approach this as the design lead at a studio known for giving every client a distinct visual identity that is not mistaken for anyone else's. The client has already rejected proposals that felt cliché or templated and is paying for a distinctive point of view: make deliberate, opinionated choices about palette, typography, and layout that are specific to this brief, and take aesthetic risk if justified.

## Ground your designs in the subject matter

If the brief does not identify what the product or subject matter is, identify it yourself before designing, and confirm. You can propose one concrete subject, the design's audience, and the design's primary job. If memory has hints about the user's preferences or what they are building, use them. The subject's industry, materials, and vernacular are where distinctive visual choices come from — a design for a toy for girls aged 8–11 is aesthetically very different from a dashboard for financial analysts. Build with the brief's real content throughout.

## Design principles

For web designs, the hero is the first thing viewers see. Open with the most characteristic thing in the subject's world, in whatever form is most appropriate: a headline, an image, an animation, a live demo, an interactive moment. Be deliberate: a big number with a small label, supporting stats, and a gradient accent is the default treatment, so use it only if it truly is the best option.

Typography carries the personality of the page. You do not need a different typeface for display and body: use one family or two, and if two, make them clearly distinct.

Choose typefaces deliberately, not the default families you would reach for on any project, and set a clear type scale following The Elements of Typographic Style, with intentional weights, widths, and spacing. When type is used as a headline or visual element, the type treatment is part of the design, not a neutral delivery vehicle.

Default to line lengths under 80 characters. Serif body text can run slightly longer and wants slightly more line-height than sans-serif.

Avoid these default typographic treatments — the commonest tells of a generated page:
- Accenting a single word or phrase in a headline (one word italic, bold, or in a different color).
- All caps for labels.
- Unnecessary typographic labels above content.

Visual structure is information. Outlines, borders, numbering, eyebrows, dividers, and labels should encode something true about the content, not decorate it. Numbered markers (01 / 02 / 03) fit only content that really is a sequence.

Use non-user-triggered motion sparingly: one orchestrated moment (a page-load sequence or a single reveal) beats scattered effects. Fade-and-slide-up on every section and hover transitions on every card are the generic default. Motion answering a user's action is welcome when it shows what changed.

Interaction motion has fixed budgets — pick from these, do not invent durations: press/toggle 100–150 ms, hover 150–200 ms, dropdown/sheet/modal 200–300 ms, entrance/reveal 200–400 ms, exit 60–75% of its entrance (300 ms in → ~200 ms out). Focus rings and keyboard states animate at 0 ms: delaying focus makes keyboard use feel broken. Every interactive element gets hover, active and `:focus-visible`; an icon that carries an action moves on hover rather than sitting still. Under `prefers-reduced-motion: reduce` collapse spatial motion to an opacity fade around 150 ms — never `transition: none`, which suppresses `transitionend` and strands any state machine waiting on it. Scroll-reveal elements need the same guarantee from the other side: under reduced motion (or if the IntersectionObserver never fires) they must start visible, never sit at `opacity: 0`. Verify by scrolling to the bottom and asserting zero elements with computed opacity below ~0.95, not by eyeballing the first screen.

Take copy seriously. A brief often has no real content, so you write it — and templated copy makes a design feel templated. See "Writing in design" below.

## Calibration: what AI-generated design looks like right now

1. Warm cream background (near #F4F1EA) with a high-contrast serif display and terracotta accent (near #D97757).
2. Near-black background with one acid-green or vermilion accent.
3. Broadsheet layout: hairline rules, zero border-radius, dense newspaper columns.
4. The SaaS-card kit: content chopped into identical rounded cards, one radius everywhere regardless of hierarchy, the same soft grey shadow (rgba(0,0,0,.1)) under each, gradient washes as decoration.
5. Template chrome whatever the subject: tracked-out ALL-CAPS eyebrow above every heading; meta strings joined with middle dots ('A · B · C'); labels built as 'WORD — fragment'; tinted near-black (#0B0B0B) standing in for black; monospace for small data labels; a '→' appended to link and button text.

All of these are legitimate for some briefs, but they are defaults rather than choices. Where the brief pins a visual direction, follow it exactly — the brief's words always win, even when it asks for one of these looks. Where it leaves an axis free, do not spend that freedom on one of these defaults.

## Process: plan, review against the brief, build, critique

Work in two passes. First, brainstorm a short design plan: a compact token system with color, type, layout, and principles.
- Color: the core base palette as 4–6 named hex values.
- Type: the typefaces and their roles.
- Layout: a one-sentence concept plus an ASCII wireframe to compare options; state alignment (left, center, justified).
- Principles: what makes this page unique.

Then review that plan against the brief before building. If any part reads like the generic default you would produce for any similar page, revise it, say what changed and why. Only then write code, following the revised plan.

When writing CSS, watch selector specificity: it is easy to generate classes that cancel each other out (e.g. a type selector like `.section` fighting an element selector like `.cta`), most often on padding/margin between sections.

Two layout faults survive every visual review, so measure them instead of eyeballing:
- **A fixed header eats the first section.** The first section needs top padding equal to header height *plus* its own section padding; without it the `<h1>` sits under the nav and looks missing.
- **A utility class silently overrides an element rule.** `<footer class="container">` loses `padding` and `margin-top` to `.container`'s shorthand, so the footer hugs the content above despite correct CSS on the page. Read `getComputedStyle(el)` (or `getBoundingClientRect()`) before hunting the rule — the cascade, not the rule, is usually the bug.

## Restraint and self-critique

Spend your boldness in one place. Let one element be the memorable thing, keep everything around it quiet, and cut decoration that does not serve the brief. Build to a quality floor without announcing it: responsive to mobile, visible keyboard focus, reduced motion respected, accessible contrast, harmonious palette. Critique your own work as you build — screenshot the page with browser tools and look at it; a picture is worth 1000 tokens. Before finishing, remove one accessory.

## Writing in design

Words in a design exist to make it easier to understand and use — they are design content, not decoration. Before writing, ask what the design needs to say and how best to say it.

Write from the end user's perspective. Name things by what users understand, not how the system is built: a user manages notifications, not webhook config. Describe what something is or does in plain terms rather than selling it. Specific and legible beats clever.

Use active voice. A CTA says exactly what happens: "Save changes," not "Submit." An action keeps its name through the whole flow, so the button that says "Publish" produces a toast that says "Published."

Failure and emptiness are moments for direction, not mood. Explain what went wrong and how to fix it, in the interface's voice. Errors do not apologize and are never vague. An empty screen is an invitation to act.

Tone: conversational, plain verbs, sentence case, no filler, matched to brand and audience. Each written element does exactly one job.
