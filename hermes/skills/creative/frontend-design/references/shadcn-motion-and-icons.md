# shadcn/ui — motion components and animated icons (verified install forms)

shadcn/ui ships static components. Motion comes from registries you install with the same CLI, so the
work is picking a registry, installing into source, and keeping ONE motion system in the page.

## Stack requirements that decide whether a registry works

- Tailwind **v4** project initialised with `npx shadcn@latest init` (it also adds `@import "shadcn/tailwind.css"`, which supplies `data-open:` / `data-closed:` variants and accordion animations).
- **Motion** (the `motion` / framer-motion package) for the component registries; CSS-only registries need neither.
- `components.json` records `iconLibrary`; switching icon families is `npx shadcn@latest migrate icons <glob> --from lucide --to tabler`, which rewrites imports and updates the config. Install icon set BEFORE customising icons, or you rewrite them twice.
- A registry that ships CSS animation must declare both `@keyframes` and `theme` in `cssVars` — keyframes alone install silently and nothing animates.

## Registry install forms (use these shapes; verify the slug on the registry page)

| Registry | What it gives | Install form |
|---|---|---|
| Animate UI | every Lucide icon, animated, with `animateOnHover` prop | `npx shadcn@latest add @animate-ui/icons-lucide-bell` |
| lucide-animated | 350+ Lucide icons on Motion | `npx shadcn@latest add https://lucide-animated.com/r/bell.json` |
| Its Hover | animated icon components | `npx shadcn@latest add https://itshover.com/r/bell.json` |
| Hugeicons Animated | 179 hand-animated icons | `npx shadcn@latest add @hugeicons-animated/<icon-name>` |
| shadcn animated (alpha, MIT) | animated components on Motion | `npx shadcn-animated add button` |
| Wensity | 91 MIT components + text effects (needs React 18+, Tailwind v4) | `npx shadcn@latest add @wensity/wensity-base` then `@wensity/text-shimmer` |

Two install forms exist: `@registry/item` (registry configured) and a raw `https://<registry>/r/<item>.json`
URL. A slug that is not on the registry page fails at install time — never hand a user a guessed slug.

## Motion rules that survive the registries

- Budgets: press 100–150 ms · hover 150–200 ms · dropdown/modal 200–300 ms · entrance 200–400 ms · exit 60–75% of entrance · focus ring 0 ms.
- One orchestrated entrance beats scattered effects; an icon that carries an action moves on hover, and a card that is not interactive should not lift.
- `prefers-reduced-motion: reduce` collapses spatial motion to an opacity fade around 150 ms. Never `transition: none`: `transitionend` never fires, so anything awaiting it hangs.
- Animated icons are decorative: `aria-hidden` on the SVG, and the neighbouring text or `aria-label` carries the meaning.
- Do not ship a carousel/autoplay to "add life"; non-user-triggered looping motion reads as template chrome.

## Generated install commands are the failure mode to police

When a model (or a teammate) writes a setup guide it will invent plausible slugs like
`@lucide-animated/icons` or `@microkit/components`. Rule: every install command in a deliverable is
traced to the registry page or the CLI docs, and anything untraceable is marked
"verify the registry URL first" instead of being presented as runnable. Same for icon counts —
quote the number from the registry page, not from memory.
