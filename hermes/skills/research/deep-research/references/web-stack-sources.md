# Canonical sources: "which language / stack should I use for web work?"

Every question of the form "compare HTML, C, C++, Java, JS, PHP, WordPress, Go,
Rust, TypeScript, Node, React, JSON, YAML for building websites" resolves to the
same handful of primary sources. Go straight here instead of re-running twenty
searches. Always re-read the live page: figures move monthly.

## Primary sources and what each one actually measures

| Question | Source | What it gives |
|---|---|---|
| How many developers use language X | `https://survey.stackoverflow.co/<year>/technology/data.md` — append `.md` to the HTML path | "Most popular technologies" — exact % for ~40 languages with respondent counts, split All / Professional / Learning / AI-using. The `.md` twin is complete; extracting the HTML page truncates right after the table header and returns no numbers |
| How many developers use framework Y | `https://survey.stackoverflow.co/<year>/technology/data/web-framework.md` | Node, React, Express, FastAPI, Flask, Django, Spring Boot, Laravel, Axum, htmx with respondent counts — the only survey where JS and Python frameworks share one base, so it is the right source for "FastAPI vs Express" |
| Which language runs websites | `https://w3techs.com/technologies/overview/programming_language` | Share of sites *whose server-side language is known*; also `history_overview/programming_language` for the month-by-month trend, which is what shows decline or growth |
| CMS / WordPress share | `https://w3techs.com/technologies/overview/content_management` | Site share and CMS-relative share side by side; WordPress, Shopify, Wix, Squarespace, Joomla, Drupal, plus "None" |
| Is TypeScript actually dominant among JS devs | `https://2024.stateofjs.com/en-US/usage` | "JavaScript/TypeScript Balance" — share writing more TS than JS |
| How much of the JS ecosystem is typed / compiled | same page, "Compiled Code Balance" | Useful colour, not a headline claim |
| PHP's real health | `https://blog.jetbrains.com/phpstorm/2025/10/state-of-php-2025/` | Migration intent, version adoption, framework shares (Laravel / WordPress / Symfony) |
| Python: is it a web language? | `https://lp.jetbrains.com/python-developers-survey-2024/` (PSF + JetBrains, 30k+ respondents) | Within-Python purpose split (web is the #2 use after data) and framework shares (FastAPI overtook Django and Flask) — a within-language base, never comparable to SO's all-developer numbers |
| Python's overall standing | `https://www.tiobe.com/tiobe-index/` | Monthly search-mention index. Trend signal only: it ranks languages by chatter, not by what they build |
| The runtime limits behind "Python is slow" | `https://docs.python.org/3/library/typing.html` and `https://docs.python.org/3.14/howto/free-threading-python.html` | Official wording that annotations are not enforced at runtime, and that free-threading is a separate build costing ~1–8% single-threaded. Quote the docs, not blog performance opinions |
| Go in production | `https://go.dev/blog/survey2025` and `https://go.dev/solutions/webdev` | Official survey (respondent count, what people build) and vendor case studies (Cloudflare, UK gov) |
| Rust in production | `https://blog.rust-lang.org/` index, then the "State of Rust Survey Results" post | Survey results; read the index for the real slug — do not guess post URLs |
| Rust → web | `https://rustwasm.github.io/docs/book/` | Compiling Rust to WebAssembly for the browser |
| C/C++ on the web | `https://emscripten.org/docs/introducing_emscripten/about_emscripten.html` | The actual answer: C/C++ reach the browser as WASM via Emscripten/LLVM, and run servers/proxies natively |
| Java on the web | `https://spring.io/projects/spring-boot`, `https://spring.io/why-spring` | What the ecosystem is for; supplement with SO survey share for adoption |
| React's own definition | `https://react.dev/` | "The library for web and native user interfaces" — components, not a language |
| TypeScript's own rationale | `https://www.typescriptlang.org/why-create-typescript` | The "JavaScript which scales" argument, in Microsoft's words |
| Node's own definition | `https://nodejs.org/en/about` | Asynchronous event-driven runtime; `en/about/previous-releases` for the LTS table |
| JSON is a data format, not a language | `https://datatracker.ietf.org/doc/html/rfc8259` | IETF Internet Standard, Dec 2017 — the definition to quote |
| YAML is a data language, not a language for apps | `https://yaml.org/spec/1.2.2/` | Spec text: human-friendly data serialization language, used for config, not logic |
| Current versions | `https://registry.npmjs.org/<pkg>/latest` (JSON `.version`), `endoflife.date` API, vendor release pages | Cheapest dated version facts; cite with the retrieval date |

## The reconciliation rule that decides these reports

Site-share and developer-share are different populations and will look
contradictory:

- W3Techs: PHP is used by roughly two thirds of sites whose server-side language
  is known, because WordPress and shared hosting dominate *site count*.
- SO survey: PHP is used by roughly one in five *developers*, because the
  respondent pool skews toward JS/TS/Python product work.

Report both with their populations labelled, then explain the gap (installed
base vs. new development). A report that picks one and calls the other "wrong"
is the standard failure mode of this genre. The same applies to C, C++ and Go:
near-zero in site-share because they are not web frameworks, while being
load-bearing infrastructure (proxies, runtimes, WASM modules).

Two further traps in the same family:

- **Within-language surveys** are a third base. "38% of Python developers use
  FastAPI" and "18.5% of all developers use FastAPI" are both correct; ranking
  them against each other produces a fake growth story.
- **Site-share is a floor, not a market share,** for any stack that hides behind
  a reverse proxy or managed API. Python is detected at ~1% of sites, yet large
  properties run it invisibly. Write "at least X%" and state the detection
  method; never present it as the language's share of the web.

## Getting primary benchmark numbers instead of quoting a blog table

Framework-speed tables in listicles are second-hand and often mix benchmark
rounds, hardware tiers or test types. Pull the raw result set and compute
throughput yourself:

```python
import json, urllib.request
d = json.load(urllib.request.urlopen(
    "https://www.techempower.com/benchmarks/results/round23/ph.json"))
def rps(test, fw):
    rows = d["rawData"][test].get(fw) or []
    return max((r["totalRequests"] / (r["endTime"] - r["startTime"])
                for r in rows if r["endTime"] > r["startTime"]), default=0)
```

- Framework keys are slugs: `fastapi`, `django`, `django-postgresql`, `express`,
  `nodejs-mysql-raw`, `aspnetcore-minimal`, `gin`, `fiber`, `axum`, `spring`,
  `rails`, `laravel`, `phoenix`. Tests: `json`, `fortune`, `query`, `db`,
  `plaintext`, `update`. Hardware tier goes in the path (`ph` = physical).
- Coverage is uneven — always `.get(...) or []`, never assume a framework ran
  every test.
- Read the tests separately: `json` isolates framework/serialization overhead,
  `db` and `fortune` expose the ORM and data-layer gap, and the ordering of two
  frameworks can invert between them.
- Report test name, tier and round date with the numbers, and lead with the
  **ratio** between the two stacks being compared; absolute req/s on a 40-core
  box means nothing to a reader deciding what to run on one VPS.

## Framing that survives fact-checking

- HTML/CSS are not comparable to backend languages: markup and styling vs. logic.
- JSON and YAML are serialization formats, not programming languages — they hold
  data and config; YAML is also the config layer for CI, Docker, k8s.
- React is a UI library, TypeScript is a typed superset of JavaScript, Node is a
  runtime, WordPress is a CMS built on PHP. Comparing these as "languages" is the
  user's framing, not reality; correct it explicitly and early, without condescension.
- Rust and Go answer different questions: Rust for maximal performance/safety and
  WASM-sized payloads at the cost of compile time and hiring pool; Go for simple,
  fast-to-ship network services with a small single binary.
