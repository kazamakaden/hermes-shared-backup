# Front-end static gate + browser measurement

Two layers, both cheap: a static checker on the HTML/CSS text, then computed-style assertions in a real
browser. The static layer catches structure; only the browser catches "the rule is in the file but the
rendered result is wrong".

## Static rules that are worth enforcing

| Rule | Threshold | Why it matters |
|---|---|---|
| `:hover` present | ≥2 hits | nothing moves without it |
| `:focus-visible` present | required | keyboard users get no signal otherwise |
| `:active` present | required | no press feedback |
| `prefers-reduced-motion` block | required, and must **not** contain `transition: none` | `transitionend` never fires, so JS waiting on it hangs |
| Duration values | ≤400 ms for UI motion; parse `ms` and `s` into one unit | a `600ms` hover reads as lag |
| `autoplay` / `carousel` / `parallax` | absent | accessibility and motion-sickness |
| `aria-label` when icons exist | ≥1 when any `<svg>` present | icon-only controls become unnamed |
| `<h1>` and `lang=` | required | document outline and screen readers |
| `@media (max-width…)` | required | no breakpoint means the nav breaks at 390 px |
| inline `style=` attributes | ≤3 | more means the palette drifts |

Report the counts next to the verdict (`hover 5 · icons 5 · labels 1`) so a reader can see the margin, not
just PASS.

## Browser measurement (in-container, no external service)

Serve the build from the container and drive Chromium through Playwright:

```bash
python3 -m http.server 8765 --bind 127.0.0.1   # background=true, then health-check with curl
```

```python
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width":1280,"height":900})
    pg.goto("http://127.0.0.1:8765/index.html")
    pg.locator(".card").first.hover(); pg.wait_for_timeout(350)
    print(pg.evaluate("() => getComputedStyle(document.querySelector('.card')).transform"))  # matrix(1,0,0,1,0,-2)
    pg.emulate_media(reduced_motion="reduce")
    print(pg.evaluate("() => getComputedStyle(document.querySelector('.card')).transition"))  # opacity … linear
```

Assert concrete values, not "it looks right": `matrix(…,0,-2)` for a 2 px lift, `opacity 0.15s linear` under
reduced motion, `margin-top: 96px` on a footer that should be separated. Take one desktop and one 390 px
screenshot and read both — the mobile nav is where generated pages fail.

## Layout pitfalls the text checks cannot see

- **A utility class outranks the element selector.** `<footer class="container">` lets `.container{padding:0 1rem;margin:auto}`
  beat `footer{padding:3rem 0;margin-top:96px}`, so the footer sits flush against the cards while the CSS
  file still shows the right rule. Read computed `margin-top`/`padding-top`, and fix by moving the class to
  an inner wrapper.
- **`position: fixed` header over a padded section.** The first heading hides under the bar; give the hero
  `padding-top` = header height + section padding and verify with `getBoundingClientRect()`.
- **Contrast is computable.** Convert the hex pair to relative luminance and check the ratio against 4.5:1
  for body text rather than judging by eye.

## Scoring the result

Score per dimension with the measurement attached (motion / responsive / a11y / visual balance / copy /
code) and state the total. A demo at 59/100 with "nav breaks at 390 px, no imagery, adjective-only copy" is
more useful than a PASS/FAIL, and it tells the owner whether polishing is worth the time.
