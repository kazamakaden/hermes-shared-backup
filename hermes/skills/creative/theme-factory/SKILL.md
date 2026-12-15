---
name: theme-factory
description: "Apply curated color/font themes to decks, docs, HTML."
version: 1.0.0
author: Nous Research (adapted from Anthropic's theme-factory)
license: Anthropic (see LICENSE.txt upstream)
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [theme, palette, typography, slides, decks, html, branding, styling]
    category: creative
    related_skills: [frontend-design, microsoft-office, claude-design, popular-web-designs]
---

# Theme Factory

A curated set of 10 professional font and color themes. Pick one (or generate a new one), then apply its palette and type consistently to whatever artifact you are producing: slide decks, Word/PDF reports, HTML pages, dashboards.

## When to Use

Load this when the deliverable is visual and a coherent look matters:
- a slide deck, pitch deck, or report that needs a colour and type system
- an HTML landing page, dashboard, or one-pager where the user has not specified brand colours
- the user asks for a theme, palette, colour scheme, "make it look professional", or brand-consistent styling
- the user names one of the ten themes

Skip it for single tables, plain markdown answers, or when the user supplies their own brand palette — use theirs instead. Pair with `frontend-design` for layout and type decisions, and with `microsoft-office` when the artifact is a .docx/.pptx/.xlsx file.

## Usage

1. **Show the options.** List the theme names with a one-line mood description each (they are in `references/themes.md`), and say which palette/type pairing you would pick for this brief and why. Do not dump all ten palettes into chat unless the user asks.
2. **Ask for a choice** if the user has not already named one. Send the theme names as a short list.
3. **Apply:** read `references/themes.md` for the chosen theme's exact hex values and fonts, then use them everywhere — background, surfaces, text, accents, headings, body.
4. **Check contrast** after applying: body text on background at least 4.5:1, large display text at least 3:1. Swap a text color toward the palette's cream/light or near-black tone if a pairing fails.
5. **Keep it consistent** across every slide/page/section; the theme's identity is the point.

## Available themes

1. **Ocean Depths** — professional, calming maritime
2. **Sunset Boulevard** — warm, vibrant sunset
3. **Forest Canopy** — natural, grounded earth tones
4. **Modern Minimalist** — clean, contemporary grayscale
5. **Golden Hour** — rich, warm autumnal
6. **Arctic Frost** — cool, crisp winter
7. **Desert Rose** — soft, sophisticated dusty tones
8. **Tech Innovation** — bold, modern tech
9. **Botanical Garden** — fresh, organic garden
10. **Midnight Galaxy** — dramatic, cosmic deep tones

## Custom themes

When none fit, build one: name it for the font/color idea it represents, choose 4–6 hex values (background, surface, primary text, two accents), pair a display face with a body face, and state what it is best used for. Show it to the user before applying.

## Font fallbacks

Theme files name preferred typefaces. When they are not installed, substitute by classification — a geometric sans (Inter, Work Sans, DejaVu Sans), a humanist serif (Lora, Libre Baskerville, DejaVu Serif), a mono (JetBrains Mono, DejaVu Sans Mono) — and say what you substituted. For Office files, stick to fonts that exist on the user's machine.
