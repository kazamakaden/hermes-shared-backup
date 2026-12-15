# Thai personal-finance figures: where to take them

Use for reports/decks on investing, saving, funds, retirement. Every figure below is one page/fetch
away and carries its own as-of date, which the deliverable must print.

| Need | Source | What to read |
|---|---|---|
| Fund/ETF facts, fees, AUM, 1Y & YTD returns | SET factsheet — `set.or.th/en/market/product/etf/quote/<SYM>/factsheet` | management fee, AUM, dividend history, `Price Performance`. The page is JS-rendered: fetch it with a JS-capable browser, `web_extract` returns the tables empty |
| 3/5/10-year annualised return + growth of 1,000 | Investing.com ETF page (`investing.com/etfs/<slug>`) | `Performance` block: `Growth of 1,000` and `Fund Return` per period, plus `Expense Ratio` and `Dividend Yield` |
| Fund expenses from the horse's mouth | the fund's annual report PDF (issuer site) | `Management Company Report` (index closes for the year), `Fund's Expenses`; the past-performance page is usually an image, so take multi-year numbers from Investing.com instead |
| Fund fees in Thai, with the regulator's own example | SEC article PDFs under `sec.or.th/TH/Template3/Articles/…`, and `market.sec.or.th/public/mrap/MRAPFile.aspx?...` factsheets | cap vs actually-charged fee, total expense, and the SEC's statement that passive funds are cheaper than active |
| Savings/deposit rates | each bank's deposit-rate PDF (BBL, SCB, BAAC, ttb …), keyed by effective date | ordinary savings rate — the number that shows a real negative return |
| Policy rate, inflation forecast, inflation target | BOT Monetary Policy Report and the `press-mpc-<year>-<n>-slide.pdf` decks | policy rate, headline inflation forecast for the year, and the Cabinet-approved target band |
| Retail investor counts, Gen split, active accounts | SET market statistics as reported by Thai media (Thai Rath money section) | unique individual investors, %Gen Y/Z, active accounts — always cite the SET as-of month |
| Strategy research (DCA vs lump sum) | Vanguard's *Dollar-cost averaging just means taking risk later* | the "lump sum led in about two-thirds of periods" finding, plus its caveat |

## Rules that keep the numbers honest

- **Distinguish a price index from a total-return series.** SET index closes are price-only; fund
  returns from Investing.com are NAV-adjusted and include distributions. Say which one a figure is,
  or the comparison is wrong by the dividend yield.
- **Print the as-of date next to every borrowed figure** and repeat the access date in the reference
  list. These numbers move weekly (index level, AUM, YTD).
- **Compute the derived numbers in code** — future value of a monthly contribution, fee drag over N
  years, real return (nominal − inflation), purchasing power after inflation — and put the formula in
  an appendix table so a reader can re-derive them. Never hand-type a result that a formula produced.
- **Close with a limitations note**: returns are in THB before tax and brokerage, past performance is
  not a forecast, fund fees must be re-checked in the current prospectus, and the document is not
  personal investment advice. A student report that skips this reads as a sales pitch.
- **Keep the pessimistic case in the deck.** The year the index fell and the 52-week drawdown are what
  make the "invest long-term" claim credible to a teacher; a deck of only winners gets marked down for
  missing risk.
