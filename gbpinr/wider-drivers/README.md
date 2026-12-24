# Wider drivers of the pound-rupee rate (23 Dec 2026)
Question: do trading volume, bank shares, bonds, travel, festivals, deals and official money flows explain or predict GBP/INR?

Answer: together they explain about 26% of its monthly moves (40% of pound-dollar, 49% of dollar-rupee) on left-out years. None reliably predicts the direction, or improves the news agent's odds of a big move, 1 week, 1 month or 3 months ahead.

- `DESIGN.md`: rules set before scoring, and two amendments. `code/`: `wd_run.py` runs the tests, `wd_page.py` makes the page data. `results/`: every score.
- Lead not adopted: emerging-market bond fund (EMB) falling over 4 weeks goes with bigger 3-month moves than the agent expects (correlation -0.18; best-of-all-inputs p 0.002, about 0.016 after 8 tests). By period: -0.32 (2008-11), -0.05 (2012-19), -0.24 (2020-26). Added alone to the agent: Brier -4.8% in 2012-19, +2.4% in 2020-26, not clear.
- Studies-abroad growth changes sign between periods. The overnight rate minus policy rate link comes mostly from 2008-11.
- Gaps filled later the same day (DESIGN.md, Amendment 3; `code/wd_gap.py`; `results/gap_*.csv`): NSE pound-rupee futures from Oct 2010, gold imports from 2017, foreign government-bond trades June 2017 to March 2025. No gain in direction or size.
- Limits: no public daily count of GBP/INR deals done inside India; daily foreign bond trades stop in March 2025 (monthly after that); official figures are revised versions; the group test finds a true 20% pattern only about one time in five, the single-input test finds a 10% pattern 97.5% of the time at 4 weeks.
- `data/etf_daily.csv` comes from Twelve Data: do not republish it.
- Harder search (Amendment 4; `code/wd_trades.py`; `results/trades_*.csv`): London bank turnover (Bank of England survey) and US public trade records from January 2025. Direct pound-rupee trading is tiny, about 9m pounds a day in the US record against $28bn of dollar-rupee. Volume rises on the day of a big move and says nothing about the next.
- Foreign money by day (Amendment 5; `code/wd_nsdl.py`; `results/nsdl_*.csv`): April to November 2026, 162 days, from hand-downloaded NSDL files (not republished). One lead: after heavy foreign buying of shares and bonds, the pound tends to slip against the rupee over the next 5 days. It then held on the unseen year April 2025 to March 2026 (total flow -0.26, p 0.002; shares -0.19, p 0.025, just missing the bar; `wd_nsdl_check.py`, `wd_nsdl_stress.py`). Too small to save money: -0.01 to +0.11% per conversion, not clear of zero.
