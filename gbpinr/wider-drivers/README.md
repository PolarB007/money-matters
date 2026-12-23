# Wider drivers of the pound-rupee rate (23 Dec 2026)
Question: do trading volume, bank shares, bonds, travel, festivals, deals and official money flows explain or predict GBP/INR?

Answer: together they explain about 26% of its monthly moves (40% of pound-dollar, 49% of dollar-rupee) on left-out years. None reliably predicts the direction, or improves the news agent's odds of a big move, 1 week, 1 month or 3 months ahead.

- `DESIGN.md`: rules set before scoring, and two amendments. `code/`: `wd_run.py` runs the tests, `wd_page.py` makes the page data. `results/`: every score.
- Lead not adopted: emerging-market bond fund (EMB) falling over 4 weeks goes with bigger 3-month moves than the agent expects (correlation -0.18; best-of-all-inputs p 0.002, about 0.016 after 8 tests). By period: -0.32 (2008-11), -0.05 (2012-19), -0.24 (2020-26). Added alone to the agent: Brier -4.8% in 2012-19, +2.4% in 2020-26, not clear.
- Studies-abroad growth changes sign between periods. The overnight rate minus policy rate link comes mostly from 2008-11.
- Limits: no free record of GBP/INR volume (US-listed funds stand in); no monthly gold imports or daily foreign bond flows; official figures are revised versions; the group test finds a true 20% pattern only about one time in five, the single-input test finds a 10% pattern 97.5% of the time at 4 weeks.
- `data/etf_daily.csv` comes from Twelve Data: do not republish it.
